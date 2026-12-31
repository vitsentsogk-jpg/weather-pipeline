import logging
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pandas as pd
from airflow.sdk import dag, get_current_context, task

from src.extract import extract_w
from src.load import load_bronze, load_gold, load_silver
from src.transform import transform_w, validation_w

logger = logging.getLogger(__name__)

@dag(
    dag_id="weather_pipeline",
    start_date=datetime(2026,12,29, tzinfo=UTC),
    schedule="@daily",
    catchup=False,
    default_args={
        "retries":2,
        "retry_delay": timedelta(minutes=5) 
    }
)

def weather_pipeline():
    
    @task
    def extract_task():
        context_b = get_current_context()
        run_schedule = context_b["data_interval_start"].date() - timedelta(days=1)

        logger.info(f"We are extracting {run_schedule}")
        
        all_data = extract_w(run_schedule)
        return all_data

    @task
    def load_bronze_task(all_data):
        load_bronze(all_data)


    @task
    def transform_task(all_data):
        df_silver = transform_w(all_data)

        context = get_current_context()
        run_id = context["run_id"]

        data_path = Path("/opt/airflow/data") / run_id
        data_path.mkdir(parents=True, exist_ok=True)
    
        file_path = data_path / "silver_data.parquet"


        df_silver.to_parquet(file_path)
        return str(file_path)

    @task
    def validation_task(silver_file):

        data_path = Path(silver_file).parent
        
        df_silver = pd.read_parquet(silver_file)
        df_validated = validation_w(df_silver)

        validated_file = data_path / "validated_data.parquet"
        df_validated.to_parquet(validated_file)

        return str(validated_file)

    @task
    def load_silver_task(valid_silver):
        df_validated = pd.read_parquet(valid_silver)
        load_silver(df_validated)

    @task
    def load_gold_task(silv):
        df_validated = pd.read_parquet(silv)
        load_gold(df_validated)


    raw_data = extract_task()
    bronze = load_bronze_task(raw_data)
    clean_data = transform_task(raw_data)
    validated_data = validation_task(clean_data)
    silver = load_silver_task(validated_data)
    gold = load_gold_task(validated_data)

    # Dependencies
    bronze >> clean_data
    silver >> gold


weather_pipeline()
