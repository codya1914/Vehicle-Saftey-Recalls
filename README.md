# Vehicle Safety Recalls

**Author:** Cody Adams  
**Course:** DS 230 – Data-Centric Programming  
**Semester:** Fall 2026

## Project Overview

This project focuses on collecting and analyzing vehicle safety recall data from the National Highway Traffic Safety Administration (NHTSA) for vehicle model years between 2015 and 2025.

I chose this project because of my personal experience with vehicle safety recalls and my familiarity with parts of the recall process. I wanted to better understand the data behind recalls, why they occur, and whether there are noticeable patterns across manufacturers, components, and model years.

## Guiding Question

What trends can be identified in vehicle safety recalls for model years between 2015 and 2025?

### Research Questions

- Which vehicle brands have the most and fewest recorded recalls?
- Which manufacturers have the most recall campaigns?
- How have recall counts changed over time?
- What vehicle components are recalled most frequently?
- What types of defects are most common?
- Are certain manufacturers associated with specific types of defects?

## Data Source

The data was collected using the National Highway Traffic Safety Administration (NHTSA) API.

- Website: https://www.nhtsa.gov/
- API: https://api.nhtsa.gov/

The collected information includes vehicle makes, models, model years, recall campaign numbers, manufacturers, affected components, recall descriptions, consequences, and recommended remedies.

## Project Development

### 1. Data Acquisition

Vehicle recall information was collected through the NHTSA API.

The acquisition process initially focused on the 2020 model year. After validating the results and recovering incomplete requests, the process was expanded to cover model years from 2015 through 2025.

A SQLite progress database was implemented to track completed requests and allow interrupted collection processes to resume.

The raw data was stored in separate JSON files for each model year.

### 2. Data Cleaning and Validation

The collected records were cleaned and standardized before being imported into the database.

The cleaning process included:

- Standardizing vehicle names.
- Removing unnecessary whitespace.
- Converting dates.
- Handling missing values.
- Standardizing Boolean values.
- Removing duplicate records.
- Validating recall campaign information.

Cleaning and validation reports were generated to verify the consistency of the collected data.

### 3. Database Development

A relational SQLite database was created to organize the cleaned data.

The database contains six tables:

| Table | Records |
|---|---:|
| Makes | 675 |
| Models | 5,136 |
| Vehicles | 18,226 |
| Recalls | 9,343 |
| Components | 562 |
| Recall_Vehicles | 47,411 |

Primary keys, foreign keys, and unique constraints were implemented to maintain database integrity.

The validation process identified no repeated recall–vehicle–component relationships or conflicting recall campaign information.

### 4. Data Analysis

SQL and Pandas were used to retrieve, aggregate, compare, and analyze the collected information.

The analysis includes vehicle make rankings, manufacturer rankings, recall trends, percentage changes, component frequencies, and manufacturer defect comparisons.

Regular expressions were used to validate campaign identifier formats, demonstrate text normalization, and categorize recall summaries.

### 5. Data Visualization

Matplotlib was used to create visualizations that help communicate the findings.

These include:

- Horizontal bar charts.
- Historical trend line charts.
- Annual percentage change charts.
- Manufacturer defect category heatmaps.

The analysis and findings are documented in the Jupyter Notebook.

## Project Structure

    Vehicle-Saftey-Recalls/
    |
    |-- acquisition/
    |   |-- data_acquisition_v2.py
    |   |-- data_aquisition.py
    |   |-- data_recovery.py
    |   |-- data_validation.py
    |   |-- test_API.py
    |
    |-- cleaning/
    |   |-- data_cleaning.py
    |   |-- data_quality.py
    |
    |-- data/
    |   |-- raw/
    |   |-- processed/
    |   |-- api/
    |   |-- source/
    |   |-- validation/
    |
    |-- database/
    |   |-- schema.sql
    |
    |-- database_import.py
    |-- analysis.ipynb
    |-- requirements.txt
    |-- README.md
    |-- .gitignore

## Running the Project

### Install Dependencies

Run the following command from the project root:

    python3 -m pip install -r requirements.txt

### Run the Data Analysis

The collected data, cleaned data, and SQLite database are already included within the repository.

There is no need to collect the data again to perform the analysis.

    python3 -m jupyter notebook analysis.ipynb

Open the notebook and run all cells from beginning to end.

### Reproduce the Data Pipeline (Optional)

The data acquisition process may take a significant amount of time. Live API results may differ from the original collected data.

Back up the existing data before reproducing the pipeline.

#### Data Acquisition

    python3 acquisition/data_acquisition_v2.py

#### Data Cleaning

    python3 cleaning/data_cleaning.py

#### Data Validation

    python3 cleaning/data_quality.py

#### Database Creation

Back up or move the existing processed database before creating a new database.

    python3 -c "import sqlite3; from pathlib import Path; c=sqlite3.connect('data/processed/recalls.db'); c.executescript(Path('database/schema.sql').read_text()); c.close()"

#### Database Import

    python3 database_import.py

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

## Challenges and Improvements

One of the main challenges was collecting a large amount of information through an API while handling failed requests and incomplete results.

The acquisition process was improved by implementing automatic retries, request tracking, and recovery functionality.

Additional validation was implemented to identify missing information, duplicate relationships, and conflicting campaign information before importing the records into the database.

## Limitations

The dataset does not include actual vehicle production or sales quantities. Therefore, the results cannot determine which vehicle manufacturer is the safest or most reliable.

A single campaign may also affect multiple vehicle models and model years.

Newer vehicles have had less time to accumulate recalls, and regular expression classifications may overlap or identify keywords that are not the exact cause of a defect.

The analysis focuses on identifying descriptive trends rather than determining individual vehicle failure rates.

## Conclusion

This project demonstrates the complete data processing workflow, including API acquisition, JSON parsing, data cleaning, regular expressions, relational database development, SQL querying, data analysis, and visualization.

The project provided an opportunity to apply the concepts learned throughout DS 230 to a real-world dataset while developing a better understanding of vehicle safety recall information.

The final research findings are included within analysis.ipynb.
