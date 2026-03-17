<script setup>
import axios from 'axios';
import { onUpdated, ref } from 'vue';

const props = defineProps({
  article_id: Number,
  title: String,
  writer: String,
  write_date: String,
  content: String,
  category: String,
  keywords: Array
});

const chatbox = ref(null);

const scrollToBottom = () => {
  if (chatbox.value) {
    chatbox.value.scrollTop = chatbox.value.scrollHeight;
  }
};

// 사용자 메시지와 AI의 응답을 저장할 배열
const messages = ref([
  { sender: 'ai', content: '안녕하세요! 기사에 대해 궁금한 점을 자유롭게 물어보세요!' },
]);

// 사용자 입력 메시지
const userMessage = ref('');

// 챗봇 표시 여부
const showChatbot = ref(true);

// 메시지 전송 함수
const sendMessage = async () => {
  if (userMessage.value.trim()) {
    // 사용자의 메시지를 추가
    const userQuestion = userMessage.value;
    userMessage.value = "";
    messages.value.push({ sender: 'user', content: userQuestion });

    try {
      const response = await axios.post("http://localhost:8000/api/chatbot/", {
        article_id: props.article_id,
        title: props.title,
        writer: props.writer,
        write_date: props.write_date,
        content: props.content,
        category: props.category,
        keywords: props.keywords,
        question: userQuestion,
      });

      messages.value.push({ sender: "ai", content: response.data.response });
    } catch (error) {
      console.error("챗봇 API 호출 실패", error);
      messages.value.push({sender: "ai", content: "오류가 발생했습니다. 다시 시도해주세요." });
    }
  }
};

// 챗봇 닫기 함수
const closeChatbot = () => {
  showChatbot.value = false; // 챗봇 UI를 숨김
};

onUpdated(() => {
  scrollToBottom();
})
</script>

<template>
  <div class="chatbot-container" v-if="showChatbot">
    <!-- 챗봇 헤더 -->
    <div class="chatbot-header">
      <span>AI 뉴스비서 뉴비</span>
      <button @click="closeChatbot" class="close-chatbot-btn">X</button>
    </div>

    <!-- 메시지 영역 -->
    <div class="chatbox" ref="chatbox">
      <div v-for="(message, index) in messages" :key="index" class="message" :class="message.sender">
        <div class="message-content">{{ message.content }}</div>
      </div>
    </div>

    <!-- 입력 영역 -->
    <div class="input-area">
      <input v-model="userMessage" @keyup.enter="sendMessage" placeholder="궁금한 점을 물어보세요..." />
      <button @click="sendMessage" class="send-btn">전송</button>
    </div>
  </div>
</template>

<style scoped lang="scss">
.chatbot-container {
  position: fixed;
  bottom: 80px;
  right: 20px;
  width: 560px;
  height: 600px;
  background-color: #ffffff;
  border-radius: 8px;
  box-shadow: 0 6px 12px rgba(0, 0, 0, 0.1);
  padding: 20px;
  display: flex;
  flex-direction: column;
  z-index: 1000;
  animation: slideUp 0.3s ease-in-out;
}

.chatbot-header {
  display: flex;
  justify-content: space-between;
  font-weight: bold;
  margin-bottom: 10px;
  font-size: 18px;
  color: #1c1c1e;
}

.chatbot-header span {
  font-size: 20px;
  font-weight: bold;
  color: #007bff;
  background-color: #cacaca;
  padding: 10px;
  border-radius: 5px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.close-chatbot-btn {
  background: none;
  border: none;
  color: #888;
  cursor: pointer;
}

.chatbox {
  flex: 1;
  overflow-y: auto;
  margin-bottom: 10px;
  padding-right: 10px;
  max-height: 80%;
  word-wrap: break-word;
  line-height: 1.6;
}

.message {
  margin: 10px 0;
  display: flex;
  flex-direction: column;
}

.message-content {
  padding: 8px 12px;
  border-radius: 15px;
  max-width: 80%;
  line-height: 1.6;
  font-size: 16px;
  word-wrap: break-word;
  word-break: keep-all;
  white-space: pre-wrap;
  overflow-wrap: break-word;
}

.user .message-content {
  background-color: #e0e0e0;
  align-self: flex-end;
}

.ai .message-content {
  background-color: #007bff;
  color: white;
  align-self: flex-start;
}

.input-area {
  display: flex;
  gap: 10px;
}

.input-area input {
  flex: 1;
  padding: 10px;
  border: 1px solid #ddd;
  border-radius: 20px;
  font-size: 14px;
}

.send-btn {
  padding: 10px 15px;
  background-color: #007bff;
  color: white;
  border: none;
  border-radius: 20px;
  cursor: pointer;
}

.send-btn:hover {
  background-color: #0056b3;
}

@keyframes slideUp {
  0% {
    transform: translateY(50px);
    opacity: 0;
  }
  100% {
    transform: translateY(0);
    opacity: 1;
  }
}
</style>