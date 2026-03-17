<script setup>
import { ref, computed, onMounted } from "vue";
import ContentBox from "@/common/ContentBox.vue";
import NewsCard from "@/components/NewsCard.vue";
import { tabs } from "@/assets/data/tabs";
import PaginationButton from "@/common/PaginationButton.vue";
import StateButton from "@/common/StateButton.vue";
import axios from "axios";

const newsList = ref([]); // 전체 기사 목록
const sortBy = ref("latest");
const activeTab = ref(tabs[0]);

const currentPage = ref(1);
const totalPages = ref(1);

const filteredNewsList = computed(() => {
  const rawValue = activeTab.value?.value;
  const selectedCategory = rawValue.label;

  let filtered = [];

  if (!selectedCategory || selectedCategory === "전체") {
    filtered = [...newsList.value];
  } else {
    filtered = newsList.value.filter((article) => {
      const category = typeof article.category === "string" ? article.category.trim() : "";
      return category === selectedCategory;
    });
  }

  if (sortBy.value === "latest") {
    filtered.sort((a, b) => new Date(b.write_date) - new Date(a.write_date));
  } else if (sortBy.value === "recommend") {
    filtered.sort((a, b) => (b.like_count ?? 0) - (a.like_count ?? 0));
  }

  return filtered;
});

onMounted(async () => {
  try {
    const response = await axios.get("http://localhost:8000/news/news_list/");
    const articles = response.data.data.articles;

    newsList.value = articles;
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

      <ContentBox class="news__tabs">
        <StateButton v-for="tab in tabs" :key="tab.id" type="state" :is-active="activeTab.value.id === tab.id"
          @click="activeTab.value = tab">
          {{ tab.label }}
        </StateButton>


      </ContentBox>
    </div>

    <ContentBox class="news__box">
      <div class="news__box__title-container">
        <div class="filters__container">
          <select class="filters" v-model="sortBy">
            <option value="latest">최신순</option>
            <option value="recommend">추천순</option>
          </select>
        </div>
      </div>

      <div class="news__box__cards">
        <NewsCard v-for="news in filteredNewsList" :key="news.id" :data="news" />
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

    &--job {
      color: red;
      margin-bottom: 20px;
    }
  }

  &__tabs {
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
    padding: 12px 30px !important;
  }

  &__box {
    padding: 30px !important;

    &__noti {
      color: #666666;
      font-size: 12px;
      padding: 5px 10px;
    }

    &__title-container {
      position: relative;
      display: flex;
      align-items: center;
    }

    &__title {
      font-weight: 700;
      font-size: 21px;
      cursor: pointer;

      &-username {
        font-weight: 400;
        padding: 3px;
        border-bottom: 2px solid #272c97;
      }

      &-icon {
        font-size: 15px;
      }
    }

    &__subtitle-loggedin {
      font-weight: 400;
      padding: 10px 0 0 10px;
      color: #575757;
      opacity: 0;
      transition: opacity 0.3s ease;
      pointer-events: none;
      text-decoration: underline;
    }

    &__title-container:hover .news__box__subtitle-loggedin {
      opacity: 1;
    }

    .filters__container {
      position: absolute;
      right: 0;
    }

    &__cards {
      margin-top: 30px;
      margin-left: 30px;
    }
  }
}
</style>
