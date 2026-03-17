import pendulum
from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.operators.empty import EmptyOperator
from airflow.operators.python import PythonOperator
from scripts.news_collector.producer_main import create_topic, produce_messages
from scripts.news_collector.processed_news_writer import news_writer
from scripts.insert_from_db import insert_data_to_elastic

local_tz = pendulum.timezone("Asia/Seoul")

default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

with DAG(
    dag_id='news_collector_dag',
    default_args=default_args,
    description='A simple news collector DAG',
    start_date=datetime(2025, 5, 1, tzinfo=local_tz),
    catchup=False,
) as dag:

    start_task = EmptyOperator(
        task_id='start_task',
    )

    create_kafka_topic = PythonOperator(
        task_id='create_kafka_topic',
        python_callable=create_topic,
    )

    collect_news = PythonOperator(
        task_id='collect_news',
        python_callable=produce_messages,
    )
    
    preprocess_task = BashOperator(
        task_id='consumer_task',
        bash_command='docker exec jobmanager bash -c "flink run -py /opt/news_collector/flink_transform_job.py --detached"',
    )
    
    sink_to_db = PythonOperator(
        task_id='sink_task',
        python_callable=news_writer
    )
    
    sync_es = PythonOperator(
        task_id='sync_es',
        python_callable=insert_data_to_elastic
    )

    end_task = EmptyOperator(
        task_id='end_task',
    )

    start_task >> create_kafka_topic >> collect_news >> preprocess_task >> sink_to_db >> sync_es >> end_task