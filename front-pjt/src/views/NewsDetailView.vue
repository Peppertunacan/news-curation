<script setup>
import { ref, onMounted, watch } from "vue";
import { useRoute } from "vue-router";
import ContentBox from "@/common/ContentBox.vue";
import StateButton from "@/common/StateButton.vue";
import { useDate } from "@/composables/useDate";
import router from "@/router";
import LeftArrow from "@/components/icon/LeftArrow.svg";
import ArticlePreview from "@/components/ArticlePreview.vue";
import axios from "axios";
import Chatbot from "@/components/Chatbot.vue";

const news = ref();
const relatedNews = ref([]);
const liked = ref(false);
const likeCount = ref(0);
const isAnimating = ref(false);

const { formatDate } = useDate();
const route = useRoute();

const fetchNewsDetail = async (id) => {
  try {
    const res = await axios.get(`http://localhost:8000/news/${id}/`);
    news.value = res.data;
    liked.value = res.data.user_liked || false;
    likeCount.value = res.data.like_count || 0;

    const token = localStorage.getItem('access');
    if (token) {
      await axios.post('http://localhost:8000/api/articles/view/', {
        article_id: news.value.id
      }, {
        headers: {
          Authorization: `Bearer ${token}`
        }
      });
    }

    const relatedRes = await axios.get('http://localhost:8000/news/related_articles/', {
      params: {
        article_id: news.value.id
      }
    });
    relatedNews.value = relatedRes.data;

  } catch (err) {
    console.error("뉴스 상세 데이터를 불러오지 못했습니다.", err);
  }
};

const handleLikeClick = async () => {
  const token = localStorage.getItem('access');
  if (!token) {
    alert('로그인이 필요합니다.');
    return;
  }

  liked.value = !liked.value;
  likeCount.value += liked.value ? 1 : -1;
  isAnimating.value = true;

  try {
    await axios.post(`http://localhost:8000/api/articles/like/`, {
      article_id: news.value.id,
      liked: liked.value
    }, {
      headers: {
        Authorization: `Bearer ${token}`
      }
    });
  } catch (err) {
    console.error('좋아요 업데이트 실패', err);
    liked.value = !liked.value;
    likeCount.value += liked.value ? 1 : -1;
  } finally {
    setTimeout(() => {
      isAnimating.value = false;
    }, 600);
  }
};

// 챗봇 상태 관리
const showChatbot = ref(false);

const toggleChatbot = () => {
  showChatbot.value = !showChatbot.value;
};

onMounted(() => {
  fetchNewsDetail(route.params.id);
});

watch(() => route.params.id, (newId) => {
  fetchNewsDetail(newId);
});
</script>

<template>
  <div>
    <button @click="() => router.back()" class="back-btn">
      <LeftArrow />
    </button>
    <div v-if="news" class="news-detail">
      <div class="article__container">
        <ContentBox>
          <div class="article">
            <div class="article__header">
              <StateButton type="state" size="sm" isActive disabled>{{ news?.category }}</StateButton>
              <h2 class="article__header-title">{{ news?.title }}</h2>
              <div class="article__header-writer">
                <span>{{ news.writer }}</span>
                <span> 🕒 {{ formatDate(news.write_date) }}</span>
              </div>
            </div>

            <p class="article__content">{{ news?.content }}</p>

            <div class="article__tags">
              <StateButton v-for="(tag, index) in news.keywords" :key="index" type="tag" size="sm">
                {{ tag }}
              </StateButton>
            </div>

            <div class="article__content__footer">
              <div class="article__content__emoji">
                <span class="emoji-btn" @click="handleLikeClick">
                  <span v-if="liked">💗</span> <span v-else>🤍</span> &ensp; {{ likeCount }}
                </span>
                <div class="emoji-btn" v-if="news.article_interaction">
                  <span class="content__emoji-eye"> 👀 </span>
                  {{ news.article_interaction.read }}
                </div>

                <a :href="news.url">📄</a>
              </div>
              <transition name="heart-float">
                <span v-if="isAnimating" class="floating-heart">
                  {{ liked ? "💗" : "🤍" }}
                </span>
              </transition>
            </div>
          </div>
        </ContentBox>
      </div>

      <ContentBox class="sidebar" v-if="relatedNews.length > 0">
        <h1 class="sidebar__title">📰 관련 기사</h1>
        <div v-for="(item, index) in relatedNews" :key="index" class="related-news">
          <ArticlePreview :to="`/news/${item.id}`" :news="item" />
        </div>
      </ContentBox>
    </div>

    <!-- 챗봇 버튼 -->
    <div @click="toggleChatbot" class="chatbot-btn">
      <img src="@/assets/chatbot-icon.png" alt="Chatbot Icon">
    </div>

    <!-- Chatbot 컴포넌트 -->
    <Chatbot v-if="showChatbot" v-bind="news" />
  </div>
</template>

<style scoped lang="scss">
.back-btn {
  margin-bottom: 10px;
}

.news-detail {
  display: flex;
  gap: 20px;

  @media (max-width: 800px) {
    flex-direction: column;
  }

  .article__container {
    flex: 2;
    display: flex;
    flex-direction: column;
    gap: 50px;
  }

  .sidebar {
    flex: 1;

    &__title {
      font-weight: 700;
      font-size: 18px;
      margin-bottom: 20px;
    }
  }

  .article {
    font-size: 1rem;
    padding: 20px;

    &__header {
      color: #888;
      font-size: 0.9rem;
      margin-bottom: 10px;

      &-title {
        margin: 12px 0;
        font-size: 1.6rem;
        font-weight: bold;
        color: #1c1c1e;
      }

      &-writer {
        display: flex;
        gap: 10px;
      }
    }

    &__content {
      margin: 16px 0;
      line-height: 1.6;

      &__footer {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-top: 30px;
      }

      &__emoji {
        color: #888;
        font-size: 16px;
        display: flex;
        gap: 30px;
        align-items: center;

        &-eye {
          font-size: 17px;
        }
      }
    }

    &__tags {
      display: flex;
      gap: 8px;
      flex-wrap: wrap;
      margin-top: 15px;
    }
  }

  .emoji-btn {
    display: flex;
    align-items: center;
    font-size: 15px;
    color: #888;
    cursor: pointer;
  }

  .floating-heart {
    position: absolute;
    font-size: 24px;
    color: red;
    animation: heartFloat 0.6s ease-out forwards;
  }

  @keyframes heartFloat {
    0% {
      opacity: 1;
      transform: translateY(0) scale(1);
    }

    50% {
      opacity: 0.8;
      transform: translateY(-20px) scale(1.2);
    }

    100% {
      opacity: 0;
      transform: translateY(-40px) scale(0.8);
    }
  }
}

.article__content {
  white-space: pre-line;
}

.related-news {
  margin-bottom: 10px;
}

.chatbot-btn {
  position: fixed;
  bottom: 20px;
  right: 20px;
  background-color: transparent;
  border: none;
  cursor: pointer;
  border-radius: 50%;
  padding: 10px;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}

.chatbot-btn img {
  width: 50px;
  height: 50px;
  border-radius: 50%;
}

</style>