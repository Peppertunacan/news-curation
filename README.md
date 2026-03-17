# AI News Curation

AI 기반 뉴스 큐레이션 서비스 - 수집부터 추천까지 전체 파이프라인 구현

## 프로젝트 구조

```
news-curation/
├── backend-pjt/    # Django REST API (검색, 추천, 챗봇)
├── data-pjt/       # 데이터 파이프라인 (Airflow, Kafka, Flink, Spark)
└── front-pjt/      # Vue 3 SPA (Pinia, Chart.js)
```

## 기술 스택

| 분류 | 기술 |
|------|------|
| Backend | Django 5.1, DRF, PostgreSQL, pgvector, Elasticsearch 8.17 |
| Data Pipeline | Apache Airflow, Kafka, Flink (PyFlink), Spark 3.5, HDFS |
| Frontend | Vue 3, Pinia, Vite, Chart.js |
| AI | OpenAI API (GPT-4o-mini, text-embedding-3-small), LangChain |
| Infra | Docker, Docker Compose |

## 아키텍처

```
RSS 수집 → Kafka → Flink (실시간 분류/임베딩) → PostgreSQL + HDFS
                                                      ↓
Airflow (DAG 오케스트레이션)              Elasticsearch (검색 인덱스)
                                                      ↓
Spark (일일 배치 리포트)                 Django REST API → Vue 3 SPA
```

## 주요 기능

- **데이터 파이프라인**: Airflow DAG 기반 뉴스 자동 수집/분류/임베딩
- **실시간 + 배치 하이브리드**: Kafka → Flink 실시간 스트림 + Spark 일일 배치
- **한글 검색 최적화**: Nori 형태소 분석기 + Edge N-gram + 동적 Fuzziness
- **개인화 추천**: pgvector 코사인 유사도 + 좋아요 가중치 기반 사용자 벡터
- **RAG 챗봇**: LangChain + GPT-4o-mini 기반 기사 질의응답
- **대시보드**: 카테고리별 통계, 주간 독서 패턴, 키워드 트렌드

## 팀 구성

| 역할 | 담당 |
|------|------|
| Backend, Data Engineer | 양지웅 |
| Frontend, Data Engineer  | 팀원 |

## 기간

2025.04.11 ~ 2025.05.27 (2인)
