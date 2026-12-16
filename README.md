# Vehicle Safety Recalls

**Author:** Cody Adams  
**Course:** DS 230 – Data-Centric Programming  
**Semester:** Fall 2026  
**Project Status:** Analysis Completed

## Project Overview

This project focuses on collecting and analyzing vehicle safety recall data from the National Highway Traffic Safety Administration (NHTSA) for vehicle model years between 2015 and 2025.

I chose this project because of my personal experience with vehicle safety recalls and my familiarity with parts of the recall process. I wanted to better understand why recalls occur, how frequently they occur, and whether there are noticeable patterns across manufacturers, vehicle components, and model years.

## Guiding Question

What trends can be identified in vehicle safety recalls for model years between 2015 and 2025?

### Research Questions

1. Which vehicle makes have the most recalls?
2. Which vehicle makes have the fewest recorded recalls?
3. Which reporting manufacturers have the most recalls?
4. Which vehicle model years have accumulated the most recalls?
5. How have reported recalls changed from 2015 to 2025?
6. Which vehicle components are recalled most frequently?
7. Which specific make, model, and model-year combinations have the most recalls?
8. How many recall campaigns affect multiple model years?
9. What defect-related keywords appear most frequently in recall summaries?
10. Do manufacturers differ in the types of recalls they report?

## Data Source

The data was collected using the National Highway Traffic Safety Administration (NHTSA) API.

- Website: https://www.nhtsa.gov/
- API: https://api.nhtsa.gov/
- Model year range: 2015–2025

The collected information includes vehicle makes, models, model years, manufacturers, recall campaign numbers, affected components, recall descriptions, consequences, and recommended remedies.

## Project Development

### 1. Data Acquisition

The initial acquisition process focused on collecting recall data for the 2020 model year. After identifying incomplete requests and validating the collected information, the process was expanded to include all model years between 2015 and 2025.

The acquisition process was improved by implementing automatic retries, error tracking, and a SQLite progress database. This allowed interrupted collection processes to resume without repeating previously completed requests.

The original recall records were saved in separate JSON files for each model year.

### 2. Data Cleaning and Validation

The raw data was cleaned and standardized before being imported into the relational database.

The cleaning process included:

- Standardizing vehicle make and model names.
- Removing unnecessary whitespace.
- Standardizing date formats and Boolean values.
- Handling missing information.
- Checking for duplicate records.
- Validating recall campaign information.
- Identifying conflicting campaign records.

Cleaning and validation reports were generated to track data quality and verify consistency.

Regular expressions were also used within the notebook to demonstrate text normalization, validate campaign identifiers, and categorize recall summaries.

### 3. Relational Database

A relational SQLite database was developed to reduce repeated information and organize relationships between vehicle makes, models, recall campaigns, and components.

The final database contains six tables:

| Table | Purpose | Records |
|---|---|---:|
| Makes | Unique vehicle brands | 675 |
| Models | Models associated with each make | 5,136 |
| Vehicles | Model and year combinations | 18,226 |
| Recalls | Unique recall campaigns | 9,343 |
| Components | Affected component labels | 562 |
| Recall_Vehicles | Recall, vehicle, and component relationships | 47,411 |

Primary keys, foreign keys, unique constraints, and indexes were implemented to maintain database integrity and support efficient queries.

The final validation identified:

- 0 duplicate recall relationships.
- 0 conflicting recall campaigns.
- 0 foreign key violations.
- 5,115 campaigns affecting multiple model years.
- 9 records with missing component information, represented using an UNKNOWN component.

The database successfully passed its SQLite integrity checks.

### 4. Data Analysis

The Jupyter Notebook contains ten research questions that explore different aspects of the collected recall data.

SQL was used to retrieve, filter, join, group, and aggregate information from the relational database.

Pandas was used to organize query results, calculate percentages, compare manufacturers, and categorize recall information.

Regular expressions were used to identify common defect-related keywords within unstructured recall summaries.

### 5. Data Visualization

Matplotlib was used to create visual representations of the analysis, including:

- Horizontal bar charts.
- Historical trend line charts.
- Manufacturer comparison heatmaps.

The visualizations help identify patterns that may not be immediately noticeable when viewing raw query results.

## Key Findings

The completed analysis identified several patterns within the collected data.

| Finding | Result |
|---|---|
| Total unique recall campaigns | 9,343 |
| Make with the most recalls | Ford — 640 campaigns |
| Reporting manufacturer with the most recalls | Ford Motor Company — 634 campaigns |
| Model year with the most recalls | 2019 |
| Reporting year with the most recalls | 2021 |
| Most frequently recalled known component | Equipment: Other: Labels |
| Vehicle configuration with the most recalls | 2019 Mercedes-Benz Sprinter 250
