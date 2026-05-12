from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import subprocess

default_args = {
    'owner': 'ai_fiesta',
    'depends_on_past': False,
    'start_date': datetime(2024, 1, 1),
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

dag = DAG(
    'stock_market_pipeline',
    default_args=default_args,
    description='Automated ETL and ML pipeline',
    schedule_interval=timedelta(days=1),
)

def run_spark_batch():
    # Trigger the Spark Batch Job
    subprocess.run(["spark-submit", "/app/app/batch/historical_analysis.py"])

def train_ml_model():
    # Trigger the ML Retraining
    subprocess.run(["python", "/app/app/ml/train_model.py"])

t1 = PythonOperator(
    task_id='run_spark_batch_analysis',
    python_callable=run_spark_batch,
    dag=dag,
)

t2 = PythonOperator(
    task_id='retrain_ml_model',
    python_callable=train_ml_model,
    dag=dag,
)

t1 >> t2
