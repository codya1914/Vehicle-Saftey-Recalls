
import json
import sys
from pathlib import Path
from datetime import datetime
from collections import Counter


# Directory configuration

BASE_DIR = Path(__file__).resolve().parent

RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

START_YEAR = 2015
END_YEAR = 2025


# Clean text values

def clean_text(value):

    if value is None:
        return None

    value = str(value).strip()

    if not value:
        return None

    return value


# Standardize names

def clean_name(value):

    value = clean_text(value)

    if value is None:
        return None

    return " ".join(value.upper().split())


# Convert dates

def clean_date(value):

    value = clean_text(value)

    if value is None:
        return None

    formats = ["%d/%m/%Y", "%Y-%m-%d"]

    for date_format in formats:

        try:
            return datetime.strptime(
                value, date_format
            ).strftime("%Y-%m-%d")

        except ValueError:
            continue

    return None


# Standardize Boolean values

def clean_boolean(value):

    if isinstance(value, bool):
        return value

    if value is None:
        return None

    value = str(value).strip().lower()

    if value in ("true", "1", "yes"):
        return True

    if value in ("false", "0", "no"):
        return False

    return None


# Clean an individual recall record

def clean_record(record):

    try:
        model_year = int(record.get("ModelYear"))

    except (ValueError, TypeError):
        model_year = None

    cleaned = {
        "model_year": model_year,
        "make": clean_name(record.get("Make")),
        "model": clean_name(record.get("Model")),

        "campaign_number": clean_name(
            record.get("NHTSACampaignNumber")
        ),

        "manufacturer": clean_text(
            record.get("Manufacturer")
        ),

        "report_date": clean_date(
            record.get("ReportReceivedDate")
        ),

        "component": clean_name(
            record.get("Component")
        ),

        "summary": clean_text(
            record.get("Summary")
        ),

        "consequence": clean_text(
            record.get("Consequence")
        ),

        "remedy": clean_text(
            record.get("Remedy")
        ),

        "notes": clean_text(
            record.get("Notes")
        ),

        "park_it": clean_boolean(
            record.get("parkIt")
        ),

        "park_outside": clean_boolean(
            record.get("parkOutSide")
        ),

        "over_the_air_update": clean_boolean(
            record.get("overTheAirUpdate")
        ),

        "action_number": clean_text(
            record.get("NHTSAActionNumber")
        )
    }

    return cleaned


# Clean all records for a particular year

def clean_year(year):

    input_file = RAW_DIR / f"recalls_{year}.json"

    output_file = (
        PROCESSED_DIR / f"recalls_{year}_cleaned.json"
    )

    report_file = (
        PROCESSED_DIR / f"cleaning_report_{year}.json"
    )

    print(f"\nCleaning recall data for {year}...")

    with open(input_file, "r", encoding="utf-8") as file:
        raw_records = json.load(file)

    cleaned_records = []
    rejected_records = []

    seen_records = set()
    missing_values = Counter()

    duplicates_removed = 0
    invalid_dates = 0

    for record in raw_records:

        cleaned = clean_record(record)

        # Validate required identifying information

        if (
            cleaned["model_year"] != year
            or not cleaned["make"]
            or not cleaned["model"]
            or not cleaned["campaign_number"]
        ):

            rejected_records.append(record)
            continue

        # Track dates that could not be converted

        if (
            clean_text(record.get("ReportReceivedDate"))
            is not None
            and cleaned["report_date"] is None
        ):
            invalid_dates += 1

        # Remove identical cleaned records

        record_key = json.dumps(
            cleaned, sort_keys=True
        )

        if record_key in seen_records:
            duplicates_removed += 1
            continue

        seen_records.add(record_key)

        # Count missing values

        for field, value in cleaned.items():

            if value is None:
                missing_values[field] += 1

        cleaned_records.append(cleaned)

    # Count unique recall campaigns

    unique_campaigns = {
        record["campaign_number"]
        for record in cleaned_records
    }

    # Count unique vehicle combinations

    unique_vehicles = {
        (
            record["model_year"],
            record["make"],
            record["model"]
        )
        for record in cleaned_records
    }

    # Save cleaned records

    with open(output_file, "w", encoding="utf-8") as file:

        json.dump(
            cleaned_records,
            file,
            indent=4,
            ensure_ascii=False
        )

    # Create cleaning report

    report = {
        "model_year": year,
        "original_records": len(raw_records),
        "cleaned_records": len(cleaned_records),
        "duplicates_removed": duplicates_removed,
        "rejected_records": len(rejected_records),
        "invalid_dates": invalid_dates,
        "unique_campaigns": len(unique_campaigns),
        "unique_vehicles": len(unique_vehicles),
        "missing_values": dict(missing_values)
    }

    with open(report_file, "w", encoding="utf-8") as file:

        json.dump(report, file, indent=4)

    # Save rejected records for further review

    if rejected_records:

        rejected_file = (
            PROCESSED_DIR / f"rejected_{year}.json"
        )

        with open(
            rejected_file, "w", encoding="utf-8"
        ) as file:

            json.dump(rejected_records, file, indent=4)

    # Display cleaning results

    print(f"Original records:    {len(raw_records)}")
    print(f"Cleaned records:     {len(cleaned_records)}")
    print(f"Duplicates removed:  {duplicates_removed}")
    print(f"Rejected records:    {len(rejected_records)}")
    print(f"Invalid dates:       {invalid_dates}")
    print(f"Unique campaigns:    {len(unique_campaigns)}")
    print(f"Unique vehicles:     {len(unique_vehicles)}")

    print("\nMissing values:")

    for field, count in missing_values.items():
        print(f"  {field}: {count}")

    print(f"\nSaved: {output_file}")

    return report


# Main program

if __name__ == "__main__":

    reports = []

    # Clean a single year if specified

    if len(sys.argv) > 1:

        year = int(sys.argv[1])

        if not START_YEAR <= year <= END_YEAR:
            raise ValueError("Year is outside the project range.")

        reports.append(clean_year(year))

    # Otherwise clean every year

    else:

        for year in range(START_YEAR, END_YEAR + 1):

            reports.append(clean_year(year))

    print("\n--- Overall Cleaning Summary ---")

    fields = [
        "original_records",
        "cleaned_records",
        "duplicates_removed",
        "rejected_records",
        "invalid_dates"
    ]

    for field in fields:

        total = sum(report[field] for report in reports)

        print(f"{field}: {total}")
