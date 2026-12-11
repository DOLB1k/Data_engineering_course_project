from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.python import PythonOperator

from src.extract import run_extract
from src.transform import run_transform_task
from src.quality import run_quality_task
from src.load import run_load_task

default_args = {
    "owner": "student",
    "retries": 3,
    "retry_delay": timedelta(minutes=25),
}

with DAG(
    dag_id="currency_rates_etl",
    description="Ежедневная загрузка курсов валют в DWH",
    schedule="0 6 * * *",
    start_date=datetime(2026, 9, 1),
    catchup=False,
    default_args=default_args,
    tags=["etl", "currency"],
) as dag:

    extract = PythonOperator(task_id="extract", python_callable=run_extract)
    transform = PythonOperator(task_id="transform", python_callable=run_transform_task)
    data_quality = PythonOperator(task_id="data_quality", python_callable=run_quality_task)
    load = PythonOperator(task_id="load", python_callable=run_load_task)

    extract >> transform >> data_quality >> load