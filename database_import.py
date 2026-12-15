
import sqlite3
import json
from pathlib import Path


# ==============================
# Configuration
# ==============================

BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "data" / "processed"
DB_PATH = BASE_DIR / "database" / "recalls.db"

START_YEAR = 2015
END_YEAR = 2025


# ==============================
# Insert or retrieve make
# ==============================

def get_make_id(cursor, make):

    cursor.execute("""
        INSERT INTO Makes (make_name)
        VALUES (?)
        ON CONFLICT(make_name) DO NOTHING
    """, (make,))

    cursor.execute("""
        SELECT make_id
        FROM Makes
        WHERE make_name = ?
    """, (make,))

    return cursor.fetchone()[0]


# ==============================
# Insert or retrieve model
# ==============================

def get_model_id(cursor, make_id, model):

    cursor.execute("""
        INSERT INTO Models (make_id, model_name)
        VALUES (?, ?)
        ON CONFLICT(make_id, model_name) DO NOTHING
    """, (make_id, model))

    cursor.execute("""
        SELECT model_id
        FROM Models
        WHERE make_id = ? AND model_name = ?
    """, (make_id, model))

    return cursor.fetchone()[0]


# ==============================
# Insert or retrieve vehicle
# ==============================

def get_vehicle_id(cursor, model_id, model_year):

    cursor.execute("""
        INSERT INTO Vehicles (model_id, model_year)
        VALUES (?, ?)
        ON CONFLICT(model_id, model_year) DO NOTHING
    """, (model_id, model_year))

    cursor.execute("""
        SELECT vehicle_id
        FROM Vehicles
        WHERE model_id = ? AND model_year = ?
    """, (model_id, model_year))

    return cursor.fetchone()[0]


# ==============================
# Insert or retrieve component
# ==============================

def get_component_id(cursor, component):

    if not component:
        component = "UNKNOWN"

    cursor.execute("""
        INSERT INTO Components (component_name)
        VALUES (?)
        ON CONFLICT(component_name) DO NOTHING
    """, (component,))

    cursor.execute("""
        SELECT component_id
        FROM Components
        WHERE component_name = ?
    """, (component,))

    return cursor.fetchone()[0]


# ==============================
# Insert recall campaign
# ==============================

def insert_recall(cursor, record):

    values = (
        record["campaign_number"],
        record.get("manufacturer"),
        record.get("report_date"),
        record.get("summary"),
        record.get("consequence"),
        record.get("remedy"),
        record.get("notes"),
        record.get("park_it"),
        record.get("park_outside"),
        record.get("over_the_air_update"),
        record.get("action_number")
    )

    cursor.execute("""
        INSERT INTO Recalls (
            campaign_number,
            manufacturer,
            report_date,
            summary,
            consequence,
            remedy,
            notes,
            park_it,
            park_outside,
            over_the_air_update,
            action_number
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(campaign_number) DO NOTHING
    """, values)

    # Ensure repeated campaigns contain consistent information.

    cursor.execute("""
        SELECT
            campaign_number,
            manufacturer,
            report_date,
            summary,
            consequence,
            remedy,
            notes,
            park_it,
            park_outside,
            over_the_air_update,
            action_number
        FROM Recalls
        WHERE campaign_number = ?
    """, (record["campaign_number"],))

    if cursor.fetchone() != values:
        raise ValueError(
            f"Conflicting campaign: {record['campaign_number']}"
        )


# ==============================
# Insert recall relationship
# ==============================

def insert_relationship(cursor, campaign_number,
                        vehicle_id, component_id):

    cursor.execute("""
        INSERT INTO Recall_Vehicles (
            campaign_number,
            vehicle_id,
            component_id
        )
        VALUES (?, ?, ?)
        ON CONFLICT(
            campaign_number,
            vehicle_id,
            component_id
        ) DO NOTHING
    """, (campaign_number, vehicle_id, component_id))


# ==============================
# Import a single record
# ==============================

def import_record(cursor, record):

    make_id = get_make_id(
        cursor,
        record["make"]
    )

    model_id = get_model_id(
        cursor,
        make_id,
        record["model"]
    )

    vehicle_id = get_vehicle_id(
        cursor,
        model_id,
        int(record["model_year"])
    )

    component_id = get_component_id(
        cursor,
        record["component"]
    )

    insert_recall(cursor, record)

    insert_relationship(
        cursor,
        record["campaign_number"],
        vehicle_id,
        component_id
    )


# ==============================
# Import a single year
# ==============================

def import_year(cursor, year):

    file_path = DATA_DIR / f"recalls_{year}_cleaned.json"

    if not file_path.exists():
        raise FileNotFoundError(file_path)

    with open(file_path, "r", encoding="utf-8") as file:
        records = json.load(file)

    if not isinstance(records, list):
        raise ValueError(f"Expected a list in {file_path}")

    print(f"Importing {year}: {len(records)} records")

    for record in records:
        import_record(cursor, record)

    return len(records)


# ==============================
# Database summary
# ==============================

def print_summary(cursor):

    tables = [
        "Makes",
        "Models",
        "Vehicles",
        "Recalls",
        "Components",
        "Recall_Vehicles"
    ]

    print("\n--- Database Summary ---")

    for table in tables:

        cursor.execute(f"SELECT COUNT(*) FROM {table}")

        count = cursor.fetchone()[0]

        print(f"{table:<20} {count:>10,}")


# ==============================
# Main program
# ==============================

def main():

    if not DB_PATH.exists():
        raise FileNotFoundError(DB_PATH)

    connection = sqlite3.connect(DB_PATH)

    try:

        connection.execute("PRAGMA foreign_keys = ON")
        cursor = connection.cursor()

        total_records = 0

        print("--- Starting Database Import ---\n")

        # Import everything in a single transaction.
        with connection:

            for year in range(START_YEAR, END_YEAR + 1):

                total_records += import_year(cursor, year)

            # Verify foreign key relationships.

            cursor.execute("PRAGMA foreign_key_check")

            violations = cursor.fetchall()

            if violations:
                raise ValueError(
                    f"Foreign key violations: {violations}"
                )

            cursor.execute("""
                SELECT COUNT(*) FROM Recall_Vehicles
            """)

            relationship_count = cursor.fetchone()[0]

            if relationship_count != total_records:
                raise ValueError(
                    f"Expected {total_records} relationships, "
                    f"found {relationship_count}"
                )

        print("\n--- Import Complete ---")

        print(f"Total records processed: {total_records:,}")

        print_summary(cursor)

    except Exception as error:

        print(f"\nImport failed: {error}")
        raise

    finally:

        connection.close()


if __name__ == "__main__":
    main()
