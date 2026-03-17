# 데이터 ETL 파트

## 개요
데이터 ETL(Extract, Transform, Load) 파트는 뉴스 기사 데이터를 수집하고, 실시간으로 처리하며, 적절한 형식으로 데이터베이스와 HDFS에 적재하는 역할을 합니다. 이 파트는 주로 Kafka, Flink, Spark, Elasticsearch 등의 기술을 사용하여 데이터를 처리하고 저장합니다.

## 사용 기술 스택

- **Kafka**: 실시간 데이터 스트리밍
- **Flink**: 실시간 데이터 처리
- **PostgreSQL**: 정형 데이터 저장
- **Elasticsearch**: 빠른 검색을 위한 데이터 인덱싱
- **HDFS**: 대용량 데이터 저장
- **Spark**: 데이터 배치 처리 및 리포트 생성

## 기능 및 흐름

<figure style="text-align: center">
  <img src="./images/Workflow.png" width="600px">
</figure>

1. **RSS 피드에서 뉴스 기사 데이터 수집**
   - **기술**: `BeautifulSoup`
   - **설명**: RSS 피드를 통해 뉴스 기사 데이터를 크롤링하여 수집합니다.
   
2. **Kafka Producer로 데이터 전송**
   - **기술**: `Kafka`, `JSON`
   - **설명**: 크롤링된 뉴스 기사는 Kafka Producer로 직렬화되어 전송됩니다.
   
3. **Flink로 데이터 전처리 및 분석**
   - **기술**: `Flink`
   - **설명**: Kafka에서 수신한 데이터를 Flink로 전처리하고, `gpt-4o-mini` 모델을 통해 기사 본문에서 카테고리 분류 및 키워드를 추출하며, `text-embedding-3-small` 모델로 벡터화를 진행합니다.
   
4. **데이터 저장**
   - **기술**: `PostgreSQL`, `Elasticsearch`, `HDFS`, `Spark`
   - **설명**: 전처리된 데이터는 DB와 HDFS에 적재되며, Elasticsearch 인덱스를 생성하여 데이터 검색을 최적화합니다. 또한, Spark를 사용해 데일리 리포트를 생성하고, 카테고리 통계와 키워드 워드클라우드를 생성합니다.

## 실행 방법

1. Docker 컨테이너를 띄워 환경을 구성합니다.
2. Airflow에 자동화된 ETL DAG를 실행합니다.