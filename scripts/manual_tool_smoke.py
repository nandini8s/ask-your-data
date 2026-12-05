"""Optional local smoke check for the campus database tools.

Run from the repository root after generating campus.db:
    python scripts/manual_tool_smoke.py
"""

from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from tools import get_schema, run_sql  # noqa: E402


def main():
    print("Database schema")
    print(get_schema())
    print("\nReading count")
    print(run_sql("SELECT COUNT(*) FROM readings"))
    print("\nUnknown table handling")
    print(run_sql("SELECT * FROM zebra"))
    print("\nWrite rejection")
    print(run_sql("DROP TABLE readings"))
    print("\nMulti-statement rejection")
    print(run_sql("SELECT 1; DROP TABLE readings"))
    print("\nDatabase remains readable")
    print(run_sql("SELECT COUNT(*) FROM readings"))


if __name__ == "__main__":
    main()
