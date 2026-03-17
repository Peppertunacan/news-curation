<script setup>
import { ref, onMounted } from "vue";
import ContentBox from "@/common/ContentBox.vue";
import NewsCard from "@/components/NewsCard.vue";
import PaginationButton from "@/common/PaginationButton.vue";
import axios from "axios";

const readArticles = ref([]); // 읽은 기사 목록
const unreadArticles = ref([]); // 읽지 않은 기사 목록
const likedArticles = ref([]); // 좋아요 누른 기사 목록
const currentPage = ref(1);
const totalPages = ref(1);

onMounted(async () => {
  try {
    const response = await axios.get("http://localhost:8000/news/recommend/");

    // 서버로부터 받은 각 카테고리의 기사 데이터
    readArticles.value = response.data.read_articles;
    unreadArticles.value = response.data.unread_articles;
    likedArticles.value = response.data.liked_articles;

    console.log("읽은 기사:", readArticles.value);
    console.log("읽지 않은 기사:", unreadArticles.value);
    console.log("좋아요 누른 기사:", likedArticles.value);
  } catch (err) {
    console.error("뉴스 데이터를 불러오지 못했습니다.", err);
  }
});
</script>

<template>
  <div class="news">
    <div>
      <h1 class="news__title">🤖 AI 맞춤 추천 뉴스</h1>
      <p class="news__description">
        당신이 원하는 뉴스, 이제 AI가 직접 추천해드립니다!<br />
        나만의 취향을 기반으로, 맞춤형 뉴스만 쏙쏙 골라주는<br />
        뉴스 큐레이팅 서비스 <strong>SSAFYNEWS</strong>에 빠져보세요.<br />
        AI 챗봇과 기사에 대해 대화하며 궁금한 점을 물어보고,<br />
        대시보드에서 나의 뉴스 소비 패턴도 확인할 수 있습니다.
      </p>
    </div>

    <ContentBox class="news__box">
      <div class="news__box__cards">
        <!-- 읽지 않은 기사 중 추천 -->
        <div class="news__card__section">
          <h2>읽지 않은 기사</h2>
          <NewsCard v-for="news in unreadArticles" :key="news.id" :data="news" />
        </div>

        <!-- 읽은 기사 중 추천 -->
        <div class="news__card__section">
          <h2>읽은 기사</h2>
          <NewsCard v-for="news in readArticles" :key="news.id" :data="news" />
        </div>

        <!-- 좋아요 누른 기사 중 추천 -->
        <div class="news__card__section">
          <h2>좋아요 누른 기사</h2>
          <NewsCard v-for="news in likedArticles" :key="news.id" :data="news" />
        </div>
      </div>

      <PaginationButton v-model="currentPage" :totalPages="totalPages" />
    </ContentBox>
  </div>
</template>

<style scoped lang="scss">
.news {
  display: flex;
  flex-direction: column;
  gap: 20px;
  margin-top: 30px;

  &__title {
    font-size: 20px;
    font-weight: 700;
    border-bottom: 1px solid #e2e2e2;
    padding-bottom: 10px;
  }

  &__description {
    font-size: 16px;
    font-weight: 400;
    color: #575757;
    line-height: normal;
    margin: 15px 0 25px;
  }

  &__box {
    padding: 30px !important;

    .news__box__title-container {
      margin-bottom: 20px;
    }

    .news__box__cards {
      display: flex;
      flex-direction: column;
      gap: 30px;
    }

    .news__card__section {
      display: flex;
      flex-direction: column;
      gap: 10px;
      align-items: center;
      padding-bottom: 20px;
      border-bottom: 2px solid #e2e2e2;
      box-sizing: border-box; /* 패딩과 테두리를 포함한 전체 크기 계산 */

      h2 {
        font-size: 20px;
        font-weight: 600;
        width: 100%;
        margin-bottom: 10px;
        text-align: center; /* 중앙 정렬 */
        color: #2d3a47; /* 제목 색상 변경 */
        padding: 15px;
        background-color: #f3f3f3; /* 배경색 추가 */
        border-radius: 5px; /* 둥근 모서리 */
        border: 1px solid #e2e2e2; /* 테두리 추가 */
      }
    }
  }
}

</style>
