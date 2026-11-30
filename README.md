# Vehicle-Saftey-Recalls

Vehicle-Saftey-Recalls/
│
├── .gitignore             # Tells Git which files to ignore (like secrets!)
├── README.md              # Project description and instructions
│
├── data_acquisition.py    # Your Python/Bash script to fetch data
│
├── data/
│   ├── raw/               # The original, unmodified API output lives here
│   │   └── recalls_2022.json
│   │   └── recalls_2023.json
│   │
│   └── processed/         # Your clean, analysis-ready data lives here
│       └── recalls.csv
│       └── manufacturers.csv
│
└── analysis.ipynb         # Your final Jupyter Notebook with the analysis
