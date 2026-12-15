
import requests
import json
import csv
import zipfile
import io
import sqlite3
import time
import argparse

from pathlib import Path
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


# --------------------------------
# Configuration
# --------------------------------

BASE_URL = "https://api.nhtsa.gov"

DATA = Path(__file__).resolve().parent / "data"

RAW = DATA / "raw"
API = DATA / "api"
VALIDATION = DATA / "validation"
PROCESSED = DATA / "processed"

SOURCE = DATA / "source" / "FLAT_RCL_POST_2010.zip"

RAW.mkdir(parents=True, exist_ok=True)
API.mkdir(parents=True, exist_ok=True)
VALIDATION.mkdir(parents=True, exist_ok=True)
PROCESSED.mkdir(parents=True, exist_ok=True)


# --------------------------------
# Automatic Retries
# --------------------------------

session = requests.Session()

retry = Retry(
    total=2,
    backoff_factor=2,
    status_forcelist=[429, 500, 502, 503, 504],
    allowed_methods=["GET"],
    respect_retry_after_header=True,
    raise_on_status=False
)

session.mount(
    "https://",
    HTTPAdapter(max_retries=retry)
)


# --------------------------------
# Extract Valid Vehicle Names
# --------------------------------

def get_vehicles(years):

    vehicles = {
        year: set() for year in years
    }

    with zipfile.ZipFile(SOURCE) as archive:

        filename = next(
            name for name in archive.namelist()
            if Path(name).name.upper().startswith("FLAT_RCL")
            and name.lower().endswith(".txt")
        )

        with archive.open(filename) as raw_file:

            reader = csv.reader(
                io.TextIOWrapper(
                    raw_file,
                    encoding="latin-1"
                ),
                delimiter="\t",
                quoting=csv.QUOTE_NONE
            )

            for row in reader:

                if len(row) < 11:
                    continue

                make = row[2].strip().upper()
                model = row[3].strip().upper()
                year = row[4].strip()
                recall_type = row[10].strip().upper()

                if recall_type != "V":
                    continue

                if not year.isdigit():
                    continue

                year = int(year)

                if year not in vehicles:
                    continue

                if not make or not model:
                    continue

                vehicles[year].add((make, model))

    return vehicles


# --------------------------------
# Retrieve Recall Information
# --------------------------------

def get_recalls(year, make, model):

    try:

        response = session.get(
            BASE_URL + "/recalls/recallsByVehicle",
            params={
                "modelYear": year,
                "make": make,
                "model": model
            },
            timeout=30
        )

        data = response.json()

        # Handle confirmed empty 400 responses
        if (
            response.status_code == 400
            and data.get("Count") == 0
            and data.get("Message")
                == "Results returned successfully"
            and data.get("results") == []
        ):
            return []

        response.raise_for_status()

        records = data.get("results")

        if not isinstance(records, list):
            raise ValueError("Invalid API results")

        return records

    finally:

        time.sleep(0.5)


# --------------------------------
# Progress Tracking Database
# --------------------------------

def create_progress_database():

    conn = sqlite3.connect(
        API / "acquisition_progress.db"
    )

    conn.execute("""
        CREATE TABLE IF NOT EXISTS requests (
            model_year INTEGER NOT NULL,
            make TEXT NOT NULL,
            model TEXT NOT NULL,
            status TEXT NOT NULL,
            results TEXT,
            error TEXT,

            PRIMARY KEY (model_year, make, model)
        )
    """)

    conn.commit()

    return conn


# --------------------------------
# Save Individual Request
# --------------------------------

def save_request(
    conn, year, make, model,
    status, records, error=None
):

    conn.execute("""
        INSERT OR REPLACE INTO requests
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        year,
        make,
        model,
        status,
        json.dumps(records),
        error
    ))

    conn.commit()


# --------------------------------
# Check Completed Requests
# --------------------------------

def already_completed(conn, year, make, model):

    result = conn.execute("""
        SELECT status
        FROM requests
        WHERE model_year = ?
          AND make = ?
          AND model = ?
    """, (year, make, model)).fetchone()

    return (
        result is not None
        and result[0] in ["success", "no_match"]
    )


# --------------------------------
# Save Yearly JSON Files
# --------------------------------

def save_json(path, data):

    temporary = path.with_suffix(".tmp")

    with temporary.open("w", encoding="utf-8") as file:

        json.dump(
            data,
            file,
            indent=4,
            ensure_ascii=False
        )

    temporary.replace(path)


def export_year(conn, year):

    records = []
    errors = []
    empty_results = []

    rows = conn.execute("""
        SELECT make, model, status, results, error
        FROM requests
        WHERE model_year = ?
        ORDER BY make, model
    """, (year,))

    for make, model, status, results, error in rows:

        if status == "success":

            records.extend(json.loads(results))

        elif status == "no_match":

            empty_results.append({
                "year": year,
                "make": make,
                "model": model
            })

        elif status == "failed":

            errors.append({
                "year": year,
                "make": make,
                "model": model,
                "error": error
            })

    save_json(
    RAW / f"recalls_{year}.json",
    records
    )

    save_json(
        API / f"errors_v2_{year}.json",
        errors
    )

    save_json(
        API / f"empty_results_{year}.json",
        empty_results
    )

    print("\n--- Export Summary ---")
    print("Model year:", year)
    print("Recall records:", len(records))
    print("Empty results:", len(empty_results))
    print("Failed requests:", len(errors))


# --------------------------------
# Collect Data for One Year
# --------------------------------

def collect_year(conn, year, vehicles):

    vehicles = sorted(vehicles)

    print("\n==============================")
    print("COLLECTING MODEL YEAR:", year)
    print("Vehicle combinations:", len(vehicles))
    print("==============================")

    try:

        for index, (make, model) in enumerate(
            vehicles, start=1
        ):

            if already_completed(
                conn, year, make, model
            ):
                print(
                    f"[{index}/{len(vehicles)}] "
                    f"{make} {model}: Already completed"
                )
                continue

            try:

                records = get_recalls(
                    year, make, model
                )

                status = (
                    "success" if records else "no_match"
                )

                save_request(
                    conn,
                    year,
                    make,
                    model,
                    status,
                    records
                )

                print(
                    f"[{index}/{len(vehicles)}] "
                    f"{make} {model}: "
                    f"{len(records)} records"
                )

            except (
                requests.RequestException,
                ValueError,
                AttributeError
            ) as error:

                save_request(
                    conn,
                    year,
                    make,
                    model,
                    "failed",
                    [],
                    str(error)
                )

                print("ERROR:", error)

    finally:

        export_year(conn, year)


# --------------------------------
# Main Program
# --------------------------------

def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--years",
        nargs="+",
        type=int,
        default=list(range(2015, 2026))
    )

    args = parser.parse_args()

    vehicles = get_vehicles(args.years)

    print("\nVehicle inventory:")

    for year in sorted(vehicles):

        print(year, ":", len(vehicles[year]))

    print(
        "Total vehicle combinations:",
        sum(len(items) for items in vehicles.values())
    )

    conn = create_progress_database()

    try:

        for year in sorted(vehicles):

            collect_year(
                conn,
                year,
                vehicles[year]
            )

    except KeyboardInterrupt:

        print("\nCollection stopped.")
        print("Progress has been saved.")
        print("Run again to continue.")

    finally:

        conn.close()
        session.close()


if __name__ == "__main__":

    main()
