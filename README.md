# Vehicle Safety Recalls

**Author:** Cody Adams  
**Course:** DS 230 – Data-Centric Programming  
**Semester:** Fall 2026

## Project Overview

This project focuses on collecting and analyzing vehicle safety recall data from the National Highway Traffic Safety Administration (NHTSA) for vehicle model years between 2015 and 2025.

I chose this project because of my personal experience with vehicle safety recalls and my familiarity with parts of the recall process. I am interested in exploring the data behind recalls to better understand why they occur, how frequently they occur, and whether there are noticeable trends over time.

## Guiding Question

What trends can be identified in vehicle safety recalls for model years between 2015 and 2025?

### Additional Research Questions

- Which vehicle brands have the most recalls?
- Which vehicle brands have the fewest recorded recalls?
- What vehicle components are recalled most frequently?
- Are certain manufacturers more prone to specific types of recalls?
- How has the number of recalls changed over time?
- What is the percentage increase or decrease in recalls between years?

## Data Source

The data for this project will be collected using the National Highway Traffic Safety Administration (NHTSA) API.

- Website: https://www.nhtsa.gov/
- API: https://api.nhtsa.gov/

The data will include vehicle makes, models, model years, recall campaign numbers, affected components, recall descriptions, consequences, and recommended remedies.

## Project Approach

The project will be divided into several stages:

1. **Data Acquisition** – Collect vehicle recall information through the NHTSA API and store the results in separate JSON files for each model year.
2. **Data Cleaning** – Remove duplicate records, handle missing information, and use regular expressions to organize and categorize recall data.
3. **Database Development** – Design and populate a relational SQLite database to organize the collected information.
4. **Data Analysis** – Use SQL and Pandas to explore the data and answer the research questions.
5. **Data Visualization** – Create graphs and charts to display trends and communicate findings.

## Technologies

- Python
- NHTSA API
- JSON
- Regular Expressions
- SQLite
- SQL
- Pandas
- Matplotlib
- Jupyter Notebook
- Git and GitHub

## Running the Project

Install the Python Requests library:

```bash
python3 -m pip install requests
```

Run the data acquisition script:

```bash
python3 data_aquisition.py
```

Additional instructions will be added as the project develops.

## Project Goals

The goal of this project is to gain a better understanding of vehicle safety recalls while applying the data collection, processing, storage, and analysis concepts learned throughout DS 230.

This documentation will be updated throughout development to reflect improvements, challenges, and findings.
