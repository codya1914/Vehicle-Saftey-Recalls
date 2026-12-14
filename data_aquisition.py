import requests
import json
import os
import time

BASE_URL = "https://api.nhtsa.gov"
YEAR = 2020


# Send a request to the NHTSA API
def get_data(endpoint, params):

    response = requests.get(
        BASE_URL + endpoint,
        params=params,
        timeout=30
    )

    response.raise_for_status()

    data = response.json()

    # Make sure the response contains results
    if "results" not in data or not isinstance(data["results"], list):
        raise ValueError("Invalid API response")

    return data["results"]


# Get all unique makes for a year
def get_makes(year):

    results = get_data("/products/vehicle/makes", {
        "modelYear": year,
        "issueType": "r"
    })

    return sorted({
        vehicle["make"] for vehicle in results
    })


# Get all unique models for a make
def get_models(year, make):

    results = get_data("/products/vehicle/models", {
        "modelYear": year,
        "make": make,
        "issueType": "r"
    })

    return sorted({
        vehicle["model"] for vehicle in results
    })


# Get all recalls for a specific vehicle
def get_recalls(year, make, model):

    return get_data("/recalls/recallsByVehicle", {
        "modelYear": year,
        "make": make,
        "model": model
    })


# Save information into a JSON file
def save_json(filename, data):

    with open(filename, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)


# Collect all recalls for one year
def collect_year(year):

    yearly_recalls = []
    errors = []

    makes = get_makes(year)

    print(f"Collecting data for {year}")
    print(f"Total makes: {len(makes)}")

    for index, make in enumerate(makes, start=1):

        print(f"\n[{index}/{len(makes)}] {make}")

        # Retrieve models
        try:
            models = get_models(year, make)

        except (requests.RequestException, ValueError, KeyError) as error:

            print(f"ERROR: {error}")

            errors.append({
                "year": year,
                "make": make,
                "error": str(error)
            })

            models = []

        time.sleep(0.5)

        # Retrieve recalls for every model
        for model in models:

            try:

                recalls = get_recalls(year, make, model)

                yearly_recalls.extend(recalls)

                print(
                    f"  {year} {make} {model}: "
                    f"{len(recalls)} recalls"
                )

            except (requests.RequestException, ValueError, KeyError) as error:

                print(f"  ERROR: {error}")

                errors.append({
                    "year": year,
                    "make": make,
                    "model": model,
                    "error": str(error)
                })

            time.sleep(0.5)

        # Save progress after every make
        save_json(
            f"data/recalls_{year}.json",
            yearly_recalls
        )

        save_json(
            f"data/errors_{year}.json",
            errors
        )

        print(f"Total records collected: {len(yearly_recalls)}")

    # Final save
    save_json(f"data/recalls_{year}.json", yearly_recalls)
    save_json(f"data/errors_{year}.json", errors)

    print("\n==============================")
    print("COLLECTION FINISHED")
    print("==============================")
    print(f"Model Year: {year}")
    print(f"Total Makes: {len(makes)}")
    print(f"Total Recall Records: {len(yearly_recalls)}")
    print(f"Failed Requests: {len(errors)}")


# Main program
if __name__ == "__main__":

    os.makedirs("data", exist_ok=True)

    collect_year(YEAR)