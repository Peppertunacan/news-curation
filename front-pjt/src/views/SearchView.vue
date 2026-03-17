<script setup>
import { ref, onMounted, watch } from "vue";
import { useRoute } from "vue-router";
import axios from "axios";
import NewsCard from "@/components/NewsCard.vue";
import PaginationButton from "@/common/PaginationButton.vue";

const searchQuery = ref(""); // 검색어 입력
const searchResults = ref([]); // 검색된 기사 목록
const currentPage = ref(1); // 현재 페이지
const totalPages = ref(1); // 전체 페이지 수
const error = ref(null); // 오류 메시지
const route = useRoute(); // 현재 라우트 정보

// searchQuery 파라미터가 변경되면 검색을 실행
const searchArticles = async (query) => {
  if (!query.trim()) {
    searchResults.value = [];
    return;
  }

  try {
    const response = await axios.get("http://localhost:8000/api/search/", {
      params: { query },
    });
    searchResults.value = response.data.data.articles;
    totalPages.value = Math.ceil(searchResults.value.length / 10); // 페이지 나누기
    error.value = null; // 오류 초기화
  } catch (err) {
    console.error("검색 오류가 발생했습니다.", err);
    error.value = "검색 결과를 찾을 수 없습니다.";
    searchResults.value = [];
  }
};

// 페이지 로드 시 검색을 실행 (URL 파라미터 사용)
onMounted(() => {
  searchQuery.value = route.query.query || ''; // URL 파라미터에서 검색어 가져오기
  searchArticles(searchQuery.value);
});

// URL이 변경되면 검색을 다시 실행
watch(() => route.query.query, (newQuery) => {
  searchQuery.value = newQuery;
  searchArticles(newQuery);
});
</script>

<template>
  <div class="search-view">
    <div class="search-view__header">
      <h1>검색 결과</h1>
      <p>다음은 검색어 "<strong>{{ searchQuery }}</strong>"에 대한 결과입니다.</p>
    </div>

    <div v-if="searchResults.length > 0" class="search-view__results">
      <NewsCard v-for="(news, index) in searchResults" :key="index" :data="news" />
    </div>

    <div v-if="searchResults.length === 0" class="search-view__no-results">
      <p>검색된 결과가 없습니다. 다른 검색어를 시도해 주세요.</p>
    </div>

    <div v-if="error" class="search-view__error">
      <p>{{ error }}</p>
    </div>

    <PaginationButton v-model="currentPage" :totalPages="totalPages" />
  </div>
</template>

<style scoped lang="scss">
.search-view {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 20px;
  padding: 20px;

  &__header {
    text-align: center;
    margin-bottom: 20px;

    h1 {
      font-size: 24px;
      font-weight: 700;
    }

    p {
      font-size: 16px;
      color: #575757;
    }
  }

  &__results {
    display: flex;
    flex-wrap: wrap;
    gap: 20px;
    justify-content: center;
    margin-top: 20px;
  }

  &__no-results {
    text-align: center;
    font-size: 18px;
    color: #ff0000;
  }

  &__error {
    text-align: center;
    font-size: 18px;
    color: #ff0000;
    font-weight: bold;
  }
}
</style>