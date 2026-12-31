# Weather Data Engineering Pipeline

A containerized end-to-end data engineering project that extracts daily weather data from the Open-Meteo API, processes it through a Bronze, Silver, and Gold architecture, and orchestrates the pipeline using Apache Airflow.

## Project Overview

This project implements an automated weather data pipeline that collects daily weather information for six cities in Greece:

- Athens
- Thessaloniki
- Patras
- Heraklion
- Larissa
- Kavala

The pipeline extracts weather data from the Open-Meteo API, stores the original API responses in the Bronze layer, transforms and validates the data in the Silver layer, and organizes the final data into a dimensional model in the Gold layer.

Apache Airflow orchestrates the workflow, while PostgreSQL stores the data.

## Key Features

- Automated daily data extraction from the Open-Meteo API.
- Bronze, Silver, and Gold data architecture.
- Raw JSON storage using PostgreSQL JSONB.
- Data transformation and validation using Python and Pandas.
- Dimensional data modeling using a Star Schema.
- Daily pipeline orchestration with Apache Airflow.
- Retry configuration for failed tasks.
- Historical backfill for 30 days of weather data.
- Unit testing with pytest.
- Code quality checks using Ruff.
- Continuous Integration with GitHub Actions.
- Docker-based development environment.

## Architecture

```text
              Open-Meteo API
                    |
                    v
              Extract (Python)
                    |
                    v
              Bronze Layer
             Raw JSON Data
                    |
                    v
            Transform & Validate
                    |
                    v
               Silver Layer
             Clean Weather Data
                    |
                    v
              Gold Layer
               Star Schema
                    |
          +---------+---------+
          |                   |
          v                   v
   Monthly Summary      Rolling 30 Days
          Views               View
```

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data extraction and processing |
| Pandas | Data transformation |
| PostgreSQL 16 | Data storage |
| Apache Airflow 3.4.1 | Workflow orchestration |
| Docker Compose | Container management |
| SQLAlchemy | Database connectivity |
| pytest | Unit testing |
| Ruff | Linting and code quality |
| GitHub Actions | Continuous Integration |
| Open-Meteo API | Weather data source |

## Data Architecture

The project follows a three-layer data architecture.

### 1. Bronze Layer

Schema: `bronze`

Table: `weather_raw`

The Bronze layer stores the original API response as JSONB, together with the city and weather date.

- Preserves raw API data.
- Stores the original JSON payload.
- Uses a unique constraint on city and weather date.
- Supports UPSERT operations to update existing records.

### 2. Silver Layer

Schema: `silver`

Table: `weather_daily`

The Silver layer contains cleaned and structured weather data.

Data processing includes:

- Extracting daily weather measurements from the API response.
- Converting weather dates to the appropriate date format.
- Validating data types.
- Checking that maximum temperature is not lower than minimum temperature.
- Handling missing values appropriately.

The table contains:

- City
- Weather date
- Maximum temperature
- Minimum temperature
- Total precipitation
- Maximum wind speed
- Weather code
- Created timestamp

### 3. Gold Layer

Schema: `gold`

The Gold layer uses a Star Schema consisting of:

- `dim_city`
- `dim_date`
- `fact_weather_daily`

The fact table stores daily weather measurements and references the city and date dimensions.

The Gold layer also provides analytical views:

- `weather_monthly_summary`
- `weather_rolling_30_days`

These views support monthly weather analysis and rolling 30-day summaries.

## Airflow Orchestration

Apache Airflow manages and schedules the weather pipeline.

The DAG consists of the following tasks:

1. Extract weather data from the Open-Meteo API.
2. Load raw data into the Bronze layer.
3. Transform and validate data.
4. Load cleaned data into the Silver layer.
5. Load dimensional and fact data into the Gold layer.

### Scheduling

- Schedule: `@daily`
- Retries: 2
- Retry delay: 5 minutes
- Catchup: `False`

The extraction task uses the Airflow `data_interval_start` and subtracts one day to retrieve the previous day's weather data.

### Historical Backfill

A 30-day historical backfill was executed successfully to populate the database with previous weather records.

For a new historical backfill, the DAG's `start_date` must be set early enough to include the desired dates. Airflow's scheduling and catchup configuration must also be considered.

Example (run with the DAG unpaused):

```bash
docker compose exec airflow airflow backfill create --dag-id weather_pipeline --from-date 2026-12-01 --to-date 2026-12-30
```

## Project Structure

```text
weather-pipeline/
│
├── dags/
│   └── weather_pipeline.py
│
├── src/
│   ├── extract.py
│   ├── transform.py
│   ├── load.py
│   └── database.py
│
├── tests/
│   └── unit/
│       ├── test_extract.py
│       ├── test_transform.py
│       ├── test_load.py
│       ├── test_database.py
│       └── test_validation.py
│
├── screenshots/
│
├── .github/
│   └── workflows/
│       └── ci.yaml
│
├── .env.example
├── .gitignore
├── docker-compose.yaml
├── sql/
│   ├── 01_create_db.sql
│   ├── 02_init.sql
│   └── 03_views.sql
├── pyproject.toml
├── requirements.txt
└── README.md
```

## Prerequisites

Before running the project, make sure you have installed:

- Docker Desktop
- Git
- A web browser
- Internet connection

Python, PostgreSQL, and Airflow run inside Docker containers.

## Installation & Setup

### 1. Clone the repository

```bash
git clone https://github.com/vitsentsogk-jpg/weather-pipeline
cd weather-pipeline
```

### 2. Configure environment variables

Create your local `.env` file using the example:

```bash
cp .env.example .env
```

On Windows, you can also copy `.env.example` manually and rename the copy to `.env`.

Update the environment variables with your own credentials.

**Important:** Never commit your actual `.env` file or expose database credentials in the repository.

### 3. Start the containers

```bash
docker compose up -d
```

### 4. Access the services

| Service | Address |
|---|---|
| Airflow UI | http://localhost:8080 |
| pgAdmin | http://localhost:5050 |
| PostgreSQL | localhost:5433 |

### Airflow Login Credentials

When starting Airflow for the first time, a default administrator account is created.

- **Username:** `admin`
- **Password:** Generated automatically by Airflow.

To retrieve the generated password, run:

```bash
docker compose logs airflow | grep -i password
```

On Windows PowerShell, use:

```powershell
docker compose logs airflow | Select-String -Pattern "password"
```

Open http://localhost:8080 and log in using the credentials above.

### 5. Run the pipeline

Open the Airflow UI, locate the `weather_pipeline` DAG, and trigger a manual run.

Monitor the task execution through the Airflow Graph or Grid view.

## Testing

The project includes unit tests using pytest.

Run the unit tests inside the Airflow container:

```bash
docker compose exec airflow pip install pytest ruff
docker compose exec airflow python -m pytest tests/unit/ -v
```

Current test results:

- **31 unit tests passed.**

No database integration tests are included in the current test suite.

## Code Quality

Ruff is used to check Python code quality and formatting-related issues.

Run:

```bash
docker compose exec airflow ruff check .
```

## Continuous Integration

GitHub Actions automatically runs the project's quality checks when changes are pushed to the repository.

The CI workflow includes:

- Python environment setup.
- Dependency installation.
- Ruff checks.
- Unit tests using pytest.

This helps ensure that changes do not break the existing project functionality.

## Screenshots

### Airflow – Successful DAG Run

![Airflow Successful DAG Run](screenshots/airflow-success.png)

### Airflow – DAG Graph View

![Airflow DAG Graph](screenshots/airflow-graph.png)

### Gold Layer – Database

![Gold Layer Database](screenshots/gold-data.png)

## Future Improvements

Potential future improvements include:

- Adding more weather locations.
- Expanding analytical views.
- Improving monitoring and logging.
- Adding more automated data quality checks.
- Introducing additional historical analysis.

## License

This project is available for educational and portfolio purposes.