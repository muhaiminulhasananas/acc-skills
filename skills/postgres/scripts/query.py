#!/usr/bin/env python3
"""Read-only PostgreSQL runner for the postgres skill.

Executes a single SELECT-family statement against a configured database.
Safety is layered: the SQL text is validated after comments and string
literals are stripped, and the connection itself is opened read-only, so a
validation miss still cannot write.

Usage:
    python3 query.py --list
    python3 query.py --db mydb --tables
    python3 query.py --db mydb --schema
    python3 query.py --db mydb --query "SELECT ..." [--limit 100] [--format json]
    python3 query.py --db mydb --query "SELECT ..." --dry-run   # validate only
"""

import argparse
import json
import os
import re
import stat
import sys
from pathlib import Path

try:
    import psycopg2
except ImportError:
    # Dry-run validation works without the driver; connecting does not.
    psycopg2 = None

SKILL_DIR = Path(__file__).resolve().parent.parent
CONFIG_PATHS = [
    SKILL_DIR / "connections.json",
    Path.home() / ".config" / "postgres-connections.json",
]
MAX_ROWS = 10_000
MAX_COL_WIDTH = 100
STATEMENT_TIMEOUT_MS = 30_000
LOCK_TIMEOUT_MS = 5_000
CONNECT_TIMEOUT_SEC = 10
DEFAULT_LIMIT = 100

# Statements that may run. Anything else is refused before connecting.
ALLOWED_FIRST_WORDS = ("SELECT", "WITH", "SHOW", "EXPLAIN")
# Keywords that must not appear anywhere in the (comment-stripped) statement,
# including inside a CTE body. EXPLAIN ANALYZE is refused separately because
# it executes the query it explains.
FORBIDDEN_KEYWORDS = (
    "INSERT", "UPDATE", "DELETE", "MERGE", "DROP", "TRUNCATE", "CREATE",
    "ALTER", "GRANT", "REVOKE", "COPY", "VACUUM", "CALL", "DO", "COMMENT",
    "SECURITY", "SET", "RESET", "LOCK",
)


class QueryGuard:
    """Validates one statement. Raises ValueError with a plain reason."""

    @staticmethod
    def _strip_comments_and_strings(sql):
        # Remove -- line comments and /* */ block comments first.
        no_comments = re.sub(r"--[^\n]*", " ", sql)
        no_comments = re.sub(r"/\*.*?\*/", " ", no_comments, flags=re.S)
        # Replace quoted strings and dollar-quoted bodies with blanks so a
        # word inside a value can never change the verdict.
        no_strings = re.sub(r"'(?:[^']|'')*'", "''", no_comments)
        no_strings = re.sub(r"\$(\w*)\$.*?\$\1\$", "''", no_strings, flags=re.S)
        return no_strings

    @classmethod
    def validate(cls, sql):
        if not sql or not sql.strip():
            raise ValueError("Empty query.")
        cleaned = cls._strip_comments_and_strings(sql).strip()
        upper = cleaned.upper()
        first_word = re.match(r"[A-Z]+", upper)
        if not first_word or first_word.group(0) not in ALLOWED_FIRST_WORDS:
            raise ValueError(
                "Only read-only statements are allowed "
                "(SELECT, WITH, SHOW, EXPLAIN)."
            )
        if re.search(r"\bEXPLAIN\s+ANALYZE\b", upper):
            raise ValueError(
                "EXPLAIN ANALYZE executes the query. Run plain EXPLAIN, or "
                "approve EXPLAIN ANALYZE explicitly for this one statement."
            )
        body = cleaned.rstrip().rstrip(";").strip()
        if ";" in body:
            raise ValueError(
                "Multiple statements are not allowed. Run one statement at a time."
            )
        for keyword in FORBIDDEN_KEYWORDS:
            if re.search(r"\b" + re.escape(keyword) + r"\b", upper):
                raise ValueError(
                    f"Forbidden keyword in a read-only query: {keyword}."
                )
        if re.search(r"\bWITH\b.*\b(INSERT|UPDATE|DELETE|MERGE)\b", upper, re.S):
            raise ValueError(
                "Data-modifying CTEs (WITH ... INSERT/UPDATE/DELETE) are not allowed."
            )
        return body

    @staticmethod
    def add_default_limit(sql, limit):
        """Append LIMIT only to a top-level SELECT that has none."""
        if limit is None:
            limit = DEFAULT_LIMIT
        if re.search(r"\bLIMIT\s+\d+", sql, re.IGNORECASE):
            return sql
        stripped = sql.rstrip().rstrip(";")
        if stripped.lstrip().upper().startswith("SELECT"):
            return f"{stripped} LIMIT {limit}"
        return sql


def _config_permissions_ok(path):
    if os.name == "nt":
        return True
    mode = path.stat().st_mode
    return not (mode & stat.S_IRWXG or mode & stat.S_IRWXO)


def load_connections(config_arg=None):
    """Load the connections file. Refuses a file others can read."""
    candidates = ([Path(config_arg)] if config_arg else []) + CONFIG_PATHS
    env_url = os.environ.get("DATABASE_URL")
    if not config_arg and env_url:
        return {"databases": [{
            "name": "env",
            "description": "Connection from DATABASE_URL",
            "dsn": env_url,
        }]}
    for path in candidates:
        if path.exists():
            if not _config_permissions_ok(path):
                print(f"Error: {path} is readable by others.")
                print(f"Run: chmod 600 {path}")
                sys.exit(1)
            with open(path) as handle:
                data = json.load(handle)
            for entry in data.get("databases", []):
                missing = [f for f in ("name", "host", "database", "user", "password")
                           if f not in entry and "dsn" not in entry]
                if missing:
                    print(f"Error: database '{entry.get('name', '?')}' is missing: "
                          f"{', '.join(missing)}")
                    sys.exit(1)
            return data
    print("Config not found. Searched:")
    for path in candidates:
        print(f"  - {path}")
    print("Copy references/connections.example.json to connections.json, "
          "fill in your own values, then run: chmod 600 connections.json")
    sys.exit(1)


def pick_database(config, name):
    for entry in config.get("databases", []):
        if entry.get("name", "").lower() == name.lower():
            return entry
    names = ", ".join(e.get("name", "?") for e in config.get("databases", []))
    print(f"Database '{name}' not found. Available: {names or 'none'}")
    sys.exit(1)


def open_connection(entry):
    if psycopg2 is None:
        print("Error: psycopg2 is not installed. Run: pip install -r requirements.txt")
        sys.exit(1)
    kwargs = {
        "connect_timeout": CONNECT_TIMEOUT_SEC,
        "options": (
            f"-c statement_timeout={STATEMENT_TIMEOUT_MS} "
            f"-c lock_timeout={LOCK_TIMEOUT_MS}"
        ),
    }
    if "dsn" in entry:
        conn = psycopg2.connect(entry["dsn"], **kwargs)
    else:
        conn = psycopg2.connect(
            host=entry["host"], port=entry.get("port", 5432),
            database=entry["database"], user=entry["user"],
            password=entry["password"], sslmode=entry.get("sslmode", "prefer"),
            **kwargs,
        )
    # Primary protection: the session itself refuses writes.
    conn.set_session(readonly=True, autocommit=True)
    return conn


def fetch_rows(cursor):
    rows = []
    while len(rows) < MAX_ROWS:
        batch = cursor.fetchmany(1000)
        if not batch:
            break
        rows.extend(batch)
    truncated = len(rows) >= MAX_ROWS
    return rows[:MAX_ROWS], truncated


def render_table(columns, rows):
    widths = [min(len(col), MAX_COL_WIDTH) for col in columns]
    for row in rows:
        for i, value in enumerate(row):
            text = "<NULL>" if value is None else str(value)
            widths[i] = min(max(widths[i], len(text)), MAX_COL_WIDTH)
    header = " | ".join(col[:MAX_COL_WIDTH].ljust(widths[i])
                        for i, col in enumerate(columns))
    print(header)
    print("-" * len(header))
    for row in rows:
        cells = []
        for i, value in enumerate(row):
            text = "<NULL>" if value is None else str(value)
            if len(text) > MAX_COL_WIDTH:
                text = text[:MAX_COL_WIDTH - 3] + "..."
            cells.append(text.ljust(widths[i]))
        print(" | ".join(cells))


def run_query(entry, sql, limit, output_format):
    QueryGuard.validate(sql)
    sql = QueryGuard.add_default_limit(sql, limit)
    conn = None
    try:
        conn = open_connection(entry)
        with conn.cursor() as cur:
            cur.execute(sql)
            if not cur.description:
                print("Query executed (no result set returned).")
                return
            columns = [d[0] for d in cur.description]
            rows, truncated = fetch_rows(cur)
            if output_format == "json":
                payload = {
                    "columns": columns,
                    "rows": [[None if v is None else v for v in r] for r in rows],
                    "row_count": len(rows),
                    "truncated": truncated,
                }
                print(json.dumps(payload, indent=2, default=str))
            else:
                render_table(columns, rows)
                suffix = f"\n({len(rows)} rows)"
                if truncated:
                    suffix += f" [truncated at {MAX_ROWS}]"
                print(suffix)
    except psycopg2.Error as exc:
        message = str(exc)
        if "password" in message.lower() or "authentication" in message.lower():
            message = "Authentication failed. Check the credentials in connections.json."
        print(f"Database error: {message}")
        sys.exit(1)
    finally:
        if conn:
            conn.close()


def list_databases(config):
    print("Configured databases:\n")
    for entry in config.get("databases", []):
        print(f"  [{entry['name']}]")
        if "dsn" not in entry:
            print(f"    Host: {entry['host']}:{entry.get('port', 5432)}")
            print(f"    Database: {entry['database']}")
        print(f"    Description: {entry.get('description', 'No description')}\n")


def main():
    parser = argparse.ArgumentParser(
        description="Run one read-only PostgreSQL statement.")
    parser.add_argument("--config", "-c", help="Path to connections.json")
    parser.add_argument("--db", "-d", help="Database name to query")
    parser.add_argument("--query", "-q", help="SQL statement to run")
    parser.add_argument("--limit", "-l", type=int, default=DEFAULT_LIMIT,
                        help="Rows to return (default 100, max 10000)")
    parser.add_argument("--list", action="store_true",
                        help="List configured databases")
    parser.add_argument("--tables", "-t", action="store_true", help="List tables")
    parser.add_argument("--schema", "-s", action="store_true",
                        help="Show table schemas")
    parser.add_argument("--format", choices=("table", "json"), default="table",
                        help="Output format")
    parser.add_argument("--dry-run", action="store_true",
                        help="Validate the query without connecting")
    args = parser.parse_args()

    if args.dry_run and not args.query:
        parser.error("--dry-run needs --query.")
    if args.dry_run:
        try:
            QueryGuard.validate(args.query)
        except ValueError as exc:
            print(f"Rejected: {exc}")
            sys.exit(1)
        print("Accepted: read-only, single statement.")
        return

    config = load_connections(args.config)
    if args.list:
        list_databases(config)
        return
    if not args.db:
        print("Error: --db is required. Use --list to see configured databases.")
        sys.exit(1)
    entry = pick_database(config, args.db)

    if args.tables:
        sql = ("SELECT table_schema, table_name, table_type "
               "FROM information_schema.tables "
               "WHERE table_schema NOT IN ('pg_catalog', 'information_schema') "
               "ORDER BY table_schema, table_name")
    elif args.schema:
        sql = ("SELECT c.table_schema, c.table_name, c.column_name, "
               "c.data_type, c.is_nullable "
               "FROM information_schema.columns c "
               "JOIN information_schema.tables t "
               "  ON c.table_name = t.table_name "
               " AND c.table_schema = t.table_schema "
               "WHERE c.table_schema NOT IN ('pg_catalog', 'information_schema') "
               "ORDER BY c.table_schema, c.table_name, c.ordinal_position")
    elif args.query:
        sql = args.query
    else:
        print("Error: one of --query, --tables, or --schema is required.")
        sys.exit(1)
    run_query(entry, sql, args.limit, args.format)


if __name__ == "__main__":
    main()
