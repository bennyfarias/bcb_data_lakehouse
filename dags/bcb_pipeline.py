from airflow import DAG
from airflow.operators.bash import BashOperator
from datetime import datetime, timedelta

default_args = {
    'owner': 'data_engineer',
    'depends_on_past': False,
    'email_on_failure': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=2),
}

with DAG(
    'bcb_medallion_pipeline',
    default_args=default_args,
    description='Pipeline ETL Dados Macroeconômicos Bacen',
    schedule_interval='@daily',
    start_date=datetime(2026, 3, 20), # Ajuste para buscar dias anteriores se quiser
    catchup=True, # Setado como True para ele rodar os dias anteriores até hoje e encher o Data Lake
    tags=['bacen', 'spark', 'portfolio'],
) as dag:


    install_deps = BashOperator(
        task_id='install_dependencies',
        bash_command='pip install pyspark==3.4.1 requests==2.31.0 pandas==2.0.3',
    )

    extract_bronze = BashOperator(
        task_id='extract_api_to_bronze',
        bash_command='python /opt/airflow/scripts/extract_bcb.py {{ ds }}',
    )

    process_silver = BashOperator(
        task_id='spark_bronze_to_silver',
        bash_command='python /opt/airflow/scripts/process_silver.py {{ ds }}',
    )

    process_gold = BashOperator(
        task_id='spark_silver_to_gold',
        bash_command='python /opt/airflow/scripts/process_gold.py',
    )

    install_deps >> extract_bronze >> process_silver >> process_gold