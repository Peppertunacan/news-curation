<script setup>
import { Bar, Doughnut } from 'vue-chartjs'
import {
  Chart as ChartJS,
  ArcElement,
  BarElement,
  CategoryScale,
  LinearScale,
  Tooltip,
  Legend,
} from 'chart.js'

import ContentBox from '@/common/ContentBox.vue'
import ArticlePreview from '@/components/ArticlePreview.vue'
import { onMounted, ref } from 'vue'
import axios from 'axios'

ChartJS.register(ArcElement, BarElement, CategoryScale, LinearScale, Tooltip, Legend)

const categoryData = ref(null)
const keywordData = ref(null)
const readData = ref(null)
const categories = ref([])
const favoriteArticles = ref([])

const loadDashboardData = async () => {
  try {
    const token = localStorage.getItem("access")
    const res = await axios.get("http://localhost:8000/api/dashboard/", {
      headers: { Authorization: `Bearer ${token}` }
    })
    const data = res.data

    // 카테고리 데이터
    const catEntries = Object.entries(data.category_count || {}).sort((a, b) => b[1] - a[1]).slice(0, 10);
    categories.value = catEntries
    const categoryColors = [
      "#FFCD02", "#FF4C4C", "#40C5FF", "#A1B1FC", "#2E7D32", "#EC407A", "#9C27B0",
      "#8BC34A", "#FF9800", "#D32F2F", "#2196F3", "#4CAF50", "#F44336", "#FF5722",
      "#607D8B", "#9E9E9E", "#795548"
    ]
    categoryData.value = {
      labels: catEntries.map(([label]) => label),
      datasets: [{
        data: catEntries.map(([_, count]) => count),
        backgroundColor: [
          ...categoryColors.slice(0, catEntries.length),
          "#9E9E9E"  // 회색 (미분류)
        ]
      }]
    }

    // 키워드 데이터
    const keywordEntries = Object.entries(data.keyword_count || {}).sort((a, b) => b[1] - a[1]).slice(0, 10);
    keywordData.value = {
      labels: keywordEntries.map(([key]) => key),
      datasets: [{
        label: "키워드 빈도수",
        data: keywordEntries.map(([_, value]) => value),
        backgroundColor: "#C7E4B8"
      }]
    }

    // 주간 읽은 기사
    const readPerDay = data.read_per_day || {}
    readData.value = {
      labels: ["월", "화", "수", "목", "금", "토", "일"],
      datasets: [{
        label: "하루 기사 읽은 수",
        data: ["월", "화", "수", "목", "금", "토", "일"].map(day => readPerDay[day] || 0),
        backgroundColor: "#DBB8E4"
      }]
    }

    favoriteArticles.value = data.favorite_articles || []

  } catch (err) {
    console.error("대시보드 데이터 로딩 실패", err)
  }
}

onMounted(loadDashboardData)

const doughnutOptions = {
  plugins: {
    legend: {
      display: true,
      position: "right",
      labels: {
        font: { size: 14 },
        boxWidth: 20,
        padding: 15,
      },
    },
    tooltip: {
      callbacks: {
        label: (context) => {
          const value = context.raw;
          return `${context.label}: ${value}개`;
        }
      }
    }
  },
}

const barOptions = {
  indexAxis: 'y',
  scales: {
    x: {
      beginAtZero: true,
      ticks: {
        stepSize: 1,
      }
    }
  },
  plugins: {
    legend: { display: false },
    tooltip: {
      callbacks: {
        label: (context) => {
          const value = context.parsed.x;
          return `${context.label}: ${value}개`;
        }
      }
    }
  }
}

const readBarOptions = {
  indexAxis: 'x',
  scales: {
    x: { beginAtZero: true },
    y: {
      beginAtZero: true,
      ticks: {
        stepSize: 1,
      }
    }
  },
  plugins: {
    legend: { display: false }
  }
}
</script>

<template>
  <div class="dashboard">
    <h1 class="title">DASHBOARD</h1>
    <p class="subtitle">
      방문 기록 및 좋아요 데이터를 기반으로 나의 관심 분야를 확인하고,<br />
      관심 분야에 맞는 기사를 추천 받아보세요.
    </p>

    <div class="layout">
      <ContentBox class="category">
        <h1>🐤 나의 관심 카테고리</h1>
        <p class="card_description">주로 읽은 뉴스 카테고리를 도넛 차트로 보여드립니다.</p>
        <div class="category__chart">
          <Doughnut v-if="categoryData" :data="categoryData" :options="doughnutOptions" />
        </div>
      </ContentBox>

      <ContentBox class="keyword">
        <h1>⭐️ 주요 키워드</h1>
        <p class="card_description">많이 본 기사에서 추출한 키워드 분석입니다.</p>
        <div class="keyword__chart">
          <Bar v-if="keywordData" :data="keywordData" :options="barOptions" />
        </div>
      </ContentBox>
    </div>

    <div class="layout">
      <ContentBox class="read">
        <h1>📰 주간 읽은 기사</h1>
        <p class="card_description">최근 일주일 간의 기사 소비 패턴을 보여줍니다.</p>
        <div class="read__chart">
          <Bar v-if="readData" :data="readData" :options="readBarOptions" />
        </div>
      </ContentBox>

      <ContentBox class="like-news">
        <h1>❤️ 좋아요 누른 기사</h1>
        <p class="card_description">좋아요 누른 기사 목록을 확인하세요.</p>
        <div v-for="(article, index) in favoriteArticles" :key="index" class="one-article">
          <ArticlePreview :to="`/news/${article.id}`" :news="article" />
        </div>
      </ContentBox>
    </div>
  </div>
</template>

<style scoped lang="scss">
.dashboard {
  margin-top: 30px;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.title {
  font-size: 25px;
  margin: 0;
}

.subtitle {
  font-weight: 500;
  margin-bottom: 40px;
}

.layout {
  display: flex;
  gap: 20px;
  > * {
    height: 450px;
  }
  @media (max-width: 768px) {
    flex-direction: column;
  }
}

.card_description {
  margin: 10px;
}

.category__labels {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 10px;
}

.category__label {
  border: 1px solid;
  padding: 3px 5px;
  border-radius: 10px;
  margin: 0 auto;
}
.category, .keyword, .read {
  position: relative;
}

.category__chart, .keyword__chart, .read__chart {
  position: absolute;
  top: 55%;
  left: 50%;
  transform: translate(-50%, -50%);
}

.category__chart canvas {
  width: 400px;
  height: auto;
}

.keyword__chart, .read__chart canvas {
  width: 550px;
  height: auto;
}

.like-news {
  overflow-y: auto;
}
.one-article {
  margin-bottom: 10px;
}
</style>
