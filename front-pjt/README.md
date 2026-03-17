# 백엔드 / 프론트엔드 파트

## 개요
백엔드와 프론트엔드 파트는 뉴스 기사 서비스의 주요 기능을 제공합니다. 회원 가입 및 로그인, 뉴스 기사 목록 조회, 기사 조회 및 좋아요 기능, 추천 기사와 대시보드 기능 등 다양한 기능을 제공합니다.

## 사용 기술 스택

- **Django**: 백엔드 프레임워크
- **Vue**: 프론트엔드 프레임워크
- **PostgreSQL**: 데이터베이스
- **Elasticsearch**: 검색 인덱스

## 기능 및 API

1. **회원가입**

  <figure style="text-align: center">
    <img src="./images/Signup.png" width="250px">
  </figure>

   - **API**: `POST /accounts/signup/`
   - **설명**: 사용자가 회원가입 시 이메일 형식의 사용자명과 비밀번호를 받아 DB에 저장합니다.
   
2. **로그인**

    <figure style="text-align: center">
      <img src="./images/Login.png" width="250px">
    </figure>

    <figure style="text-align: center">
      <img src="./images/Header_Change.png" width="600px">
    </figure>

   - **API**: `POST /api/token/`
   - **설명**: 등록된 사용자가 로그인 시 액세스 토큰을 발급하여 서비스 접근 권한을 부여합니다. 로그인 시 헤더 부분이 변경됩니다.

3. **뉴스 기사 목록 조회**

    <figure style="text-align: center">
      <img src="./images/Home.png" width="600px">
    </figure>

   - **API**: `GET /news/news_list/`
   - **설명**: 최신 뉴스 기사 목록을 조회해 표시합니다. 각 뉴스 기사 카드에는 제목, 키워드, 조회수, 좋아요 수 등이 표시됩니다.
   - **기능**: 최신 순 정렬, 추천 순 정렬 (좋아요 수 기준)

4. **개별 뉴스 기사 화면**

    <figure style="text-align: center">
      <img src="./images/Article_Detail.png" width="600px">
    </figure>

   - **API**: `GET /news/news_list/`, `GET /news/related_articles/`
   - **설명**: 각 뉴스 기사의 세부 정보와 관련 기사 목록을 표시합니다.

5. **조회 및 좋아요**

    <figure style="text-align: center">
      <img src="./images/Liked.png" width="600px">
    </figure>

   - **API**: `POST /api/articles/view/`, `POST /api/articles/like/`
   - **설명**: 로그인한 사용자가 뉴스 기사를 조회하면 조회수가 증가하며, 좋아요를 누르거나 취소할 수 있습니다.

6. **챗봇**

    <figure style="text-align: center">
      <img src="./images/Chatbot.png" width="300px">
    </figure>

   - **API**: `POST /api/chatbot/`, `POST /api/reset/{article_id}/`
   - **설명**: 개별 뉴스 기사 화면에서 챗봇을 통해 해당 기사에 대한 질의응답을 수행합니다.

7. **추천 기사**

    <figure style="text-align: center">
      <img src="./images/Recommendation.png" width="600px">
    </figure>

   - **API**: `GET /news/recommend/`
   - **설명**: 로그인한 사용자가 이전에 좋아요를 눌렀던 기사를 바탕으로 추천 기사 목록을 조회해 표시합니다. 로그인하지 않은 사용자는 서비스 접근이 차단됩니다.

8. **대시보드 화면**

    <figure style="text-align: center">
      <img src="./images/Dashboard.png" width="600px">
    </figure>

   - **API**: `GET /api/dashboard/`
   - **설명**: 로그인한 사용자가 이전에 조회한 기사를 바탕으로 카테고리, 키워드, 요일 별 조회수 집계 및 좋아요 누른 기사 목록을 조회합니다. 로그인하지 않은 사용자는 서비스 접근이 차단됩니다.

9. **검색 화면**
   - **API**: `GET /api/search/`, `GET /api/autocomplete/`
   - **설명**: 사용자의 입력에 따라 검색을 실행하여 조회된 기사 목록을 표시하며, 자동완성 기능도 제공합니다.


## 실행 방법

1. Django 서버를 실행하고, Vue 프로젝트를 실행합니다.