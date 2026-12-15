
import csv
import json
import zipfile
import io
from pathlib import Path

YEAR = 2020
DATA = Path(__file__).resolve().parent / "data"


# --------------------------------
# Load existing API recall data
# --------------------------------

with open(
    DATA / f"recalls_{YEAR}_recovered.json",
    encoding="utf-8"
) as file:

    recalls = json.load(file)


# --------------------------------
# Identify collected records
# --------------------------------

collected_records = set()

for recall in recalls:

    key = (
        recall["Make"].strip().upper(),
        recall["Model"].strip().upper(),
        int(recall["ModelYear"]),
        recall["NHTSACampaignNumber"].strip().upper()
    )

    collected_records.add(key)


# --------------------------------
# Read official NHTSA dataset
# --------------------------------

official_records = set()

with zipfile.ZipFile(
    DATA / "FLAT_RCL_POST_2010.zip"
) as archive:

    filename = next(
        name for name in archive.namelist()
        if Path(name).name.upper().startswith("FLAT_RCL")
        and name.lower().endswith(".txt")
    )

    print("Reading:", filename)

    with archive.open(filename) as raw_file:

        text_file = io.TextIOWrapper(
            raw_file,
            encoding="latin-1"
        )

        reader = csv.reader(
            text_file,
            delimiter="\t",
            quoting=csv.QUOTE_NONE
        )

        for row in reader:

            if len(row) < 11:
                continue

            campaign = row[1].strip().upper()
            make = row[2].strip().upper()
            model = row[3].strip().upper()
            year = row[4].strip()
            recall_type = row[10].strip().upper()

            # Only include vehicle recalls
            if recall_type != "V":
                continue

            if year != str(YEAR):
                continue

            if not make or not model or not campaign:
                continue

            official_records.add((
                make,
                model,
                int(year),
                campaign
            ))


# --------------------------------
# Compare datasets
# --------------------------------

missing_records = official_records - collected_records

matching_records = official_records & collected_records

api_only_records = collected_records - official_records

official_vehicles = {
    record[:3] for record in official_records
}

collected_vehicles = {
    record[:3] for record in collected_records
}

missing_vehicles = official_vehicles - collected_vehicles

coverage = (
    len(matching_records) / len(official_records) * 100
    if official_records else 0
)


# --------------------------------
# Save missing records
# --------------------------------

missing_data = [
    {
        "make": make,
        "model": model,
        "year": year,
        "campaign_number": campaign
    }
    for make, model, year, campaign
    in sorted(missing_records)
]

with open(
    DATA / f"missing_recalls_{YEAR}.json",
    "w",
    encoding="utf-8"
) as file:

    json.dump(missing_data, file, indent=4)


# --------------------------------
# Save missing vehicles
# --------------------------------

missing_vehicle_data = [
    {
        "make": make,
        "model": model,
        "year": year
    }
    for make, model, year
    in sorted(missing_vehicles)
]

with open(
    DATA / f"missing_vehicles_{YEAR}.json",
    "w",
    encoding="utf-8"
) as file:

    json.dump(missing_vehicle_data, file, indent=4)


# --------------------------------
# Display results
# --------------------------------

print("\n==============================")
print("DATA VALIDATION FINISHED")
print("==============================")

print("Model Year:", YEAR)

print("\n--- Recall Records ---")

print("Raw API records:", len(recalls))
print("Unique API records:", len(collected_records))
print("Official records:", len(official_records))
print("Matching records:", len(matching_records))
print("Missing records:", len(missing_records))
print("API-only records:", len(api_only_records))

print("\n--- Vehicles ---")

print("Official vehicles:", len(official_vehicles))
print("Collected vehicles:", len(collected_vehicles))
print("Missing vehicles:", len(missing_vehicles))

print("\nDataset Coverage:", f"{coverage:.2f}%")
