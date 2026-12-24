"""DAG ЛР № 8: сборка dbt-моделей (staging, витрина, метрики) после загрузки данных в raw.

Все DAG проекта используют одну и ту же логическую дату загрузки данных: `ingest_raw` и `dbt_build`
запускаются с одинаковой логической датой. Из неё берётся `{{ ds }}`: путь
`ingested_on={{ ds }}` в raw и переменная dbt `source_ingested_on`.
"""
import os
from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.providers.amazon.aws.sensors.s3 import S3KeySensor
from airflow.sensors.external_task import ExternalTaskSensor

DATASET_SLUG = "inside_airbnb_barcelona"
S3_CONN_ID = "s3_conn"

PROJECT_ROOT = os.environ.get("PROJECT_ROOT", "/opt/airflow/project")
DBT_DIR = f"{PROJECT_ROOT}/dbt"
# Каталог dbt в контейнере смонтирован только для чтения, поэтому служебные файлы dbt пишем в /tmp.
PROFILES_DIR = "/tmp/dbt_profiles"
DBT_COMMON_ARGS = (
    f"--project-dir {DBT_DIR} --profiles-dir {PROFILES_DIR} "
    "--target-path /tmp/dbt_target --log-path /tmp/dbt_logs "
    """--vars '{"source_ingested_on": "{{ ds }}"}'"""
)
# Подключение к S3 берётся из S3_ENDPOINT, S3_ACCESS_KEY и S3_SECRET_KEY контейнера Airflow.
PREPARE_PROFILES = (
    f"mkdir -p {PROFILES_DIR} && cp {DBT_DIR}/profiles.yml.example {PROFILES_DIR}/profiles.yml"
)

default_args = {
    "owner": "student",
    "depends_on_past": False,
    "email_on_failure": False,
    "retries": 1,
    "retry_delay": timedelta(minutes=1),
}

with DAG(
    dag_id="dbt_build",
    default_args=default_args,
    description="Сборка dbt-моделей Inside Airbnb (Барселона) после загрузки данных в raw",
    schedule=None,
    start_date=datetime(2026, 10, 1),
    catchup=False,
    max_active_runs=1,
    tags=["lab8", "dbt"],
) as dag:
    # Сенсор 1: DAG загрузки завершил задачу load_to_raw за ту же логическую дату.
    wait_for_ingest_raw = ExternalTaskSensor(
        task_id="wait_for_ingest_raw",
        external_dag_id="ingest_raw",
        external_task_id="load_to_raw",
        allowed_states=["success"],
        failed_states=["failed"],
        mode="reschedule",
        poke_interval=15,
        timeout=60 * 30,
    )

    # Сенсор 2: нужный объект действительно лежит в raw за эту дату.
    wait_for_raw_listings = S3KeySensor(
        task_id="wait_for_raw_listings",
        bucket_key=f"s3://raw/{DATASET_SLUG}/ingested_on={{{{ ds }}}}/listings.csv.gz",
        aws_conn_id=S3_CONN_ID,
        mode="reschedule",
        poke_interval=15,
        timeout=60 * 30,
    )

    # staging и quarantine: модели с тегом staging и их тесты (ЛР № 3).
    dbt_build_staging = BashOperator(
        task_id="dbt_build_staging",
        bash_command=(
            f"{PREPARE_PROFILES} && "
            f"dbt build {DBT_COMMON_ARGS} --select tag:staging --exclude tag:mart_checks"
        ),
    )

    # Витрина и метрики: модели с тегом mart и все тесты, зависящие от них (ЛР № 4, 5, 7).
    dbt_build_marts = BashOperator(
        task_id="dbt_build_marts",
        bash_command=f"{PREPARE_PROFILES} && dbt build {DBT_COMMON_ARGS} --select tag:mart",
    )

    wait_for_ingest_raw >> wait_for_raw_listings >> dbt_build_staging >> dbt_build_marts
