import { defineStore } from 'pinia'
import axios from 'axios'

export const useUserStore = defineStore('user', {
  state: () => ({
    accessToken: null,
    refreshToken: null,
    email: null,
    username: null
  }),
  actions: {
    async login(email, password) {
      try {
        const response = await axios.post('/api/token/', {
          username: email,
          password: password
        }, {
          headers: {
            'Content-Type': 'application/json'
          }
        })
        this.accessToken = response.data.access
        this.refreshToken = response.data.refresh
        this.email = email

        localStorage.setItem('access', response.data.access)
        localStorage.setItem('refresh', response.data.refresh)
        localStorage.setItem('email', email)

        axios.defaults.headers.common["Authorization"] = `Bearer ${this.accessToken}`

        try {
          const userInfo = await axios.get('/api/user/')
          this.username = userInfo.data.username
        } catch (err) {
          console.warn("유저 정보 가져오기 실패:", err)
          this.username = null
        }
    
      } catch (error) {
        console.error("로그인 실패:", error)
        throw new Error("이메일 또는 비밀번호가 올바르지 않습니다.")
      }
    },
    logout() {
      this.accessToken = null
      this.refreshToken = null
      this.email = null
      delete axios.defaults.headers.common["Authorization"]

      localStorage.removeItem('access')
      localStorage.removeItem('refresh')
      localStorage.removeItem('email')
    },
    restore() {
      const access = localStorage.getItem('access')
      const refresh = localStorage.getItem('refresh')
      const email = localStorage.getItem('email')

      if (access && refresh && email) {
        this.accessToken = access
        this.refreshToken = refresh
        this.email = email
        axios.defaults.headers.common['Authorization'] = `Bearer ${access}`
      }
    }
  },
})
