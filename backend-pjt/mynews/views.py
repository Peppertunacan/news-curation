import os
import numpy as np
from dotenv import load_dotenv

from langchain.schema import SystemMessage, HumanMessage, AIMessage
from langchain_openai import ChatOpenAI
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from rest_framework.pagination import PageNumberPagination
from collections import Counter
from datetime import timedelta
from django.utils import timezone
from pgvector.django import CosineDistance
from elasticsearch import Elasticsearch

from .serializers import ArticleListSerializer, ArticleDetailSerializer, RelatedArticleSerializer, FavoriteArticleSerializer, DashboardSerializer
from .models import Article, UserArticleInteraction, NewsArticleDocument

env_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '../.env'))
load_dotenv(dotenv_path=env_path)

es = Elasticsearch(f"http://{os.getenv('DB_HOST')}:9200", verify_certs=False)

class ArticlePagination(PageNumberPagination):
    page_size = 20

    def get_paginated_response(self, data):
        return Response({
            "message": "호출 성공, 로그인 상태",
            "data": {
                "articles": data,
                "pagination": {
                    "total_count": self.page.paginator.count,
                    "total_pages": self.page.paginator.num_pages,
                    "current_page": self.page.number,
                    "limit": self.page_size,
                }
            }
        })

@api_view(['GET'])
def article_list(request):
    articles = Article.objects.all().order_by('-write_date')
    paginator = ArticlePagination()
    result_page = paginator.paginate_queryset(articles, request)
    serializer = ArticleListSerializer(result_page, many=True, context={'request': request})
    return paginator.get_paginated_response(serializer.data)


@api_view(['GET'])
def article_detail(request, article_pk):
    try:
        article = Article.objects.get(pk=article_pk)
        serializer = ArticleDetailSerializer(article, context={'request': request})
        return Response(serializer.data, status=status.HTTP_200_OK)
    except Article.DoesNotExist:
        return Response({'message': '존재하지 않는 기사입니다.'}, status=404)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def record_view(request):
    article_id = request.data.get('article_id')
    article = Article.objects.get(id=article_id)

    interaction, _ = UserArticleInteraction.objects.get_or_create(
        user=request.user,
        article=article
    )
    interaction.viewed = True
    interaction.viewed_at = timezone.now()
    interaction.save()

    return Response({'status': 'view recorded'})

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def toggle_like(request):
    article_id = request.data.get('article_id')
    article = Article.objects.get(id=article_id)

    interaction, _ = UserArticleInteraction.objects.get_or_create(
        user=request.user,
        article=article,
    )
    interaction.liked = not interaction.liked
    interaction.save()

    return Response({'liked': interaction.liked})

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_info(request):
    user = request.user
    return Response({
        "id": user.id,
        "email": user.email,
        "username": user.username
    })

@api_view(['GET'])
def related_articles(request):
    article_id = request.query_params.get('article_id')
    if not article_id:
        return Response({'error': 'article_id is required'}, status=400)
    try:
        target_article = Article.objects.get(id=article_id)
    except Article.DoesNotExist:
        return Response({'error': 'Article not found'}, status=404)
    
    target_vec = np.array(target_article.embedding)
    all_articles = Article.objects.exclude(id=article_id)
    related_articles = []

    for article in all_articles:
        vec = np.array(article.embedding)
        cosine_similarity = np.dot(target_vec, vec) / (np.linalg.norm(target_vec) * np.linalg.norm(vec))
        related_articles.append((cosine_similarity, article))

    related_articles.sort(key=lambda x: x[0], reverse=True)

    top_articles = [article for _, article in related_articles[:5]]

    serializer = RelatedArticleSerializer(top_articles, many=True, context={'request': request})
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def dashboard_view(request):
    user = request.user

    interactions = UserArticleInteraction.objects.filter(user=user)

    read_articles = interactions.filter(viewed=True).select_related('article')
    category_counter = Counter(article.article.category for article in read_articles)

    keyword_counter = Counter()
    for interaction in read_articles:
        keywords = interaction.article.keywords
        keyword_counter.update(keywords)

    today = timezone.now().date()
    read_per_day_counter = {day: 0 for day in ["월", "화", "수", "목", "금", "토", "일"]}
    for interaction in read_articles:
        viewed_date = interaction.viewed_at.date()
        if today - timedelta(days=7) <= viewed_date <= today:
            weekday = ["월", "화", "수", "목", "금", "토", "일"][viewed_date.weekday()]
            read_per_day_counter[weekday] += 1
    
    liked_interactions = UserArticleInteraction.objects.filter(
        user=user,
        liked=True
    ).select_related('article')
    liked_articles = [interaction.article for interaction in liked_interactions]
    favorite_articles = FavoriteArticleSerializer(liked_articles, many=True).data

    return Response({
        'category_count': dict(category_counter),
        'keyword_count': dict(keyword_counter),
        'read_per_day': read_per_day_counter,
        'favorite_articles': favorite_articles
    })

@api_view(['GET'])
@permission_classes([IsAuthenticated])  
def recommend(request):
    user = request.user

    # 유저의 상호작용 데이터를 가져옵니다.
    interactions = UserArticleInteraction.objects.filter(user=user)
    
    # 유저가 상호작용한 기사가 없으면, 0 벡터를 반환합니다.
    if not interactions.exists():
        return Response({'user_embedding': np.zeros(128).tolist()})
    
    # 각 기사에 대한 임베딩과 가중치 계산
    article_embeddings = []
    weights = []
    
    for interaction in interactions:
        article_embeddings.append(interaction.article.embedding)
        weight = 2 if interaction.liked else 1  # 좋아요를 누른 기사는 가중치 2, 그 외는 1
        weights.append(weight)
    
    # 상호작용한 기사에 임베딩이 없으면, 메시지 반환
    if not article_embeddings:
        return Response({'message': 'No embeddings found for the articles interacted with.'}, status=404)

    # NumPy 배열로 변환
    article_embeddings = np.array(article_embeddings)
    weights = np.array(weights)
    
    # 가중치를 임베딩에 곱하여 weighted_embeddings 계산
    weighted_embeddings = article_embeddings * weights[:, np.newaxis]
    
    # 모든 임베딩의 합을 구하여 최종 임베딩을 계산
    user_embedding = np.sum(weighted_embeddings, axis=0)
    
    # 임베딩의 크기를 정규화 (0으로 나누는 오류 방지)
    norm = np.linalg.norm(user_embedding)
    if norm == 0:
        user_embedding = np.zeros_like(user_embedding)  # 크기가 0일 경우 0 벡터로 반환
    
    else:
        user_embedding /= norm  # 정규화

    
    # 읽기만 한 기사 중 가장 유사한 기사 5개를 찾기
    # CosineDistance를 사용하여 유사도 계산
    similar_articles_from_read = Article.objects.annotate(
        similarity=CosineDistance('embedding', user_embedding)
    ).filter(
        userarticleinteraction__user=user,
        userarticleinteraction__viewed=True,
        userarticleinteraction__liked=False
    ).order_by('similarity')[:5]
    
    # 좋아요를 누른 기사 중 가장 유사한 기사 5개를 찾기
    similar_articles_from_liked = Article.objects.annotate(
        similarity=CosineDistance('embedding', user_embedding)
    ).filter(
        userarticleinteraction__user=user,
        userarticleinteraction__liked=True
    ).order_by('similarity')[:5]
    
    
    # 읽지 않은 기사 중 가장 유사한 기사 5개를 찾기
    from django.db.models import OuterRef, Exists

    # Subquery to find articles with interactions for the user
    interaction_exists = UserArticleInteraction.objects.filter(
        user=user,
        article=OuterRef('pk')
    )

    similar_articles_from_unread = Article.objects.annotate(
        similarity=CosineDistance('embedding', user_embedding)
    ).filter(
        ~Exists(interaction_exists)  # Exclude articles with interactions for the user
    ).order_by('similarity')[:5]
    

    return Response({
        'read_articles': ArticleListSerializer(similar_articles_from_read, many=True, context={'request': request}).data,
        'unread_articles': ArticleListSerializer(similar_articles_from_unread, many=True, context={'request': request}).data,
        'liked_articles': ArticleListSerializer(similar_articles_from_liked, many=True, context={'request': request}).data,
    })

# 검색 쿼리 및 자동완성 처리 함수
@api_view(['GET'])
def search_articles(request):
    query = request.query_params.get('query', None)
    if not query:
        return Response({'error': 'Query parameter is required.'}, status=400)

    # Elasticsearch에서 검색 실행
    body = {
        "query": {
            "bool": {
                "should": [
                    {  # title 필드에서 edge_ngram을 사용하고 boost 설정
                        "match": {
                            "title.edge_ngram": {
                                "query": query,
                                "boost": 2.0  # boost 값 조정
                            }
                        }
                    },
                    {  # content 필드에서 edge_ngram을 사용하고 boost 없이 검색
                        "match": {
                            "content.edge_ngram": query
                        }
                    },
                    {  # title 필드에서 기본 토크나이저를 사용하여 검색
                        "match": {
                            "title": {
                                "query": query,
                                "boost": 1.0  # 기본 검색
                            }
                        }
                    }
                ],
                "minimum_should_match": 1  # 하나라도 매칭되면 결과 반환
            }
        },
        "highlight": {
            "fields": {
                "title": {},
                "content": {},
                "category": {},
                "keywords": {}
            }
        }
    }




    response = es.search(index="news_articles", body=body)

    # 검색된 결과 반환
    articles = response['hits']['hits']
    if not articles:
        return Response({'message': 'No articles found matching the query.'}, status=404)

    # 검색 결과 매핑 및 반환 (id 추가)
    articles_data = []
    for article in articles:
        source = article['_source']
        source['id'] = article['_id']  # article의 _id를 id로 추가
        source['highlight'] = article.get('highlight', {})
        articles_data.append(source)

    return Response({
        'message': '검색 성공',
        'data': {
            'articles': articles_data
        }
    })

# 자동완성 기능 추가
@api_view(['GET'])
def autocomplete_articles(request):
    query = request.query_params.get('query', None)
    if not query:
        return Response({'error': 'Query parameter is required.'}, status=400)

    # 검색어 길이에 따라 다른 fuzziness 값 적용
    fuzziness_value = 1
    if len(query) == 2:  # 2글자 단어에 대해 특별히 설정
        fuzziness_value = 1
    elif len(query) <= 1:  # 1글자 단어는 정확히 매칭
        fuzziness_value = 0
    else:  # 3글자 이상은 길이에 따라 1~2 사이 설정
        fuzziness_value = min(2, len(query) // 3)
    
    # 자동완성 쿼리 구성
    body = {
        "query": {
            "bool": {
                "should": [
                    {
                        "match_phrase_prefix": {
                            "title.nori": {
                                "query": query,
                                "boost": 4.0  # 정확한 구문 매칭에 높은 가중치
                            }
                        }
                    },
                    {
                        "match": {
                            "title.nori": {
                                "query": query,
                                "boost": 3.0
                            }
                        }
                    },
                    {
                        "match": {
                            "title.edge_ngram": {
                                "query": query,
                                "boost": 2.5
                            }
                        }
                    },
                    {
                        "fuzzy": {
                            "title.nori": {
                                "value": query,
                                "fuzziness": fuzziness_value,
                                "boost": 2.0,
                                "prefix_length": 0,
                                "max_expansions": 50
                            }
                        }
                    },
                ],
                "minimum_should_match": 1  # 최소 하나의 조건은 일치해야 함
            }
        },
        "size": 10  # 결과 개수 제한
    }


    response = es.search(index="news_articles", body=body)

    # 검색된 결과 반환
    articles = response['hits']['hits']
    if not articles:
        return Response({'message': 'No articles found for autocomplete.'}, status=404)

    # 자동완성 결과 매핑 및 반환 (id 추가)
    articles_data = []
    for article in articles:
        source = article['_source']
        source['id'] = article['_id']  # article의 _id를 id로 추가
        articles_data.append(source)

    return Response({
        'message': '자동완성 검색 성공',
        'data': {
            'articles': articles_data
        }
    })

### 챗봇 ###

# 메시지 형태 변환 (LangChain -> Dictionary)
def message_to_dict(msg):
    if isinstance(msg, SystemMessage):
        return {"type": "system", "content": msg.content}
    elif isinstance(msg, HumanMessage):
        return {"type": "human", "content": msg.content}
    elif isinstance(msg, AIMessage):
        return {"type": "ai", "content": msg.content}

# 메시지 형태 변환 (Dictionary -> LangChain)
def dict_to_message(d):
    if d["type"] == "system":
        return SystemMessage(content=d["content"])
    elif d["type"] == "human":
        return HumanMessage(content=d["content"])
    elif d["type"] == "ai":
        return AIMessage(content=d["content"])
    else:
        raise ValueError("Unknown message type")

# 챗봇 구성
@api_view(["POST"])
def chatbot(request):
    article_id = request.data.get("article_id")
    title = request.data.get("title")
    writer = request.data.get("writer")
    write_date = request.data.get("write_date")
    content = request.data.get("content")
    category = request.data.get("category")
    keywords = request.data.get("keywords")
    question = request.data.get("question")

    if not all([title, write_date, content, question]):
        return Response({"message": "입력값이 부족합니다."}, status=status.HTTP_400_BAD_REQUEST)
    
    session_key = f"chat_history_{request.user.id}_{article_id}"
    if session_key not in request.session:
        prompt = f"""
            - 당신은 사용자가 보고 있는 뉴스 기사에 대해 설명해주는 AI 에이전트 <뉴비>입니다.
            - 뉴스 기사의 내용을 바탕으로 사용자의 질문에 쉽고 친절하게 대답해주세요.
            - 현재 뉴스 기사의 내용으로는 사용자의 질문에 답변할 수 없는 경우 절대로 새로운 내용을 생성하지 말고, "죄송해요, 현재 기사에서 정보를 찾을 수 없어요."라고 대답하세요.
            - 답변은 반드시 존댓말로 하세요.

            ### 제목: {title}
            ### 작성자: {writer}
            ### 작성일: {write_date}
            ### 내용: {content}
            ### 카테고리: {category}
            ### 키워드: {", ".join(keywords)}
        """
        request.session[session_key] = [message_to_dict(SystemMessage(content=prompt))]
    
    messages = [dict_to_message(m) for m in request.session[session_key]]
    messages.append(HumanMessage(content=question))

    llm = ChatOpenAI(model="gpt-4o-mini")
    messages = messages[-20:]
    answer = llm.invoke(messages)
    messages.append(AIMessage(content=answer.content))
    request.session[session_key] = [message_to_dict(m) for m in messages]

    return Response({"response": answer.content})

# 대화 초기화
@api_view(["POST"])
def chatbot_reset(request, article_id):
    session_key = f"chat_history_{request.user.id}_{article_id}"
    if session_key in request.session:
        del request.session[session_key]
    return Response({"message": "대화가 초기화되었습니다."})