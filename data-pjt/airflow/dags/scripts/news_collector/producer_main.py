from kafka import KafkaProducer
from kafka.admin import KafkaAdminClient, NewTopic
from kafka.errors import KafkaError
import json
from .rss.rss_khan import KhanRSSCollector
from .rss.rss_yna import YnaRSSCollector

# Kafka 브로커 주소
KAFKA_BROKER = "kafka:9092"

# Kafka 토픽 이름
TOPIC = ["raw_news", "processed_news"]

def create_topic():
    # Kafka AdminClient를 사용하여 토픽 생성
    admin_client = KafkaAdminClient(bootstrap_servers=KAFKA_BROKER)

    existing_topics = admin_client.list_topics()

    for topic_name in TOPIC:
        if topic_name in existing_topics:
            print(f"[Kafka] 이미 존재하는 토픽: {topic_name}")
            continue

        try:
            topic = NewTopic(name=topic_name, num_partitions=3, replication_factor=1)
            admin_client.create_topics(new_topics=[topic], validate_only=False)
            print(f"[Kafka] 토픽 생성 완료: {topic_name}")
        except KafkaError as e:
            print(f"[Kafka] 토픽 생성 중 오류: {topic_name} → {e}")


def produce_messages():
    # RSS 피드를 수집하여 Kafka에 전송
    sources = [
        ("경향신문", KhanRSSCollector("https://www.khan.co.kr/rss/rssdata/total_news.xml")),
        ("연합뉴스", YnaRSSCollector("https://www.yna.co.kr/rss/news.xml"))
    ]

    # Kafka Producer 생성 (value는 JSON 직렬화)
    try:
        producer = KafkaProducer(
            bootstrap_servers=KAFKA_BROKER,
            value_serializer=lambda v: json.dumps(v).encode('utf-8')
        )
        print("[Kafka] Producer 생성 완료")
    except KafkaError as e:
        print(f"[Kafka] Producer 생성 실패: {e}")
        raise


    for board, source in sources:
        print(f"[수집 시작] {board} RSS 피드 수집 시작")
        try:
            feed = source.fetch_feed()
            if not feed:
                print(f"[경고] {board} RSS 피드 없음 또는 수집 실패")
                continue
        except Exception as e:
            print(f"[오류] {board} 피드 수집 실패: {e}")
            continue
        
        for entry in feed:
            try:
                producer.send(TOPIC[0], value=entry)
                print(f"[메시지 전송] {board}: {entry['title']}")
            except Exception as e:
                print(f"[오류] 메시지 전송 실패: {e}")    
        
        print(f"[수집 완료] {board} RSS 피드 수집 완료")

    # end flag 설정
    end_flag = {"status": "end", "message": "All feeds collected"}
    try:
        producer.send(TOPIC[0], value=end_flag)
        print("[메시지 전송] 종료 플래그 전송")
    except Exception as e:
        print(f"[오류] 종료 플래그 전송 실패: {e}")
        
    producer.flush(timeout=30)  # 30초 내 전송 완료 강제화
    producer.close(timeout=10)  # 종료 절차 최대 10초 대기
    print("[알림] 모든 피드 수집 완료")