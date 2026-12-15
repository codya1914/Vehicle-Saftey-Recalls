
import json
from pathlib import Path
from collections import defaultdict, Counter


BASE_DIR = Path(__file__).resolve().parent

PROCESSED_DIR = BASE_DIR / "data" / "processed"

START_YEAR = 2015
END_YEAR = 2025


# Load all cleaned recall records

def load_records():

    records = []

    for year in range(START_YEAR, END_YEAR + 1):

        file_path = (
            PROCESSED_DIR / f"recalls_{year}_cleaned.json"
        )

        with open(file_path, "r", encoding="utf-8") as file:

            year_records = json.load(file)

        records.extend(year_records)

        print(f"Loaded {year}: {len(year_records)} records")

    return records


# Analyze unique entities

def analyze_entities(records):

    makes = set()
    models = set()
    vehicles = set()
    campaigns = set()
    components = set()

    relationships = Counter()

    campaign_years = defaultdict(set)

    for record in records:

        make = record["make"]
        model = record["model"]
        year = record["model_year"]

        campaign = record["campaign_number"]
        component = record["component"]

        makes.add(make)

        models.add((make, model))

        vehicles.add((make, model, year))

        campaigns.add(campaign)

        if component is not None:
            components.add(component)

        relationships[
            (campaign, make, model, year, component)
        ] += 1

        campaign_years[campaign].add(year)

    repeated_relationships = [
        {
            "campaign_number": key[0],
            "make": key[1],
            "model": key[2],
            "model_year": key[3],
            "component": key[4],
            "occurrences": count
        }
        for key, count in relationships.items()
        if count > 1
    ]

    results = {
        "total_records": len(records),
        "unique_makes": len(makes),
        "unique_models": len(models),
        "unique_vehicles": len(vehicles),
        "unique_campaigns": len(campaigns),
        "unique_components": len(components),
        "unique_relationships": len(relationships),

        "repeated_relationship_groups": len(
            repeated_relationships
        ),

        "extra_relationship_records": sum(
            count - 1
            for count in relationships.values()
            if count > 1
        ),

        "multi_year_campaigns": sum(
            len(years) > 1
            for years in campaign_years.values()
        )
    }

    return results, repeated_relationships


# Investigate conflicting campaign information

def analyze_conflicts(records):

    campaigns = defaultdict(list)

    for record in records:

        campaigns[record["campaign_number"]].append(record)

    fields = [
        "manufacturer",
        "report_date",
        "summary",
        "consequence",
        "remedy",
        "notes",
        "park_it",
        "park_outside",
        "over_the_air_update",
        "action_number"
    ]

    conflicts = []
    conflict_counts = Counter()

    for campaign, campaign_records in campaigns.items():

        conflicting_fields = {}

        for field in fields:

            values = {
                record[field]
                for record in campaign_records
                if record[field] is not None
            }

            if len(values) > 1:

                conflicting_fields[field] = sorted(
                    values,
                    key=str
                )

                conflict_counts[field] += 1

        if conflicting_fields:

            conflicts.append({
                "campaign_number": campaign,
                "record_count": len(campaign_records),
                "conflicting_fields": conflicting_fields
            })

    return conflicts, conflict_counts


# Identify missing values

def analyze_missing_values(records):

    missing_values = Counter()

    for record in records:

        for field, value in record.items():

            if value is None:

                missing_values[field] += 1

    return missing_values


# Main validation program

if __name__ == "__main__":

    records = load_records()

    entities, repeated_relationships = analyze_entities(
        records
    )

    conflicts, conflict_counts = analyze_conflicts(
        records
    )

    missing_values = analyze_missing_values(records)

    missing_components = [
        record
        for record in records
        if record["component"] is None
    ]

    print("\n--- Entity Summary ---")

    for field, count in entities.items():

        print(f"{field}: {count}")

    print("\n--- Campaign Conflicts ---")

    print(f"Campaigns with conflicts: {len(conflicts)}")

    for field, count in conflict_counts.items():

        print(f"{field}: {count}")

    print("\n--- Missing Values ---")

    for field, count in missing_values.items():

        print(f"{field}: {count}")

    print("\n--- Records Missing Components ---")

    for record in missing_components:

        print(
            record["campaign_number"],
            record["model_year"],
            record["make"],
            record["model"]
        )

    # Check a previously verified report date

    print("\n--- Date Spot Check ---")

    for record in records:

        if record["campaign_number"] == "19V859000":

            print("Campaign: 19V859000")
            print("Expected date: 2019-12-04")
            print("Actual date:", record["report_date"])

            break

    # Save full validation report

    report = {
        "entities": entities,
        "campaigns_with_conflicts": len(conflicts),
        "conflict_counts": dict(conflict_counts),
        "conflicts": conflicts,
        "missing_values": dict(missing_values),
        "missing_components": missing_components,
        "repeated_relationships": repeated_relationships
    }

    report_path = (
        PROCESSED_DIR / "validation_report.json"
    )

    with open(report_path, "w", encoding="utf-8") as file:

        json.dump(
            report,
            file,
            indent=4,
            ensure_ascii=False
        )

    print(f"\nValidation report saved: {report_path}")
