"""Run every SQL file in order and print the result.

Usage:
    python python/04_run_sql.py          # all files
    python python/04_run_sql.py 02       # only files starting with 02

Results are printed and also written to data/results/<file>.csv.
"""

import sys
from pathlib import Path

import duckdb

# --------------------------------------------------
# 1. CONFIGURATION
# --------------------------------------------------

project_dir = Path(__file__).resolve().parents[1]
sql_dir = project_dir / "sql"
results_dir = project_dir / "data" / "results"
database_path = project_dir / "citibike.duckdb"

results_dir.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 2. RUN ONE FILE
# --------------------------------------------------

def run_file(con, path: Path) -> None:
    """Execute one SQL file and show the result."""

    query = path.read_text()

    frame = con.execute(query).df()

    output_path = results_dir / f"{path.stem}.csv"
    frame.to_csv(output_path, index=False)

    print(f"\n=== {path.name} ===")
    print(frame.head(15).to_string(index=False))
    print(f"Rows: {len(frame):,} | saved to {output_path.name}")


# --------------------------------------------------
# 3. MAIN
# --------------------------------------------------

def main() -> None:
    """Run the SQL files, in name order."""

    if not database_path.exists():
        raise SystemExit(
            "No database yet. Run python python/03_build_database.py first."
        )

    prefix = sys.argv[1] if len(sys.argv) > 1 else ""

    files = sorted(sql_dir.glob(f"{prefix}*.sql"))

    if not files:
        raise SystemExit("No SQL files matched.")

    con = duckdb.connect(str(database_path), read_only=True)

    for path in files:
        run_file(con, path)

    con.close()


if __name__ == "__main__":
    main()
