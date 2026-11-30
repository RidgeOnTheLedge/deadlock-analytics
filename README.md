# Deadlock-Analytics
![Deadlock Analytics](images/header.png)

Deadlock-Analytics is a project dedicated to analyzing Deadlock game data to understand factors influencing player performance and match outcomes. It fetches data from the Deadlock-API, cleans it, and performs exploratory data analysis and predictive modeling.

## Project Overview
The project focuses on:
- Cleaning and processing raw Deadlock game data.
- Exploratory Data Analysis (EDA) on player stats and match results.
- Building machine learning models to predict match outcomes or evaluate player performance (e.g., lane efficiency).

## Requirements
- Python 3.x
- Dependencies listed in `Deadlock-Analytics/requirements.txt`

## Setup
1. Clone this repository.
2. Install dependencies:
   ```bash
   pip install -r Deadlock-Analytics/requirements.txt
   ```

## Usage
### Scripts
The core data processing logic is located in `Deadlock-Analytics/scripts/data_processing/`.
- `main.py`: Entry point for data processing pipelines. (TODO: Verify functionality)
- `api.py`: Handles interaction with the Deadlock-API.
- `transformations.py`: Data cleaning and transformation functions.

### Notebooks
The analysis is primarily conducted in Jupyter notebooks located in `Deadlock-Analytics/notebooks/`.
- `four_model_evaluation.ipynb`: Comparison of different models for match outcome prediction.
- `logistic_regression_model.ipynb`: Specific model implementation and analysis.
- `player_analysis.ipynb`: Analysis of player performance metrics.

## Data
- Raw data is stored in `Deadlock-Analytics/data/raw/`.
- Processed (silver/bronze) data is stored in `Deadlock-Analytics/data/processed/`.
- Data is sourced from `https://api.deadlock-api.com`.

## Environment Variables
- `TODO: Document required environment variables, if any.`

## Running Tests
- `TODO: Document how to run project tests.`

## Project Structure
```text
Deadlock-Analytics/
├── data/
│   ├── processed/    # Processed datasets
│   └── raw/          # Raw data files
├── notebooks/        # Jupyter notebooks for analysis
├── scripts/
│   └── data_processing/ # Data processing scripts
├── requirements.txt  # Project dependencies
└── README.md
```

## License
TODO: Specify license.
