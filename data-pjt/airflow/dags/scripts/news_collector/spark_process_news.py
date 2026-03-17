from pyspark.sql import SparkSession
from pyspark.sql.functions import explode, col, from_json, lit
from pyspark.sql.types import ArrayType, StringType
from dotenv import load_dotenv
import datetime
import json
import os

def convert_datetime(obj):
    if isinstance(obj, datetime.datetime):
        return obj.strftime('%Y-%m-%d %H:%M:%S')
    raise TypeError(f'Type {type(obj)} not serializable')

def main():
    env_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '.env'))
    load_dotenv(env_path)

    db_user = os.getenv('DB_USERNAME')
    db_password = os.getenv('DB_PASSWORD')
    db_host = os.getenv('DB_HOST')

    spark = SparkSession.builder.appName('News Keywords Processing').getOrCreate()

    yesterday_dt = datetime.datetime.now() - datetime.timedelta(days=1)
    yesterday = yesterday_dt.strftime('%Y-%m-%d')
    yesterday_compact = yesterday_dt.strftime('%Y%m%d')

    news_df = spark.read.format('jdbc')\
        .option('url', f'jdbc:postgresql://{db_host}:5432/news')\
        .option('dbtable', 'news_article')\
        .option('user', db_user)\
        .option('password', db_password)\
        .option('driver', 'org.postgresql.Driver')\
        .load()
    
    filtered_news_df = news_df.filter(col('write_date').startswith(yesterday))
    selected_df = filtered_news_df.select('write_date', 'category', 'keywords')
    
    articles_list = selected_df.rdd.map(lambda row: {
        'write_date': row['write_date'],
        'category': row['category'],
        'keywords': row['keywords']
    }).collect()

    selected_df = selected_df.withColumn(
        'keywords_array',
        from_json(col('keywords'), ArrayType(StringType()))
    )
    keywords_df = selected_df.select(explode(col('keywords_array')).alias('keyword'))

    keyword_trend_list = keywords_df.groupBy('keyword').count()\
        .orderBy(col('count').desc())\
        .rdd.map(lambda row: {
            'keyword': row['keyword'],
            'count': row['count']
        }).collect()
    
    category_stats_list = selected_df.groupBy('category').count()\
        .orderBy(col('count').desc())\
        .rdd.map(lambda row: {
            'category': row['category'],
            'article_count': row['count']
        }).collect()
    
    full_report = {
        'articles': articles_list,
        'keyword_trend': keyword_trend_list,
        'category_stats': category_stats_list
    }

    output_base = f'/batch/data/realtime'
    os.makedirs(output_base, exist_ok=True)

    with open(f'{output_base}/{yesterday_compact}.json', 'w', encoding='utf-8') as f:
        json.dump(full_report, f, ensure_ascii=False, indent=2, default=convert_datetime)
    
    spark.stop()

if __name__ == '__main__':
    main()