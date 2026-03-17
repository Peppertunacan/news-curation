<script setup>
import { RouterLink, useRouter } from "vue-router";
import { computed, ref } from 'vue';
import { useUserStore } from '@/stores/user';
import axios from 'axios';
import debounce from "lodash.debounce";

const router = useRouter();
const userStore = useUserStore();

const isAuthenticated = computed(() => userStore.accessToken !== null);
const query = ref('');
const searchResults = ref([]);
const autoCompleteResults = ref([]);
const isAutocompleteVisible = ref(true);
const error = ref(null);

const refreshPage = (event) => {
  event.preventDefault();
  router.push("/").then(() => {
    window.location.reload();
  });
};

const logout = () => {
  userStore.logout();
  router.push('/login');
};

const goToQurating = () => {
  if (isAuthenticated.value) {
    router.push('/news/recommend');
  } else {
    alert('로그인이 필요한 서비스입니다.');
  }
};

const goToDashboard = () => {
  if (isAuthenticated.value) {
    router.push('/dashboard');
  } else {
    alert('로그인이 필요한 서비스입니다.');
  }
};

// 검색 함수
const searchArticles = async () => {
  if (query.value) {
    try {
      const response = await axios.get('http://localhost:8000/api/search/', {
        params: { query: query.value },
      });
      searchResults.value = response.data.data.articles;
      error.value = null;
      router.push({ path: "/search", query: { query: query.value } });

      // 검색 후 검색창 및 자동완성 초기화
      query.value = '';  // 검색어 초기화
      autoCompleteResults.value = [];  // 자동완성 초기화

      // search-results의 ul 태그 비우기
      const searchResultsContainer = document.querySelector('.search-results');
      const ulElement = searchResultsContainer ? searchResultsContainer.querySelector('ul') : null;
      if (ulElement) {
        ulElement.innerHTML = '';  // ul 태그 내용 비우기
      }

    } catch (err) {
      error.value = '검색 결과를 찾을 수 없습니다.';
      searchResults.value = [];
    }
  } else {
    searchResults.value = [];
    error.value = null;
  }
};

// 자동완성 함수
const fetchAutoComplete = debounce(async () => {
  if (query.value) {
    try {
      const response = await axios.get("http://localhost:8000/api/autocomplete/", {
        params: { query: query.value },
      });
      autoCompleteResults.value = response.data.data.articles;
    } catch (err) {
      console.error("자동완성 검색에서 오류 발생:", err);
      autoCompleteResults.value = [];
    }
  } else {
    autoCompleteResults.value = [];
  }
}, 500);

const handleInput = (event) => {
  query.value = event.target.value;
  fetchAutoComplete(); // 자동완성 요청
};

// 엔터 키를 눌렀을 때 페이지 이동
const onEnterPress = (event) => {
  if (event.key === 'Enter' && query.value) {
    searchArticles();
  }
};

// 버튼 클릭 시 페이지 이동
const onButtonClick = () => {
  searchArticles();
};

 // 자동완성 창 닫기
const goToDetail = (id) => {
  isAutocompleteVisible.value = false;
  query.value = '';
  
  router.push({ name: 'newsDetail', params: { id } });
};
</script>

<template>
  <div class="header__container">
    <header>
      <router-link to="/" @click="refreshPage">
        <span class="logo"> SSAFYNEWS </span>
      </router-link>

      <nav class="menus">
        <div class="search-container">
          <input 
            v-model="query"
            @input="handleInput($event)"
            @keydown.enter="onEnterPress"
            class="search-input" 
            type="text" 
            placeholder="검색어를 입력하세요"
          />
          <!-- 자동완성 결과 표시 -->
          <div v-if="autoCompleteResults.length" class="search-results">
            <ul v-if="autoCompleteResults.length">
              <li v-for="(article, index) in autoCompleteResults" :key="index" @click="goToDetail(article.id)">
                <span>{{ article.title }}</span>
              </li>
            </ul>
          </div>

          <div v-if="error" class="error-message">{{ error }}</div>
          <button @click="onButtonClick">&ensp;🔍</button> <!-- 검색 버튼 클릭 시 실행 -->
        </div>

        <a href="#" @click.prevent="goToQurating">나만의 뉴스 큐레이팅</a>
        <a href="#" @click.prevent="goToDashboard">대시보드</a>

        <div v-if="isAuthenticated">
          <span v-if="isAuthenticated & userStore.username" class="user-name">{{ userStore.username }} 님</span>
          <span v-else class="user-name">Annonymous 님</span>
          <button @click="logout">로그아웃</button>
        </div>
        <div class="auth-links" v-else>
          <router-link to="/login">로그인</router-link>
          <router-link to="/signup">회원가입</router-link>
        </div>
      </nav>
    </header>
  </div>
</template>

<style scoped lang="scss">
.header__container {
  background-color: white;
  border-bottom: 1px solid #d4d4d4;
  header {
    max-width: 1280px;
    margin: 0 auto;
    color: black;
    height: 80px;
    justify-content: space-between;
    align-items: center;
    display: flex;
    padding: 0 15px;
  }

  .logo {
    font-size: x-large;
    font-weight: 800;
  }

  .menus {
    display: flex;
    align-items: center;
    gap: 23px;
  }

  .auth-links {
    display: flex;
    gap: 20px;
    align-items: center;
  }

  a.router-link-active {
    font-weight: bold;
  }

  .user-name {
    margin-right: 20px;
  }

  /* 검색창 스타일 */
  .search-container {
    position: relative;
  }

  .search-input {
    padding: 8px;
    font-size: 14px;
    border: 1px solid #d4d4d4;
    border-radius: 4px;
    width: 200px;
  }

  .search-results {
    position: absolute;
    top: 30px;
    left: 0;
    background-color: white;
    border: 1px solid #d4d4d4;
    border-radius: 4px;
    width: 100%;
    max-height: 200px;
    overflow-y: auto;
    z-index: 10;
  }

  .search-results ul {
    list-style-type: none;
    padding: 0;
  }

  .search-results li {
    padding: 10px;
    cursor: pointer;
  }

  .search-results li:hover {
    background-color: #f0f0f0;
  }

  .error-message {
    color: red;
    font-size: 12px;
    margin-top: 10px;
  }
}
</style>
