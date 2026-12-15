Vehicle Safety Recalls
Author: Cody Adams
Course: DS 230 – Data-Centric Programming
Semester: Fall 2026
Project Overview
This project collects and analyzes NHTSA vehicle safety recalls affecting model years 2015–2025. I chose this topic because of my personal experience with vehicle safety recalls and familiarity with parts of the recall process. I wanted to understand the data behind recalls and identify patterns across makes, manufacturers, components and years.
Guiding Question
What trends can be identified in vehicle safety recalls for model years between 2015 and 2025?

Additional questions:
- Which vehicle makes have the most and fewest recorded recalls, and which reporting manufacturers have the most?
- How have counts changed by vehicle model year and recall report year, including percentage change?
- Which components are recalled most frequently?
- What broad defect categories appear in recall summaries?
- How do these categories compare across manufacturers?
Data Source and Workflow
Data source: NHTSA and its API. The acquisition scripts request recalls by make, model and model year. A flat recall file provides a vehicle inventory. An initial 2020 collection was validated and recovered before collecting the complete model-year range. The revised acquisition script tracks request progress in SQLite and supports retries and resuming collection. Raw results are saved separately from cleaned data.

The cleaning script standardizes names, dates and Boolean values, handles missing information, rejects incomplete identifiers and removes exact duplicates. A separate quality script checks relationships and campaign consistency. The relational database stores makes, models, vehicles, recalls, components and their relationships. The analysis notebook documents the workflow, demonstrates regular expression validation and defect extraction, and uses SQL, Pandas and Matplotlib to explore the research questions.
Database summary
The saved validation report and import summary describe 47,411 recall–vehicle–component relationships, 9,343 unique campaigns, 675 makes, 5,136 models, 18,226 vehicle configurations and 562 component labels (including UNKNOWN). There were no duplicate relationships or conflicting campaign descriptions in the validation report. These figures refer to the collected dataset, not production volumes.
Repository Structure
Vehicle-Saftey-Recalls/
├── acquisition/             # API collection, validation and recovery
├── cleaning/                # Cleaning and quality checks
├── data/
│   ├── raw/                 # Original annual recall JSON files
│   ├── processed/           # Cleaned JSON, reports and recalls.db
│   ├── api/                 # Request progress and diagnostic files
│   ├── source/              # NHTSA flat-file inventory
│   └── validation/          # Initial comparison reports
├── database/
│   └── schema.sql           # Relational database schema
├── database_import.py       # SQLite population
├── analysis.ipynb           # Full workflow, analysis and findings
└── README.md
Running the Project
Use Python 3 and run commands from the repository root. Install dependencies:
python3 -m pip install requests pandas matplotlib jupyter
Run the analysis (recommended)
The raw data, cleaned data and SQLite database are already included. There is no need to download the data again to view the analysis.
python3 -m jupyter notebook analysis.ipynb
Run all cells from the beginning using the Python kernel. The notebook opens the database in read-only mode and generates findings and charts from the saved data.
Reproduce the data pipeline (optional)
The complete acquisition can take a long time and live API results may differ from the saved snapshot. Preserve the submitted files before rerunning acquisition.
python3 acquisition/data_acquisition_v2.py --years 2015 2016 2017 2018 2019 2020 2021 2022 2023 2024 2025
python3 cleaning/data_cleaning.py
python3 cleaning/data_quality.py
To initialize a new database, first back up or move an existing database out of data/processed/, then run:
python3 -c "import sqlite3; from pathlib import Path; c=sqlite3.connect('data/processed/recalls.db'); c.executescript(Path('database/schema.sql').read_text()); c.close()"
python3 database_import.py
Do not rebuild the database over an existing snapshot when the underlying records have changed.
Results and Limitations
See the executed analysis.ipynb for ranked tables, charts and findings generated from the collected records. A recall campaign can affect many models and years, so distinct campaign identifiers are used in the analysis. Counts do not measure vehicle safety or reliability: the dataset lacks actual production and sales volumes. Model years and report years measure different things, recent model years have had less time to accumulate recalls, and reporting manufacturer aliases are not consolidated. Regular expression categories are approximate and can overlap.
Technologies
Python, Requests, JSON, regular expressions, SQLite, SQL, Pandas, Matplotlib, Jupyter Notebook, Git and GitHub.
