import os
import json
import psycopg2
from datetime import datetime
from dotenv import load_dotenv
from kafka import KafkaConsumer
from hdfs import InsecureClient
from kafka.errors import KafkaTimeoutError


def insert_to_postgresql(value, cursor):
    embedding = value['embedding']
    embedding_str = f'[{",".join(map(str, embedding))}]' if embedding else None

    cursor.execute(
        '''
        INSERT INTO news_article (
            title, writer, write_date, category, content, url, keywords, embedding
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (url) DO NOTHING
        ''',
        (
            value['title'],
            value['writer'],
            datetime.fromisoformat(value['write_date']),
            value['category'],
            value['content'],
            value['url'],
            json.dumps(value['keywords'], ensure_ascii=False),
            embedding_str
        )
    )
    if cursor.rowcount == 0:
        print(f"[DB 중복 기사 존재] {value['title']}")
        return False
    else:
        print(f"[DB 적재] {value['title']}")
        return True


def insert_to_hadoop(value, hdfs_path, namenode_url):
    try:
        dt = datetime.fromisoformat(value['write_date'])
        file_date = dt.strftime("%Y-%m-%d")
        hdfs_file = f"{hdfs_path}{file_date}.jsonl"
        
        # 데이터 필터링
        filtered_data = {
            'write_date': value['write_date'],
            'category': value['category'],
            'keywords': value['keywords']
        }
        
        json_data = json.dumps(filtered_data, ensure_ascii=False)
        encoded_data = f"{json_data}\n".encode('utf-8')

        # 수정된 연결 방식
        client = InsecureClient(namenode_url, user='hadoop')
        
        if client.status(hdfs_file, strict=False):
            client.write(hdfs_file, data=encoded_data, append=True)
            print(f"[HDFS 적재] {value['title']} (추가됨)")
        else:
            client.write(hdfs_file, data=encoded_data, overwrite=True)
            print(f"[HDFS 적재] {value['title']} (새 파일 생성됨)")
        
            
    except Exception as e:
        print(f"HDFS 적재 실패: {str(e)}")

def news_writer():
    print("[뉴스 데이터베이스 Writer 시작]")

    # .env 로드
    env_path = os.path.abspath('/app/.env')
    if os.path.exists(env_path):
        load_dotenv(dotenv_path=env_path)
    else:
        print(f"Warning: .env file not found at {env_path}. Environment variables may not be loaded.")
    
    # 하둡 저장 경로
    namenode_url = "http://namenode:9870"
    hdfs_path = f"/user/news_archive/json/"

    # DB 커넥션
    conn = psycopg2.connect(
        host='postgres', port=5432, dbname='news',
        user=os.getenv("DB_USERNAME"),
        password=os.getenv("DB_PASSWORD")
    )
    conn.autocommit = True
    cursor = conn.cursor()

    # Kafka Consumer: processed_news
    consumer = KafkaConsumer(
        'processed_news',
        bootstrap_servers='kafka:9092',
        group_id='db_writer_group',
        auto_offset_reset='earliest',
        enable_auto_commit=True,
        value_deserializer=lambda m: json.loads(m.decode('utf-8')),
        consumer_timeout_ms=15000  # 15 seconds timeout
    )

    for message in consumer:
        try:
            value = message.value
            if value.get('status') == 'end':
                print("[Consumer 종료 메시지 수신] 모든 작업이 완료되었습니다.")
                break
            
            is_unique = insert_to_postgresql(value, cursor)
            if is_unique:
                insert_to_hadoop(value, hdfs_path, namenode_url)
        except KafkaTimeoutError:
            print("15초 동안 메시지가 없어서 Consumer 종료")
            break
        except Exception as e:
            print("처리 중 예외 발생:", e)


    # DB 커넥션 종료
    cursor.close()
    conn.close()

    # Kafka Consumer 종료
    consumer.close()
    print("[Kafka Consumer 종료]")