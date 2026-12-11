#!/usr/bin/env python3
"""
Read-only MSSQL query executor (Muse-native rewrite).

Connects to configured Microsoft SQL Server databases and executes SELECT
queries only. Written from scratch for the mssql skill; it keeps the
original's safety shape (validation, timeouts, row cap, credential
sanitization) and fixes its defects:

- The original accepted SHOW, DESCRIBE and EXPLAIN, which are not T-SQL.
  This runner accepts SELECT, WITH ... SELECT, and the read-only system
  procedures sp_help, sp_helptext, sp_columns and sp_tables only.
- The original's README claimed a READ UNCOMMITTED transaction that its code
  never set. This runner sets the isolation level explicitly and says which
  one: READ COMMITTED by default, READ UNCOMMITTED only with --dirty-read.
- The original's WITH check used a regex on the first closing paren, which
  misreads nested CTEs. This runner scans the CTE body with a paren counter.
- The original's single-statement check rejected semicolons inside string
  literals. This runner strips string literals before the check.

Requires: pymssql (pip install pymssql). A configured database connection
is required; this script cannot invent one.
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
    import pymssql
except ImportError:
    print("Error: pymssql not installed. Run: pip install pymssql")
    sys.exit(1)

SCRIPT_DIR = Path(__file__).parent.parent
CONFIG_LOCATIONS = [
    SCRIPT_DIR / "connections.json",
    Path.home() / ".config" / "mssql-connections.json",
]
MAX_ROWS = 10000
MAX_COLUMN_WIDTH = 100
QUERY_TIMEOUT_SEC = 30
CONNECTION_TIMEOUT_SEC = 10
NULL_DISPLAY = "<NULL>"

# Read-only system procedures that may be EXEC'd. Anything else after EXEC
# (xp_cmdshell, sp_executesql with a built string, user procedures) is out.
READ_ONLY_PROCS = ("SP_HELP", "SP_HELPTEXT", "SP_COLUMNS", "SP_TABLES")

# Verbs and constructs that are never read-only, checked anywhere in the
# statement (after string literals are stripped).
FORBIDDEN = (
    "INSERT", "UPDATE", "DELETE", "MERGE", "DROP", "ALTER", "TRUNCATE",
    "CREATE", "GRANT", "REVOKE", "DENY", "EXEC", "EXECUTE", "XP_CMDSHELL",
    "OPENROWSET", "OPENDATASOURCE", "BULK", "INTO", "USE ",
)


def strip_literals(query: str) -> str:
    """Replace the contents of single-quoted string literals and
    bracket-quoted identifiers with spaces, keeping every other character
    in place. The result has the same length as the input, so offsets found
    in it line up with the original query, and checks never trip on literal
    contents ('' is an escaped quote inside a literal)."""
    out = list(query)
    i = 0
    while i < len(query):
        ch = query[i]
        if ch == "'":
            i += 1
            while i < len(query):
                if query[i] == "'":
                    if i + 1 < len(query) and query[i + 1] == "'":
                        out[i] = " "
                        out[i + 1] = " "
                        i += 2
                        continue
                    break
                out[i] = " "
                i += 1
        elif ch == "[":
            i += 1
            while i < len(query) and query[i] != "]":
                out[i] = " "
                i += 1
        i += 1
    return "".join(out)


def _after_cte_list(upper: str) -> int:
    """Return the index where the outer statement starts after a WITH
    clause, or -1 when the CTE list never ends cleanly. Walks the CTE
    definitions with a paren counter and steps over commas between
    multiple CTEs (WITH a AS (...), b AS (...) SELECT ...)."""
    depth = 0
    i = 4
    seen_paren = False
    while i < len(upper):
        ch = upper[i]
        if ch == "(":
            depth += 1
            seen_paren = True
        elif ch == ")":
            depth -= 1
            if depth == 0 and seen_paren:
                rest = upper[i + 1:].lstrip()
                if rest.startswith(","):
                    # Another CTE follows: skip the comma and its name/AS,
                    # then keep scanning for its paren group.
                    j = i + 1
                    while j < len(upper) and upper[j] in " ,\t\n":
                        j += 1
                    while j < len(upper) and (
                            upper[j].isalnum() or upper[j] in "_#."):
                        j += 1
                    while j < len(upper) and upper[j] in " \t\n":
                        j += 1
                    if upper[j:j + 2] == "AS":
                        j += 2
                    i = j
                    seen_paren = False
                    continue
                return i + 1
        i += 1
    return -1


def is_read_only(query: str) -> bool:
    """Client-side read-only validation. pymssql has no server-side
    read-only session mode, so this is a critical layer — and it is not the
    only one: use a db_datareader-role user for defense in depth."""
    bare = strip_literals(query)
    upper = bare.upper().strip()

    # Forbidden constructs anywhere in the statement.
    for word in FORBIDDEN:
        if re.search(r"\b" + word.strip() + r"\b", upper):
            # EXEC is allowed only for the read-only procedures below.
            if word in ("EXEC", "EXECUTE"):
                continue
            return False

    # EXEC <read-only proc> only.
    if re.match(r"^(EXEC|EXECUTE)\s+", upper):
        return any(
            re.match(r"^(EXEC|EXECUTE)\s+" + proc + r"\b", upper)
            for proc in READ_ONLY_PROCS
        )

    if re.match(r"WITH\b", upper):
        # The outer statement after the CTE list must be SELECT.
        pos = _after_cte_list(upper)
        if pos == -1:
            return False
        return bool(re.match(r"\s*SELECT\b", upper[pos:]))

    if not upper.startswith("SELECT"):
        return False

    # SELECT ... INTO creates a table.
    if re.search(r"\bSELECT\b.*\bINTO\b", upper, re.DOTALL):
        return False

    return True


def validate_single_statement(query: str) -> bool:
    """One statement only. String literals are stripped first, so a
    semicolon inside 'a;b' does not count."""
    clean = strip_literals(query).rstrip().rstrip(";")
    return ";" not in clean


def validate_config_permissions(path: Path) -> None:
    """Warn if the config file is readable by anyone but its owner."""
    if os.name != "nt":
        mode = path.stat().st_mode
        if bool(mode & stat.S_IRWXG) or bool(mode & stat.S_IRWXO):
            print(f"WARNING: {path} has insecure permissions!")
            print(f"Config contains credentials. Run: chmod 600 {path}")


def validate_db_config(db: dict) -> None:
    required = ["name", "host", "database", "user", "password"]
    missing = [f for f in required if f not in db]
    if missing:
        print(f"Error: Database config missing fields: {', '.join(missing)}")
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
        print("\nCreate connections.json with format:")
        print(json.dumps({
            "databases": [{
                "name": "mydb",
                "description": "Description of database contents",
                "host": "localhost",
                "port": 1433,
                "database": "mydb",
                "user": "readonly_user",
                "password": "your-password",
                "encrypt": True,
                "tds_version": "7.4",
            }]
        }, indent=2))
        sys.exit(1)

    validate_config_permissions(path)
    with open(path) as f:
        return json.load(f)


def list_databases(config: dict) -> None:
    print("Configured databases:\n")
    for db in config.get("databases", []):
        validate_db_config(db)
        print(f"  [{db['name']}]")
        print(f"    Host: {db['host']}:{db.get('port', 1433)}")
        print(f"    Database: {db['database']}")
        print(f"    Description: {db.get('description', 'No description')}")
        print()


def apply_top_limit(query: str, limit: int) -> str:
    """Insert TOP n after the outer SELECT. A query that already names TOP
    is left alone. String literals are stripped for the search, then the
    edit is applied to the original text at the matching offset."""
    bare = strip_literals(query)
    if re.search(r"\bTOP\s+\d+", bare, re.IGNORECASE):
        return query
    query = query.rstrip().rstrip(";")
    if re.match(r"WITH\b", bare.upper().strip()):
        # CTE: find the outer SELECT after the CTE list.
        pos = _after_cte_list(bare.upper())
        if pos == -1:
            return query
        m = re.match(r"\s*(SELECT(?:\s+DISTINCT)?)\b",
                     bare[pos:], re.IGNORECASE)
        if not m:
            return query
        start = pos + m.start(1)
        word = m.group(1)
        return query[:start] + f"{word} TOP {limit}" + query[start + len(word):]
    m = re.search(r"(SELECT(?:\s+DISTINCT)?)\b", bare,
                  re.IGNORECASE | re.MULTILINE)
    if not m:
        return query
    pos = m.start(1)
    word = m.group(1)
    return query[:pos] + f"{word} TOP {limit}" + query[pos + len(word):]


def execute_query(db_config: dict, query: str, limit: Optional[int] = None,
                  dirty_read: bool = False) -> None:
    if not is_read_only(query):
        print("Error: Only read-only queries are allowed "
              "(SELECT, WITH ... SELECT, sp_help, sp_helptext, "
              "sp_columns, sp_tables).")
        sys.exit(1)

    if not validate_single_statement(query):
        print("Error: Multiple statements not allowed. "
              "Execute queries separately.")
        sys.exit(1)

    if limit:
        query = apply_top_limit(query, limit)

    isolation = ("READ UNCOMMITTED" if dirty_read else "READ COMMITTED")
    if dirty_read:
        print("WARNING: READ UNCOMMITTED reads uncommitted rows and can "
              "return duplicate or missing rows.")

    conn = None
    try:
        conn_kwargs = {
            "server": db_config["host"],
            "port": str(db_config.get("port", 1433)),
            "database": db_config["database"],
            "user": db_config["user"],
            "password": db_config["password"],
            "login_timeout": CONNECTION_TIMEOUT_SEC,
            "timeout": QUERY_TIMEOUT_SEC,
            "as_dict": False,
        }
        if db_config.get("tds_version"):
            conn_kwargs["tds_version"] = db_config["tds_version"]
        if db_config.get("encrypt", False):
            conn_kwargs["encryption"] = "require"

        conn = pymssql.connect(**conn_kwargs)
        conn.autocommit(True)
        # pymssql has no native read-only session mode. Protection relies
        # on is_read_only() above plus a db_datareader-role user.
        # The isolation level is set explicitly (the original README
        # claimed READ UNCOMMITTED without ever setting it).
        with conn.cursor() as cursor:
            cursor.execute(
                f"SET TRANSACTION ISOLATION LEVEL {isolation}")
            cursor.execute(query)
            if cursor.description:
                columns = [desc[0] for desc in cursor.description]
                rows = cursor.fetchmany(MAX_ROWS)
                truncated = len(rows) == MAX_ROWS

                widths = [min(len(col), MAX_COLUMN_WIDTH) for col in columns]
                for row in rows:
                    for i, val in enumerate(row):
                        val_str = str(val) if val is not None else NULL_DISPLAY
                        widths[i] = min(max(widths[i], len(val_str)),
                                        MAX_COLUMN_WIDTH)

                header = " | ".join(
                    col[:MAX_COLUMN_WIDTH].ljust(widths[i])
                    for i, col in enumerate(columns))
                print(header)
                print("-" * len(header))

                for row in rows:
                    cells = []
                    for i, val in enumerate(row):
                        val_str = str(val) if val is not None else NULL_DISPLAY
                        if len(val_str) > MAX_COLUMN_WIDTH:
                            val_str = val_str[:MAX_COLUMN_WIDTH - 3] + "..."
                        cells.append(val_str.ljust(widths[i]))
                    print(" | ".join(cells))

                msg = f"\n({len(rows)} rows)"
                if truncated:
                    msg += f" [truncated at {MAX_ROWS}]"
                print(msg)
            else:
                print("Query executed (no result set returned)")

    except pymssql.Error as e:
        error_msg = str(e)
        if ("password" in error_msg.lower()
                or "login failed" in error_msg.lower()):
            error_msg = ("Authentication failed. "
                         "Check credentials in connections.json")
        print(f"Database error: {error_msg}")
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


TABLES_QUERY = """
    SELECT TABLE_SCHEMA, TABLE_NAME, TABLE_TYPE
    FROM INFORMATION_SCHEMA.TABLES
    WHERE TABLE_SCHEMA NOT IN ('sys', 'INFORMATION_SCHEMA', 'guest')
    ORDER BY TABLE_SCHEMA, TABLE_NAME
"""

SCHEMA_QUERY = """
    SELECT c.TABLE_SCHEMA, c.TABLE_NAME, c.COLUMN_NAME, c.DATA_TYPE,
           c.IS_NULLABLE
    FROM INFORMATION_SCHEMA.COLUMNS c
    JOIN INFORMATION_SCHEMA.TABLES t
        ON c.TABLE_NAME = t.TABLE_NAME
        AND c.TABLE_SCHEMA = t.TABLE_SCHEMA
    WHERE c.TABLE_SCHEMA NOT IN ('sys', 'INFORMATION_SCHEMA', 'guest')
    ORDER BY c.TABLE_SCHEMA, c.TABLE_NAME, c.ORDINAL_POSITION
"""


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Execute read-only MSSQL queries",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s --list
  %(prog)s --db mydb --tables
  %(prog)s --db mydb --schema
  %(prog)s --db mydb --version
  %(prog)s --db mydb --query "SELECT TOP 10 * FROM users"
  %(prog)s --db mydb --query "SELECT * FROM users" --limit 100
        """)
    parser.add_argument("--config", "-c", type=Path,
                        help="Path to config JSON")
    parser.add_argument("--db", "-d", help="Database name to query")
    parser.add_argument("--query", "-q", help="SQL query to execute")
    parser.add_argument("--limit", "-l", type=int,
                        help="Limit rows returned (inserts TOP N)")
    parser.add_argument("--list", action="store_true",
                        help="List configured databases")
    parser.add_argument("--schema", "-s", action="store_true",
                        help="Show database schema")
    parser.add_argument("--tables", "-t", action="store_true",
                        help="List tables")
    parser.add_argument("--version", action="store_true",
                        help="Show SELECT @@VERSION output")
    parser.add_argument("--dirty-read", action="store_true",
                        help="Use READ UNCOMMITTED (dirty reads possible)")

    args = parser.parse_args()
    config = load_config(args.config)

    if args.list:
        list_databases(config)
        return

    if not args.db:
        print("Error: --db required. Use --list to see available databases.")
        sys.exit(1)

    db_config = find_database(config, args.db)

    if args.tables:
        execute_query(db_config, TABLES_QUERY, args.limit, args.dirty_read)
    elif args.schema:
        execute_query(db_config, SCHEMA_QUERY, args.limit, args.dirty_read)
    elif args.version:
        execute_query(db_config, "SELECT @@VERSION AS version",
                      None, args.dirty_read)
    elif args.query:
        execute_query(db_config, args.query, args.limit, args.dirty_read)
    else:
        print("Error: --query, --tables, --schema, or --version required")
        sys.exit(1)


if __name__ == "__main__":
    main()
