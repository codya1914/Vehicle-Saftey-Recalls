import requests
import time

url = "https://api.nhtsa.gov/recalls/recallsByVehicle"

vehicles = [
    ("TESLA", "MODEL S (ALL VARIANTS)"),
    ("TESLA", "MODEL S"),
    ("TESLA", "MODEL X"),
    ("BMW", "3 SERIES"),
    ("BMW", "330I"),
    ("BMW", "M340I"),
    ("FORD", "F-150"),
    ("FORD", "EXPLORER")
]

for make, model in vehicles:

    response = requests.get(
        url,
        params={
            "modelYear": 2020,
            "make": make,
            "model": model
        },
        timeout=30
    )

    print("\n------------------------------")
    print(f"Vehicle: 2020 {make} {model}")
    print("Status Code:", response.status_code)

    try:
        data = response.json()
        print("Recall Records:", len(data["results"]))

    except (ValueError, KeyError):
        print("Invalid response:", response.text)

    time.sleep(0.5)