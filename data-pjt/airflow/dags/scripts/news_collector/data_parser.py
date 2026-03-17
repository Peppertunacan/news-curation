import os
import json
import psycopg2
import re
from datetime import datetime
from dotenv import load_dotenv
from preprocess import (
    transform_extract_keywords,
    transform_to_embedding,
    transform_classify_category,
)

# .env 로드
env_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '../.env'))
load_dotenv(dotenv_path=env_path)

# DB 커넥션
conn = psycopg2.connect(
    host=os.getenv("DB_HOST"),
    port=os.getenv("DB_PORT"),
    dbname=os.getenv("DB_NAME"),
    user=os.getenv("DB_USERNAME"),
    password=os.getenv("DB_PASSWORD")
)
conn.autocommit = True
cursor = conn.cursor()

FILE = "./additional_data/ssafy_dataset_news_2024_1st_half.csv"

with open(FILE, "r") as f:
    lines = list(map(lambda x: x.strip().split("|"), f.readlines()))

new_lines = []

for i in range(len(lines)):
    line = lines[i]
    if i == 0:
        header = line
        continue
    if line == ['']:
        continue
    if len(line) == 1:
        new_lines[-1].extend(line)
    else:
        new_lines.append(line)

key_change = {"title": "title", "link": "url", "reporter": "writer", "published": "write_date", "article": "content"}
parsed_article = []
for line in new_lines:
    parsed_dict = dict()
    check = True
    for i in range(len(header)):
        key = header[i]
        if key in ["company", "category", "category_str"]:
            continue
        key = key_change[key]
        if key == "content":
            value = " ".join(line[i:])
        else:
            try:
                value = line[i]
            except:
                check = False
                break
        if value == "":
            check = False
            break
        parsed_dict[key] = value
    if check:
        parsed_article.append(parsed_dict)

url_regex = r"^(https?://)"
counter = 0
for article in parsed_article:
    if counter == 50000:
        break
    if len(article["title"]) < 10:
        continue
    if "기자" not in article["writer"]:
        continue
    if len(article["content"]) < 200:
        continue
    if not re.match(url_regex, article["url"]):
        continue

    cursor.execute("SELECT 1 FROM news_article WHERE url = %s", (article['url'],))
    existing_article = cursor.fetchone()

    if existing_article is None:
        article["keywords"] = transform_extract_keywords(article["content"])
        article["category"] = transform_classify_category(article["content"])
        article["embedding"] = transform_to_embedding(article["content"])

        if not article["keywords"] or not article["category"] or not article["embedding"]:
            continue
        try:
            cursor.execute(
                """
                INSERT INTO news_article (
                    title, writer, write_date, category, content, url, keywords, embedding
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """, (
                    article["title"],
                    article["writer"],
                    datetime.strptime(article['write_date'], "%Y-%m-%d %H:%M:%S"),
                    article["category"],
                    article["content"],
                    article["url"],
                    json.dumps(article["keywords"], ensure_ascii=False),
                    article["embedding"]
                )
            )
        except Exception as e:
            print(f"Error inserting article {article['url']}: {e}")
    else:
        counter += 1
        continue

    counter += 1
    if counter % 5000 == 0:
        print(f"{counter}개 적재 완료")

cursor.close()
conn.close()