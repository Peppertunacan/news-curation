<script setup>
import StateButton from "@/common/StateButton.vue";
import { useDate } from "@/composables/useDate";
import { computed } from "vue";

const props = defineProps({
  data: Object
});

const { formatDate } = useDate();
const date = computed(() => props.data ? formatDate(props.data.write_date) : "");
</script>

<template>
  <div v-if="props.data" class="card">
    <div class="card__header">
      <StateButton type="state" size="sm" disabled>
        {{ props.data.category }}
      </StateButton>
      <span class="card__header-item">{{ props.data.writer }}</span>
      <span class="card__header-item">· {{ date }}</span>
    </div>

    <RouterLink :to="{ name: 'newsDetail', params: { id: props.data.id } }" @click.stop>
      <h2 class="title">{{ props.data.title }}</h2>
    </RouterLink>

    <div class="tags">
      <div class="tags-left">
        <StateButton
          v-for="(tag, index) in props.data.keywords"
          :key="index"
          type="tag"
          size="sm"
        >
          #{{ tag }}
        </StateButton>
      </div>

      <div class="stats">
        <span>👁️ {{ props.data.view_count ?? 0 }}</span>
        <span>{{ props.data.user_liked ? '💗' : '🤍' }} {{ props.data.like_count ?? 0 }}</span>
      </div>
    </div>
  </div>
</template>

<style scoped lang="scss">
.card {
  background-color: white;
  width: 80%;
  padding: 20px;
  margin-bottom: 10px;
  cursor: pointer;

  &__header {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 0.9rem;
    color: #888;
    &-item {
      font-weight: normal;
    }
  }

  .title {
    margin: 12px 0;
    font-size: 22px;
    font-weight: bold;
    color: #1c1c1e;
  }

  .tags {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding-bottom: 20px;
    border-bottom: 1px solid #e7e6e6;
  }

  .tags-left {
    display: flex;
    gap: 8px;
    flex-wrap: wrap;
  }

  .stats {
    display: flex;
    gap: 10px;
    font-size: 0.9rem;
    color: var(--c-gray-500);
    align-items: center;
  }

  .like-button {
    background: none;
    border: none;
    font-size: 20px;
    cursor: pointer;
  }
}
</style>