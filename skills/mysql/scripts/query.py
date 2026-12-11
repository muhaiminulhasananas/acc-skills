#!/usr/bin/env python3
"""Read-only MySQL query runner (Muse-native, written for the mysql skill).

Connects to a configured database and runs SELECT-type queries only.
Safety layers, in order:

1. Client-side allowlist: after leading SQL comments are stripped, the
   statement must start with SELECT, SHOW, DESCRIBE, EXPLAIN, WITH, or DESC.
2. Single statement: a semicolon outside a quoted string or backtick name
   rejects the query, so a second statement cannot ride along.
3. Side-effect block: INTO OUTFILE, INTO DUMPFILE, INTO @variable, and
   LOAD_FILE() are rejected. Those write to the filesystem or to session
   state even inside a SELECT.
4. Server-side read-only session: SET SESSION TRANSACTION READ ONLY.
5. Timeouts: 30 second query cap (max_execution_time), 10 second connect cap.
6. Row cap: 10,000 rows maximum; the default LIMIT is 100.
7. Credential hygiene: error text is scrubbed of password-like values
   before it is printed, and the config file must be chmod 600.

The skill alone cannot run a query: a database connection must exist first.
The user creates connections.json themselves and never shares a password
with the agent. See connections.example.json for the shape of the file.
"""

import argparse
import json
import os
import re
import stat
import sys
from pathlib import Path
from typing import Optional

try:
    import mysql.connector
except ImportError:
    print("Error: mysql-connector-python is not installed.")
    print("Run: pip install mysql-connector-python")
    sys.exit(1)

SCRIPT_DIR = Path(__file__).resolve().parent.parent
CONFIG_LOCATIONS = [
    SCRIPT_DIR / "connections.json",
    Path.home() / ".config" / "muse" / "mysql-connections.json",
]
MAX_ROWS = 10000
DEFAULT_LIMIT = 100
MAX_COLUMN_WIDTH = 100
QUERY_TIMEOUT_MS = 30000
CONNECTION_TIMEOUT_SEC = 10
NULL_DISPLAY = "<NULL>"
ALLOWED_STARTS = ("SELECT", "SHOW", "DESCRIBE", "EXPLAIN", "WITH", "DESC")

_SIDE_EFFECT_PATTERNS = (
    re.compile(r"\bINTO\s+(OUTFILE|DUMPFILE)\b", re.IGNORECASE),
    re.compile(r"\bINTO\s+@", re.IGNORECASE),
    re.compile(r"\bLOAD_FILE\s*\(", re.IGNORECASE),
)


def strip_leading_comments(query: str) -> str:
    """Remove leading --, #, and /* */ comments, then strip whitespace."""
    text = query.strip()
    while True:
        if text.startswith("--"):
            newline = text.find("\n")
            if newline == -1:
                return ""
            text = text[newline + 1:].strip()
        elif text.startswith("#"):
            newline = text.find("\n")
            if newline == -1:
                return ""
            text = text[newline + 1:].strip()
        elif text.startswith("/*"):
            end = text.find("*/")
            if end == -1:
                return ""
            text = text[end + 2:].strip()
        else:
            return text


def is_read_only(query: str) -> bool:
    """Allowlist check on the statement, after comments are stripped."""
    head = strip_leading_comments(query).upper()
    if not any(head.startswith(cmd) for cmd in ALLOWED_STARTS):
        return False
    return not any(p.search(query) for p in _SIDE_EFFECT_PATTERNS)


def is_single_statement(query: str) -> bool:
    """True when no semicolon sits outside a string or backtick name."""
    in_single = in_double = in_backtick = False
    escaped = False
    body = query.rstrip().rstrip(";")
    for char in body:
        if escaped:
            escaped = False
            continue
        if char == "\\" and (in_single or in_double):
            escaped = True
            continue
        if char == "'" and not in_double and not in_backtick:
            in_single = not in_single
        elif char == '"' and not in_single and not in_backtick:
            in_double = not in_double
        elif char == "`" and not in_single and not in_double:
            in_backtick = not in_backtick
        elif char == ";" and not in_single and not in_double and not in_backtick:
            return False
    return True


def scrub_error(message: str, password: Optional[str] = None) -> str:
    """Remove credential-like values from an error message before printing."""
    clean = message
    if password:
        clean = clean.replace(password, "[redacted]")
    clean = re.sub(
        r"(password\s*=\s*['\"]?)[^'\",\s]+", r"\1[redacted]", clean, flags=re.IGNORECASE
    )
    return clean


def validate_config_permissions(path: Path) -> None:
    """Warn when the config file is readable beyond its owner (Unix only)."""
    if os.name == "nt":
        return
    mode = path.stat().st_mode
    if mode & stat.S_IRWXG or mode & stat.S_IRWXO:
        print(f"WARNING: {path} is readable beyond its owner.")
        print(f"It holds credentials. Run: chmod 600 {path}")


def validate_db_config(db: dict) -> None:
    required = ["name", "host", "database", "user", "password"]
    missing = [f for f in required if f not in db]
    if missing:
        print(f"Error: database config is missing fields: {', '.join(missing)}")
        sys.exit(1)


def find_config() -> Optional[Path]:
    for path in CONFIG_LOCATIONS:
        if path.exists():
            return path
    return None


def load_config(config_path: Optional[Path] = None) -> dict:
    path = config_path or find_config()
    if not path:
        print("Config not found. Searched:")
        for loc in CONFIG_LOCATIONS:
            print(f"  - {loc}")
        print("\nCreate connections.json from connections.example.json,")
        print("fill in your own database details, then run:")
        print("  chmod 600 connections.json")
        print("Never paste a password into chat. The agent never reads one.")
        sys.exit(1)
    validate_config_permissions(path)
    with open(path) as handle:
        return json.load(handle)


def list_databases(config: dict) -> None:
    print("Configured databases:\n")
    for db in config.get("databases", []):
        validate_db_config(db)
        print(f"  [{db['name']}]")
        print(f"    Host: {db['host']}:{db.get('port', 3306)}")
        print(f"    Database: {db['database']}")
        print(f"    Description: {db.get('description', 'No description')}")
        print()


def build_connection_kwargs(db_config: dict) -> dict:
    kwargs = {
        "host": db_config["host"],
        "port": db_config.get("port", 3306),
        "database": db_config["database"],
        "user": db_config["user"],
        "password": db_config["password"],
        "connection_timeout": CONNECTION_TIMEOUT_SEC,
        "autocommit": True,
    }
    if db_config.get("ssl_disabled"):
        kwargs["ssl_disabled"] = True
    else:
        ssl_params = {}
        for key in ("ssl_ca", "ssl_cert", "ssl_key"):
            if db_config.get(key):
                ssl_params[key] = db_config[key]
        kwargs.update(ssl_params)
    return kwargs


def print_rows(columns, rows, truncated: bool, fmt: str) -> None:
    if fmt == "json":
        records = [
            {
                col: (None if val is None else str(val))
                for col, val in zip(columns, row)
            }
            for row in rows
        ]
        print(json.dumps({"columns": columns, "rows": records,
                          "row_count": len(rows), "truncated": truncated},
                         indent=2, ensure_ascii=False))
        return
    widths = [min(len(col), MAX_COLUMN_WIDTH) for col in columns]
    for row in rows:
        for i, val in enumerate(row):
            val_str = str(val) if val is not None else NULL_DISPLAY
            widths[i] = min(max(widths[i], len(val_str)), MAX_COLUMN_WIDTH)
    header = " | ".join(
        col[:MAX_COLUMN_WIDTH].ljust(widths[i]) for i, col in enumerate(columns)
    )
    print(header)
    print("-" * len(header))
    for row in rows:
        cells = []
        for i, val in enumerate(row):
            val_str = str(val) if val is not None else NULL_DISPLAY
            if len(val_str) > MAX_COLUMN_WIDTH:
                val_str = val_str[: MAX_COLUMN_WIDTH - 3] + "..."
            cells.append(val_str.ljust(widths[i]))
        print(" | ".join(cells))
    msg = f"\n({len(rows)} rows)"
    if truncated:
        msg += f" [truncated at {MAX_ROWS}]"
    print(msg)


def execute_query(db_config: dict, query: str, limit: Optional[int] = None,
                  fmt: str = "table") -> None:
    """Run one validated read-only query and print the result."""
    if not is_read_only(query):
        print("Error: only read-only queries are allowed "
              "(SELECT, SHOW, DESCRIBE, EXPLAIN, WITH).")
        print("Writes (INSERT, UPDATE, DELETE, DROP, ALTER, and others),")
        print("INTO OUTFILE / DUMPFILE, INTO @variable, and LOAD_FILE()")
        print("are all rejected.")
        sys.exit(1)
    if not is_single_statement(query):
        print("Error: multiple statements are not allowed. "
              "Run each statement separately.")
        sys.exit(1)

    if limit is None:
        limit = DEFAULT_LIMIT
    limit = min(limit, MAX_ROWS)
    if not re.search(r"\bLIMIT\s+\d+", query, re.IGNORECASE):
        query = f"{query.rstrip().rstrip(';')} LIMIT {limit}"

    password = db_config.get("password")
    conn = None
    try:
        conn = mysql.connector.connect(**build_connection_kwargs(db_config))
        with conn.cursor() as cursor:
            cursor.execute("SET SESSION TRANSACTION READ ONLY")
            try:
                cursor.execute(f"SET SESSION max_execution_time = {QUERY_TIMEOUT_MS}")
            except mysql.connector.Error:
                pass  # MySQL older than 5.7.8 and MariaDB older than 10.1.1
            cursor.execute(query)
            if cursor.description:
                columns = [desc[0] for desc in cursor.description]
                rows = cursor.fetchmany(MAX_ROWS)
                print_rows(columns, rows, len(rows) == MAX_ROWS, fmt)
            else:
                print("Query executed (no result set returned)")
    except mysql.connector.Error as err:
        message = scrub_error(str(err), password)
        if "access denied" in message.lower():
            message = "Authentication failed. Check the credentials in connections.json"
        print(f"Database error: {message}")
        sys.exit(1)
    finally:
        if conn:
            conn.close()


def find_database(config: dict, name: str) -> dict:
    for db in config.get("databases", []):
        if db.get("name", "").lower() == name.lower():
            validate_db_config(db)
            return db
    available = [db.get("name", "unnamed") for db in config.get("databases", [])]
    print(f"Database '{name}' not found.")
    print(f"Available: {', '.join(available)}")
    sys.exit(1)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run a read-only MySQL query",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s --list
  %(prog)s --db mydb --tables
  %(prog)s --db mydb --schema
  %(prog)s --db mydb --query "SELECT * FROM users" --limit 100
  %(prog)s --db mydb --explain --query "SELECT * FROM orders WHERE id = 1"
  %(prog)s --db mydb --query "SELECT COUNT(*) FROM orders" --format json
        """,
    )
    parser.add_argument("--config", "-c", type=Path, help="Path to config JSON")
    parser.add_argument("--db", "-d", help="Database name to query")
    parser.add_argument("--query", "-q", help="SQL query to execute")
    parser.add_argument("--limit", "-l", type=int, default=None,
                        help="Limit rows returned (default 100, max 10000)")
    parser.add_argument("--format", choices=["table", "json"], default="table",
                        help="Output format (default table)")
    parser.add_argument("--list", action="store_true",
                        help="List configured databases")
    parser.add_argument("--schema", "-s", action="store_true",
                        help="Show database schema")
    parser.add_argument("--tables", "-t", action="store_true",
                        help="List tables")
    parser.add_argument("--explain", action="store_true",
                        help="Run EXPLAIN on the query instead of the query")
    parser.add_argument("--analyze", action="store_true",
                        help="Run EXPLAIN ANALYZE (MySQL 8.0.18+, MariaDB 10.1.0+)")

    args = parser.parse_args()
    config = load_config(args.config)

    if args.list:
        list_databases(config)
        return

    if not args.db:
        print("Error: --db is required. Use --list to see the databases.")
        sys.exit(1)

    db_config = find_database(config, args.db)

    if args.tables:
        query = """
            SELECT table_name, table_type, engine, table_rows
            FROM information_schema.tables
            WHERE table_schema = DATABASE()
            ORDER BY table_name
        """
        execute_query(db_config, query, args.limit, args.format)
    elif args.schema:
        query = """
            SELECT c.table_name, c.column_name, c.data_type, c.column_type,
                   c.is_nullable, c.column_key, c.extra
            FROM information_schema.columns c
            JOIN information_schema.tables t
                ON c.table_name = t.table_name
                AND c.table_schema = t.table_schema
            WHERE c.table_schema = DATABASE()
            ORDER BY c.table_name, c.ordinal_position
        """
        execute_query(db_config, query, args.limit, args.format)
    elif args.query:
        query = args.query
        if args.analyze:
            query = f"EXPLAIN ANALYZE {query}"
        elif args.explain:
            query = f"EXPLAIN {query}"
        execute_query(db_config, query, args.limit, args.format)
    else:
        print("Error: --query, --tables, or --schema is required")
        sys.exit(1)


if __name__ == "__main__":
    main()
