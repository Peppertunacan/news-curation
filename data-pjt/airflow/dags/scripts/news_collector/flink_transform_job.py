import json
from pyflink.datastream import StreamExecutionEnvironment
from pyflink.common.serialization import SimpleStringSchema
from pyflink.common import WatermarkStrategy, RestartStrategies, Configuration
from pyflink.datastream.connectors.kafka import KafkaSource, KafkaSink, KafkaRecordSerializationSchema, KafkaOffsetsInitializer
from preprocess import (
    transform_extract_keywords,
    transform_to_embedding,
    transform_classify_category,
)
from pyflink.common.typeinfo import Types


# Flink 환경 설정
env = StreamExecutionEnvironment.get_execution_environment()
env.set_parallelism(2)
env.set_restart_strategy(RestartStrategies.no_restart())
env.add_python_file("file:///opt/news_collector/preprocess.py")  # preprocess.py 파일을 Flink 작업에 추가

config = Configuration()
config.set_string("execution.checkpointing.interval", "30s")
env.configure(config)

# Kafka Consumer 설정 (raw_news topic)
kafka_source = KafkaSource.builder() \
    .set_bootstrap_servers('kafka:9092') \
    .set_topics('raw_news') \
    .set_value_only_deserializer(SimpleStringSchema()) \
    .set_starting_offsets(KafkaOffsetsInitializer.earliest()) \
    .set_group_id('flink_transform_group') \
    .build()


# Kafka Producer 설정 (processed_news topic)
serializer = KafkaRecordSerializationSchema.builder() \
    .set_topic('processed_news') \
    .set_value_serialization_schema(SimpleStringSchema()) \
    .build()


kafka_sink = KafkaSink.builder() \
    .set_bootstrap_servers('kafka:9092') \
    .set_record_serializer(serializer) \
    .set_property("consumer.timeout.ms", "15000") \
    .build()

def enrich_json(x):
    try:
        data = json.loads(x)
        
        if data.get('status') == 'end':
            print("[enrich_json] 종료 메시지 수신:", data['message'])
            return json.dumps(data, ensure_ascii=False)
        
        content = data.get('content', '')
        
        data['keywords'] = transform_extract_keywords(content)
        data['embedding'] = transform_to_embedding(content)
        data['category'] = transform_classify_category(content)
        
        enriched = json.dumps(data, ensure_ascii=False)
        print("[enrich_json] 처리 성공:", data['title'])
        
        return enriched
    
    except Exception as e:
        print("[enrich_json] 처리 실패:", e)
        return json.dumps({
            "status": "error",
            "reason": str(e),
            "raw": x
        }, ensure_ascii=False)


# Watermark 설정 (예시: 5초)
watermark_strategy = WatermarkStrategy.for_monotonous_timestamps()

# Kafka로부터 데이터 수신
stream = env.from_source(kafka_source, watermark_strategy, source_name="RawNewsSource")

# JSON 파싱 및 전처리
processed_stream = stream.map(enrich_json, output_type=Types.STRING())

# Kafka 전송
processed_stream.sink_to(kafka_sink)

# 실행
env.execute("Flink Transform: raw_news → processed_news")