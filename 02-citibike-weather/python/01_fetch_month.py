"""Download one month of Citi Bike trips and store it as Parquet.

Usage:
    python python/01_fetch_month.py 202504

The raw zip and CSV are deleted after the Parquet file is written, so
only about a tenth of the downloaded size stays on disk.
"""

import shutil
import sys
import time
import zipfile
from pathlib import Path

import duckdb
import requests

# --------------------------------------------------
# 1. CONFIGURATION
# --------------------------------------------------

base_url = "https://s3.amazonaws.com/tripdata"

project_dir = Path(__file__).resolve().parents[1]
raw_dir = project_dir / "data" / "raw"
processed_dir = project_dir / "data" / "processed"

raw_dir.mkdir(parents=True, exist_ok=True)
processed_dir.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 2. DOWNLOAD ONE MONTH
# --------------------------------------------------

def download_month(month: str) -> Path:
    """Stream the zip for one month to disk and return its path."""

    url = f"{base_url}/{month}-citibike-tripdata.zip"
    zip_path = raw_dir / f"{month}-citibike-tripdata.zip"

    with requests.get(url, stream=True, timeout=(10, 300)) as response:
        response.raise_for_status()

        total = int(response.headers.get("content-length", 0))
        print(f"Downloading {url}")
        print(f"Size: {total / 1048576:.0f} MB")

        done = 0
        step = 100 * 1048576

        with zip_path.open("wb") as handle:
            for chunk in response.iter_content(chunk_size=1048576):
                handle.write(chunk)
                done += len(chunk)

                if done >= step:
                    step += 100 * 1048576
                    print(f"  {done / 1048576:.0f} MB")

    return zip_path


# --------------------------------------------------
# 3. UNZIP AND CONVERT TO PARQUET
# --------------------------------------------------

def convert_month(month: str, zip_path: Path) -> Path:
    """Extract the CSVs, write one Parquet file, then delete the raw files."""

    extract_dir = raw_dir / month
    extract_dir.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(zip_path) as archive:
        archive.extractall(extract_dir)

    csv_files = sorted(extract_dir.glob("*.csv"))

    if not csv_files:
        raise RuntimeError("No CSV file found inside the zip.")

    parquet_path = processed_dir / f"citibike_{month[:4]}-{month[4:]}.parquet"

    print(f"Reading {len(csv_files)} CSV file(s) into DuckDB")

    con = duckdb.connect()

    source = [str(path) for path in csv_files]

    con.execute(
        f"""
        COPY (
            SELECT *
            FROM read_csv_auto({source}, union_by_name = true)
        )
        TO '{parquet_path}'
        (FORMAT PARQUET, COMPRESSION ZSTD)
        """
    )

    rows = con.execute(
        f"SELECT count(*) FROM '{parquet_path}'"
    ).fetchone()[0]

    first = con.execute(
        f"SELECT min(started_at), max(ended_at) FROM '{parquet_path}'"
    ).fetchone()

    con.close()

    size = parquet_path.stat().st_size / 1048576

    print(f"Rows: {rows:,}")
    print(f"Date range: {first[0]} to {first[1]}")
    print(f"Parquet size: {size:.0f} MB")

    shutil.rmtree(extract_dir)
    zip_path.unlink()

    return parquet_path


# --------------------------------------------------
# 4. MAIN
# --------------------------------------------------

def main() -> None:
    """Fetch the month given on the command line."""

    if len(sys.argv) != 2 or len(sys.argv[1]) != 6:
        raise SystemExit("Usage: python python/01_fetch_month.py 202504")

    month = sys.argv[1]

    parquet_path = (
        processed_dir / f"citibike_{month[:4]}-{month[4:]}.parquet"
    )

    if parquet_path.exists():
        print(f"Already done: {parquet_path.name}")
        return

    started = time.time()

    zip_path = download_month(month)
    convert_month(month, zip_path)

    print(f"Finished in {(time.time() - started) / 60:.1f} min")


if __name__ == "__main__":
    main()
