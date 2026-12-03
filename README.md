# NYC Taxi — Urban Mobility & Demand Intelligence

An end-to-end Data Science and Business Intelligence project combining large-scale data processing, SQL analytics, interactive Power BI dashboards, and machine learning to analyze urban mobility patterns and forecast taxi demand in New York City.

## Project Overview

This project transforms raw NYC Yellow Taxi trip records into actionable operational and business insights through a reproducible analytical pipeline.

The project consists of two main components:

- **Business Intelligence:** Analysis of 3.72 million taxi trip records from January 2026.
- **Demand Forecasting:** Analysis of 52.45 million recorded trips across 13 months, aggregated into hourly observations for machine learning.

## Key Results

| Metric | Result |
|---|---:|
| Historical taxi trips analyzed | 52.45 million |
| January 2026 trips | 3.72 million |
| January net recorded transaction amount | $108.69 million |
| Data quality pass rate | 95.44% |
| Average daily trips in January | 120,157 |
| Peak demand hour | 18:00 |
| Selected forecasting model | XGBoost |
| Test MAE | 365.22 trips/hour |
| Test RMSE | 568.24 trips/hour |
| Test WAPE | 7.29% |
| MAE reduction against naive baseline | 52.13% |

## Technology Stack

| Technology | Application |
|---|---|
| Python | Data processing, automation and machine learning |
| SQL | Data quality assessment, transformations and business analytics |
| DuckDB | Large-scale analytical queries on Parquet datasets |
| Pandas & NumPy | Data manipulation and feature engineering |
| Power BI & DAX | Interactive dashboards and business KPIs |
| Scikit-learn | Machine learning, evaluation and hyperparameter tuning |
| XGBoost | Hourly demand forecasting |
| Matplotlib | Exploratory analysis and model visualization |
| PyArrow | Parquet file inspection and processing |
| Git & GitHub | Version control and project documentation |

## Project Architecture

```mermaid
flowchart TD
    A[NYC TLC Raw Parquet Data]

    A --> B[January 2026 Trip Records]
    A --> C[January 2025 - January 2026 Trip Records]

    B --> D[Data Exploration and Quality Assessment]
    D --> E[DuckDB and SQL Transformations]
    E --> F[Processed Data with Quality Flags]
    F --> G[Business Analytics and Aggregation]
    G --> H[Dimensional Power BI Data Model]

    C --> I[Hourly Demand Aggregation]
    I --> J[Time Series Validation and EDA]
    J --> K[Feature Engineering]
    K --> L[Chronological Data Splitting]
    L --> M[Machine Learning and Hyperparameter Tuning]
    M --> N[Model Evaluation and Selection]
    N --> O[Residual Analysis]

    H --> P[Power BI Interactive Report]
    O --> P
```

## Data Engineering and Data Quality

The analytical pipeline includes:

- Inspection of raw Parquet datasets and their schemas.
- Detection of missing values, invalid timestamps, extreme distances and anomalous transaction amounts.
- Creation of data quality flags without unnecessarily removing original records.
- SQL-based aggregation and validation.
- Reconciliation of analytical datasets against source records.
- Development of a dimensional Power BI data model.

The January 2026 analytical dataset contains 3,724,882 in-period trip records. Of these, 95.44% satisfy the defined distance and duration quality rules.

## Business Intelligence and Dashboards

The Power BI report consists of four interactive analytical pages.

### 1. Executive Overview

![Executive Overview](Dashboards/screenshots/01_executive_overview.png)

- Total trip volume
- Net recorded transaction amount
- Data quality indicators
- Daily demand trends
- Borough-level demand
- Payment method distribution

### 2. Demand and Operations

![Demand and Operations](Dashboards/screenshots/02_demand_and_operations.png)

- Hourly demand patterns
- Weekday versus weekend behavior
- Average trip distance and duration
- Day-of-week and hour-of-day demand heatmap

### 3. Geographical and Financial Insights

![Geographical and Financial Insights](Dashboards/screenshots/03_geographical_financial_insights.png)

- Top pickup zones
- Geographical concentration of taxi demand
- Transaction amounts by borough
- Average positive trip amounts
- Credit card tipping behavior

### 4. Demand Forecasting and Model Performance

![Demand Forecasting](Dashboards/screenshots/04_demand_forecasting.png)

- Actual versus predicted demand
- Machine learning model comparison
- Hourly forecasting errors
- Forecast accuracy KPIs
- Business implications of forecasting performance

## Key Business Insights

- Manhattan accounts for approximately 85.39% of recorded January taxi pickups.
- The ten busiest pickup zones represent approximately 33.48% of total demand.
- Recorded taxi demand peaks at 18:00.
- Weekday mornings exhibit stronger demand than weekend mornings, while weekend nights exhibit higher activity.
- Exceptional demand disruptions highlight the potential value of incorporating weather, holiday and event information into forecasting models.

These findings could support fleet allocation, operational planning, demand monitoring and resource optimization.

## Machine Learning — Demand Forecasting

### Forecasting Objective

Predict citywide hourly Yellow Taxi trip volume one hour ahead, using historical demand observations and calendar-based features.

### Feature Engineering

The forecasting dataset incorporates 14 features, including:

- Hour of day
- Day of week
- Month
- Weekend indicator
- Historical demand lags
- Rolling demand averages

Lagged and rolling features are constructed using historical observations to avoid direct target leakage.

### Evaluation Strategy

A chronological data split was used instead of random sampling.

| Dataset | Period | Observations |
|---|---|---:|
| Training | January–November 2025, after feature warm-up | 7,510 |
| Validation | December 2025 | 744 |
| Test | January 2026 | 744 |

Hyperparameter optimization was conducted using time-series cross-validation.

The final model was selected according to validation MAE and subsequently refitted using the combined training and validation datasets.

### Model Performance

| Model | Test MAE | Test RMSE | Test WAPE |
|---|---:|---:|---:|
| Tuned XGBoost | 351.48 | 568.74 | 7.02% |
| **XGBoost (Selected)** | **365.22** | **568.24** | **7.29%** |
| Random Forest | 450.03 | 749.98 | 8.99% |
| Linear Regression | 509.00 | 716.94 | 10.17% |
| Naive Baseline | 762.94 | 998.89 | 15.24% |
| Weekly Seasonal Naive | 907.35 | 1,456.59 | 18.12% |
| Daily Seasonal Naive | 1,132.99 | 1,829.72 | 22.63% |

Although the tuned XGBoost model achieved a slightly lower test MAE, the original XGBoost model remains the selected model because it performed better on the validation dataset. This preserves the validation-based model selection strategy rather than selecting a model retrospectively using test performance.

### Forecasting Results

The selected XGBoost model:

- Reduces MAE by 52.13% compared with the naive baseline.
- Outperforms the naive baseline in 23 of 24 hourly categories.
- Achieves a test WAPE of 7.29%.
- Captures recurring daily and weekly demand patterns.

Residual analysis identifies exceptional demand periods and persistent forecasting errors as opportunities for further improvement.

## Repository Structure

```text
nyc-taxi-demand-intelligence/
├── Dashboards/
├── Data/
│   ├── Raw/
│   ├── aggregated/
│   └── forecasting/
├── models/
├── Notebooks/
├── Reports/
│   └── forecasting/
├── SQL/
├── .gitignore
├── requirements.txt
└── README.md
```

The Notebooks directory contains sequential Python scripts covering the analytical and machine learning workflow. SQL queries, trained models, aggregated datasets, evaluation metrics and visualizations are organized into their respective directories.

## Getting Started

### Environment

Python version used: **3.13.14**

Clone the repository and create a virtual environment:

```powershell
git clone https://github.com/stergioskoul/nyc-taxi-demand-intelligence.git
cd nyc-taxi-demand-intelligence

python -m venv .venv
.\.venv\Scripts\Activate.ps1

python -m pip install -r requirements.txt
```

### Data Availability

Raw trip records are publicly available from the NYC Taxi and Limousine Commission:

https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page

Download the Yellow Taxi monthly Parquet datasets from January 2025 through January 2026 and place them in `Data/Raw/`.

The taxi zone lookup table is also required for geographical analysis:

https://d37ci6vzurychx.cloudfront.net/misc/taxi_zone_lookup.csv

Save the file as `Data/Raw/taxi_zone_lookup.csv`.

Large raw and processed datasets are excluded from version control. Aggregated datasets and forecasting outputs are included to facilitate exploration without downloading the complete historical dataset.

### Reproducing the Analytical Pipeline

Run the Python scripts from the repository root using the
activated virtual environment.

| Scripts | Purpose |
|---|---|
| 01–03 | Data exploration, quality assessment and anomaly investigation |
| 04 | Generate the processed Parquet dataset |
| 05 | Execute individual SQL analytical queries |
| 06–07 | Export and validate Power BI analytical datasets |
| 08–10 | Generate, validate and explore hourly demand data |
| 11–12 | Feature engineering and chronological splitting |
| 13–17 | Baseline models, machine learning and hyperparameter tuning |
| 18 | Final model evaluation and model serialization |
| 19–20 | Residual analysis and forecasting visualizations |

For example:

```powershell
python Notebooks/04_create_clean_dataset.py
python Notebooks/06_export_powerbi_data.py
python Notebooks/07_validate_powerbi_model.py
```

The SQL runner (`05_run_sql.py`) allows individual queries
to be executed by changing its `SQL_FILE` variable.

Raw Parquet files are required to reproduce the complete
data processing pipeline. The included aggregated datasets
and forecasting outputs allow selected analytical and
modeling stages to be explored independently.

The project was developed and tested on Windows 11.
Folder paths have been standardized for cross-platform
compatibility, although execution on other operating
systems and installation in a fresh environment have
not been independently verified.

### Power BI

Open `Dashboards/NYC_Taxi_Intelligence.pbix` using Microsoft Power BI Desktop.

The report contains imported analytical data and can be explored without downloading the raw Parquet datasets.

To refresh the report:

1. Open Home → Transform data.
2. Select the `ProjectPath` parameter.
3. Set its value to the root directory of your cloned repository.
4. Select Close & Apply.
5. Refresh the report.

All seven data sources are dynamically configured through
a single Power Query parameter, improving portability
and simplifying data source management.

## Limitations and Future Improvements

- Recorded taxi pickups represent observed trip activity rather than total latent demand.
- Forecasts are evaluated in a rolling one-hour-ahead setting using previously observed demand, rather than as an independent month-ahead forecast.
- Historical timestamps are treated as local clock times, introducing daylight-saving-time considerations.
- Exploratory analysis included the eventual test period, so the test evaluation should be interpreted as a retrospective holdout rather than a completely blind evaluation.
- Weather, public holidays and major events are not explicitly included in the forecasting features.
- The forecasting model operates at citywide level rather than individual taxi zone level.

Potential extensions include external feature integration, zone-level forecasting, prediction intervals, automated data pipelines and evaluation on additional unseen months.

## Data Source

NYC Taxi and Limousine Commission — TLC Trip Record Data.

## Author

**Stergios Koulerdas**

MSc Data Science — University of Southern Denmark (SDU)

Interests: Data Science, Artificial Intelligence, Business Analytics and Digital Transformation.