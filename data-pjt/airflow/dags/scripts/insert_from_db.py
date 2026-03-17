import os
from dotenv import load_dotenv
from elasticsearch import Elasticsearch
import psycopg2
import json
import ast

# 인덱스 생성 함수
def create_index(es, index_name="news_articles"):
    if not es.indices.exists(index=index_name):
        es.indices.create(
            index=index_name,
            body={
                "settings": {
                    "analysis": {
                        "tokenizer": {
                            "edge_ngram_tokenizer": {
                                "type": "edge_ngram",
                                "min_gram": 1,
                                "max_gram": 25,
                                "token_chars": ["letter", "digit"]
                            },
                            "nori_mixed": {
                                "type": "nori_tokenizer",
                                "decompound_mode": "mixed",
                            }
                        },
                        "analyzer": {
                            "korean": {
                                "type": "custom",
                                "tokenizer": "nori_mixed"
                            },
                            "edge_ngram_analyzer": {
                                "type": "custom",
                                "tokenizer": "edge_ngram_tokenizer",
                                "filter": ["lowercase"]
                            }
                        }
                    }
                },
                "mappings": {
                    "properties": {
                        "title": {
                            "type": "text",
                            "fields": {
                                "edge_ngram": {
                                    "type": "text",
                                    "analyzer": "edge_ngram_analyzer"
                                },
                                "nori": {
                                    "type": "text",
                                    "analyzer": "korean"
                                }
                            }
                        },
                        "writer": { 
                            "type": "text", 
                            "analyzer": "korean" 
                        },
                        "write_date": { 
                            "type": "date" 
                        },
                        "category": { 
                            "type": "text", 
                            "analyzer": "korean" 
                        },
                        "content": { 
                            "type": "text", 
                            "analyzer": "korean" ,
                            "fields": {
                                "edge_ngram": {
                                    "type": "text",
                                    "analyzer": "edge_ngram_analyzer"
                                },
                                "nori": {
                                    "type": "text",
                                    "analyzer": "korean"
                                }
                            }
                        },
                        "url": { 
                            "type": "keyword" 
                        },
                        "keywords": { 
                            "type": "text", 
                            "analyzer": "korean" 
                        },
                        "embedding": {
                            "type": "dense_vector",
                            "dims": 1536,
                            "index": False
                        },
                        "updated_at": { 
                            "type": "date" 
                        }
                    }
                }
            }
        )

# DB에서 데이터를 가져오고, Elasticsearch에 삽입하는 함수
def insert_data_to_elastic():
    # .env 로딩
    load_dotenv(dotenv_path="/app/.env")

    print(os.getenv("DB_HOST"))

    # PostgreSQL 연결
    pg_conn = psycopg2.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USERNAME"),
        password=os.getenv("DB_PASSWORD")
    )
    pg_cursor = pg_conn.cursor()

    # 데이터 추출
    pg_cursor.execute("SELECT id, title, writer, write_date, category, content, url, keywords, embedding, updated_at FROM news_article;")
    rows = pg_cursor.fetchall()

    # Elasticsearch 연결
    es = Elasticsearch("http://es01:9200", verify_certs=False)
    index_name = "news_articles"

    # 인덱스가 없으면 생성
    create_index(es, index_name)

    # 데이터 삽입
    for row in rows:
        doc = {
            "title": row[1],
            "writer": row[2],
            "write_date": row[3].isoformat(),
            "category": row[4],
            "content": row[5],
            "url": row[6],
            "keywords": json.loads(row[7]) if isinstance(row[7], str) else row[7],
            "embedding": ast.literal_eval(row[8]) if isinstance(row[8], str) else row[8],
            "updated_at": row[9].isoformat()
        }

        # Elasticsearch에서 해당 ID가 이미 존재하는지 확인
        if not es.exists(index=index_name, id=row[0]):
            es.index(index=index_name, id=row[0], document=doc)
        else:
            print(f"Document with ID {row[0]} already exists in Elasticsearch. Skipping.")

    # 리소스 정리
    pg_cursor.close()
    pg_conn.close()