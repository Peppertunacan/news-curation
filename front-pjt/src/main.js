import "@/assets/scss/main.scss";
import { createApp } from "vue";
import piniaPluginPersistedstate from "pinia-plugin-persistedstate";
import App from "@/App.vue";
import router from "@/router";
import { createPinia } from "pinia";
import axios from 'axios'
import { useUserStore } from "./stores/user";

axios.defaults.baseURL = 'http://localhost:8000'

const app = createApp(App);
const pinia = createPinia();
pinia.use(piniaPluginPersistedstate);

app.use(pinia);
app.use(router);

app.mount("#app");

const userStore = useUserStore()
userStore.restore()