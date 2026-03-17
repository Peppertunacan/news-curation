<template>
  <div class="signup-container">
    <div class="signup-card">
      <h1 class="logo">SSAFYNEWS</h1>
      <p class="subtitle">맞춤형 AI 뉴스 큐레이션</p>
      <h2 class="title">회원가입</h2>
      <p class="welcome">환영합니다! 아래 정보를 입력해주세요</p>

      <form @submit.prevent="handleSignup">
        <input v-model="email" type="email" placeholder="이메일" class="input-box" required />
        <input v-model="password" type="password" placeholder="비밀번호 (8자 이상)" class="input-box" required />
        <input v-model="password2" type="password" placeholder="비밀번호 확인" class="input-box" required />
        <button type="submit" class="signup-button">가입하기</button>
      </form>

      <p class="login-link">
        이미 계정이 있으신가요?
        <RouterLink to="/login"><strong>로그인하기</strong></RouterLink>
      </p>
    </div>
  </div>
</template>

<script setup>
import { ref } from "vue"
import { useRouter } from "vue-router"
import axios from "axios"
import { useValidation } from "@/composables/useValidation"

const email = ref("")
const password = ref("")
const password2 = ref("")
const router = useRouter()
const signupUrl = "http://localhost:8000/accounts/signup/"
const { validatePwd } = useValidation()

const handleSignup = async () => {
  try {
    if (password.value !== password2.value) {
      alert("비밀번호가 일치하지 않습니다.")
      return
    }
    const validationResult = validatePwd(password.value);
    if (validationResult !== "") {
      alert(validationResult);  // 유효성 실패 메시지 출력
      return;
    }

    // 여기까지 통과하면 회원가입 요청
    const response = await axios.post(signupUrl, {
      username: email.value,
      email: email.value,
      password: password.value
    })

    console.log("회원가입 성공", response.data)
    alert("회원가입이 완료되었습니다. 로그인 해주세요!")

    router.push("/login")
  } catch (error) {
    if (error.response && error.response.data) {
      const errorData = error.response.data

      if (errorData.email) {
        alert(errorData.email[0])  // 이메일 관련 에러가 있으면 띄우기
      } else if (errorData.username) {
        alert(errorData.username[0])  // 혹시 username 에러도 따로 처리 가능
      } else {
        alert("회원가입에 실패했습니다. 다시 시도해주세요.")
      }
    } else {
      console.error(error)
      alert("서버와 통신 중 오류가 발생했습니다.")
    }
  }
}
</script>

<style scoped>
.signup-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 100vh;
  background-color: #f9fcff;
}

.signup-card {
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

.signup-button {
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

.login-link {
  margin-top: 16px;
  font-size: 14px;
}
</style>
