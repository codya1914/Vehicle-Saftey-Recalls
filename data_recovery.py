
import json
import time
from pathlib import Path
from collections import Counter

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


BASE_URL = "https://api.nhtsa.gov"
YEAR = 2020
DATA = Path(__file__).resolve().parent / "data"


# --------------------------------
# Automatic Retry Configuration
# --------------------------------

retry = Retry(
    total=2,
    backoff_factor=2,
    status_forcelist=[429, 500, 502, 503, 504],
    allowed_methods=["GET"],
    respect_retry_after_header=True,
    raise_on_status=False
)

session = requests.Session()

session.mount(
    "https://",
    HTTPAdapter(max_retries=retry)
)


# --------------------------------
# Retrieve API Data
# --------------------------------

def get_data(endpoint, params):

    try:

        response = session.get(
            BASE_URL + endpoint,
            params=params,
            timeout=30
        )

        # Handle NHTSA's empty 400 responses
        if response.status_code == 400 and endpoint == "/recalls/recallsByVehicle":

            try:
                data = response.json()

            except ValueError:
                response.raise_for_status()

            if (
                isinstance(data, dict)
                and data.get("Count") == 0
                and data.get("Message") == "Results returned successfully"
                and data.get("results") == []
            ):
                return []

        response.raise_for_status()

        data = response.json()

        # Validate API response
        if not isinstance(data, dict) or not isinstance(data.get("results"), list):
            raise ValueError("Invalid results format")

        if not all(isinstance(item, dict) for item in data["results"]):
            raise ValueError("Invalid result record")

        return data["results"]

    finally:

        time.sleep(0.5)


# --------------------------------
# Load JSON File
# --------------------------------

def load_json(path):

    with path.open(encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, list) or not all(isinstance(item, dict) for item in data):
        raise ValueError(f"Expected a JSON list of objects: {path}")

    return data


# --------------------------------
# Save JSON File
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


# --------------------------------
# Identify Duplicate Records
# --------------------------------

def record_key(record):

    # Only reject exact duplicate records.
    # The same campaign can affect multiple vehicles.

    return json.dumps(
        record,
        sort_keys=True,
        ensure_ascii=False
    )


# --------------------------------
# Recover Failed Requests
# --------------------------------

def recover_year(year):

    original = load_json(
        DATA / f"recalls_{year}.json"
    )

    errors = load_json(
        DATA / f"errors_{year}.json"
    )

    if any(item.get("year") != year or not item.get("make") for item in errors):
        raise ValueError("Unexpected year or missing make in error log")

    merged = original.copy()

    seen = {
        record_key(record) for record in merged
    }

    log = []


    # Record recovery results
    def log_result(status, make, model=None, **details):

        entry = {
            "year": year,
            "make": make,
            "status": status,
            **details
        }

        if model is not None:
            entry["model"] = model

        log.append(entry)

        print(
            f"  {make} {model or ''}: {status} {details}",
            flush=True
        )


    # Recover recalls for a specific model
    def recover_model(make, model):

        try:

            records = get_data(
                "/recalls/recallsByVehicle",
                {
                    "modelYear": year,
                    "make": make,
                    "model": model
                }
            )

            added = 0

            for record in records:

                key = record_key(record)

                if key not in seen:

                    merged.append(record)
                    seen.add(key)

                    added += 1

            log_result(
                "recovered" if records else "no_matching_recalls",
                make,
                model,
                returned=len(records),
                added=added
            )

        except (
            requests.RequestException,
            ValueError,
            KeyError
        ) as error:

            log_result(
                "failed",
                make,
                model,
                error=str(error)
            )


    # Save recovery progress
    def save_progress():

        save_json(
            DATA / f"recalls_{year}_recovered.json",
            merged
        )

        save_json(
            DATA / f"recovery_log_{year}.json",
            log
        )

        save_json(
            DATA / f"remaining_errors_{year}.json",
            [
                entry for entry in log
                if entry["status"] == "failed"
            ]
        )


    # Loop through original failed requests
    for index, item in enumerate(errors, start=1):

        make = item["make"]
        model = item.get("model")

        print(
            f"[{index}/{len(errors)}] "
            f"{make} {model or '(model list)'}",
            flush=True
        )

        # Recover a specific failed model
        if model is not None:

            recover_model(make, model)

        # Recover a failed manufacturer model list
        else:

            try:

                models = get_data(
                    "/products/vehicle/models",
                    {
                        "modelYear": year,
                        "make": make,
                        "issueType": "r"
                    }
                )

                names = sorted({
                    entry["model"] for entry in models
                })

            except (
                requests.RequestException,
                ValueError,
                KeyError
            ) as error:

                log_result(
                    "failed",
                    make,
                    error=str(error)
                )

            else:

                log_result(
                    "models_found" if names else "no_models",
                    make,
                    returned=len(names)
                )

                for name in names:

                    recover_model(make, name)

        # Save after every original failed request
        save_progress()


    # Final save
    save_progress()


    # --------------------------------
    # Final Recovery Summary
    # --------------------------------

    print("\n==============================")
    print("RECOVERY FINISHED")
    print("==============================")

    print("Original recall records:", len(original))

    print(
        "New recall records:",
        len(merged) - len(original)
    )

    print("Combined recall records:", len(merged))

    for status, count in Counter(
        entry["status"] for entry in log
    ).items():

        print(f"{status}: {count}")


# --------------------------------
# Main Program
# --------------------------------

if __name__ == "__main__":

    recover_year(YEAR)
