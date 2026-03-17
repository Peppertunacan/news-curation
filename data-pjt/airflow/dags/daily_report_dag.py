import pendulum
from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.providers.apache.spark.operators.spark_submit import SparkSubmitOperator

local_tz = pendulum.timezone("Asia/Seoul")

default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

with DAG(
    dag_id='daily_report_dag',
    default_args=default_args,
    description='매일 새벽 1시에 Spark를 이용해 뉴스 리포트 생성',
    schedule_interval='0 1 * * *',
    start_date=datetime(2025, 5, 1, tzinfo=local_tz),
    catchup=False,
    tags=['daily', 'report', 'spark']
) as dag:
    
    submit_spark_job = SparkSubmitOperator(
        task_id='spark_daily_report',
        application='/opt/airflow/dags/scripts/spark_daily_report.py',
        conn_id='spark_default',
        application_args=['--date', '{{ ds }}'],
        conf={
            'spark.master': 'spark://spark-master:7077',
            "spark.hadoop.hadoop.user.name": "hdfs",
            "spark.hadoop.yarn.resourcemanager.address": "resourcemanager:8088",
            "spark.rpc.message.maxSize": "512",
            'spark.executor.memory': '2g',
            'spark.driver.memory': '2g',
            'spark.sql.shuffle.partitions': '200',
            'spark.default.parallelism': '200',
            'spark.hadoop.fs.defaultFS': 'hdfs://namenode:8020'
        }
    )

    notify_report_generated = BashOperator(
        task_id='notify_report_generated',
        bash_command=(
            'echo "리포트가 생성되었습니다: {{ ds }} 날짜의 이메일 보내기 "'
        )
    )
    
    submit_spark_job >> notify_report_generated
