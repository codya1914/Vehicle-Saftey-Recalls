
import requests
import json
import os
import time

BASE_URL = "https://api.nhtsa.gov"


# Get all makes for a specific year
def get_makes(year):
    url = BASE_URL + "/products/vehicle/makes"

    response = requests.get(url, params={
        "modelYear": year,
        "issueType": "r"
    }, timeout=30)

    response.raise_for_status()

    data = response.json()

    return data["results"]


# Get all models for a specific make and year
def get_models(year, make):
    url = BASE_URL + "/products/vehicle/models"

    response = requests.get(url, params={
        "modelYear": year,
        "make": make,
        "issueType": "r"
    }, timeout=30)

    response.raise_for_status()

    data = response.json()

    return data["results"]


# Get all recalls for a specific vehicle
def get_recalls(year, make, model):
    url = BASE_URL + "/recalls/recallsByVehicle"

    response = requests.get(url, params={
        "modelYear": year,
        "make": make,
        "model": model
    }, timeout=30)

    response.raise_for_status()

    data = response.json()

    return data["results"]


# Collect and save recall data for an entire year
def collect_year(year):
    yearly_recalls = []
    errors = []

    makes = get_makes(year)

    for make_data in makes:
        make = make_data["make"]

        try:
            models = get_models(year, make)
        except requests.RequestException as error:
            errors.append({"make": make, "error": str(error)})
            continue

        for model_data in models:
            model = model_data["model"]

            print(f"Collecting: {year} {make} {model}")

            try:
                recalls = get_recalls(year, make, model)

                for recall in recalls:
                    record = {
                        "model_year": year,
                        "make": make,
                        "model": model,
                        **recall
                    }

                    yearly_recalls.append(record)

            except requests.RequestException as error:
                errors.append({
                    "make": make,
                    "model": model,
                    "error": str(error)
                })

            time.sleep(0.5)

    # Save yearly data
    file_name = f"data/raw/recalls_{year}.json"

    with open(file_name, "w", encoding="utf-8") as file:
        json.dump(yearly_recalls, file, indent=4)

    # Record any failed requests
    if errors:
        with open(f"data/failed/errors_{year}.json", "w") as file:
            json.dump(errors, file, indent=4)

    print(f"Finished collecting {year}")
    print(f"Total recall records: {len(yearly_recalls)}")
    print(f"Failed requests: {len(errors)}")


# Main program
if __name__ == "__main__":

    os.makedirs("data", exist_ok=True)

    for year in range(2015, 2026):
        collect_year(year)
