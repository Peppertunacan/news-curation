<script setup>
import { ref } from "vue"
import { useRouter } from "vue-router"
import { useUserStore } from "@/stores/user"

const email = ref("")
const password = ref("")
const router = useRouter()
const userStore = useUserStore()

const handleLogin = async () => {
  try {
    await userStore.login(email.value, password.value)
    router.push("/news")
  } catch (error) {
    console.error("로그인 실패:", error)
    if (error.response) {
      console.error("상태 코드:", error.response.status)
      console.error("응답 데이터:", error.response.data)
    } else {
      console.error("에러 메시지:", error.message)
    }
    alert("이메일 또는 비밀번호가 올바르지 않습니다.")
  }
}

</script>

<template>
  <div class="login-container">
    <div class="login-card">
      <h1 class="logo">SSAFYNEWS</h1>
      <p class="subtitle">맞춤형 AI 뉴스 큐레이션</p>
      <h2 class="title">로그인</h2>
      <p class="welcome">SSAFY 뉴스 서비스에 오신 것을 환영합니다!</p>

      <form @submit.prevent="handleLogin">
        <input v-model="email" type="email" placeholder="이메일" class="input-box" required />
        <input v-model="password" type="password" placeholder="비밀번호" class="input-box" required />
        <button type="submit" class="login-button">로그인하기</button>
      </form>

      <p class="signup-link">
        아직 계정이 없으신가요?
        <RouterLink to="/signup"><strong>가입하기</strong></RouterLink>
      </p>
    </div>
  </div>
</template>

<style scoped>
.login-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 100vh;
  background-color: #f9fcff;
}
.login-card {
  background: white;
  padding: 40px 30px;
  border-radius: 12px;
  width: 360px;
  text-align: center;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.05);
}
.logo {
  font-size: 28px;
  font-weight: 700;
}
.subtitle {
  font-size: 14px;
  color: #999;
  margin-bottom: 20px;
}
.title {
  font-size: 20px;
  font-weight: 600;
  margin-bottom: 8px;
}
.welcome {
  font-size: 14px;
  color: #777;
  margin-bottom: 24px;
}
.input-box {
  width: 100%;
  padding: 12px 14px;
  margin-bottom: 14px;
  border: 1px solid #ccc;
  border-radius: 6px;
  font-size: 14px;
}
.login-button {
  width: 100%;
  padding: 12px;
  background-color: black;
  color: white;
  font-weight: 500;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  text-align: center;
}
.signup-link {
  margin-top: 16px;
  font-size: 14px;
}
</style>