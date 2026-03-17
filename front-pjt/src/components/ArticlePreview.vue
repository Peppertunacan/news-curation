<script setup>
  import { defineProps, computed } from 'vue';
  import { RouterLink } from 'vue-router';
  import ContentBox from "@/common/ContentBox.vue";
  import StateButton from "@/common/StateButton.vue";
  import { useDate } from "@/composables/useDate";
  
  const { formatDate } = useDate();
  const props = defineProps({
    to: {
      type: String,
      required: false,
      default: '',
    },
    news: {
      type: Object,
      required: true,
    },
  });
  const linkComponent = computed(() => (props.to ? RouterLink : "div"));
  const appendReporterSuffix = (writer) => {
    if (writer) {
      const cleanWriter = writer.split(' ')[0] + ' 기자';
      return cleanWriter;
    }
    return '';
  };
</script>

<template>
  <component v-if="props.news" :is="linkComponent" :to="`/news/${props.news.id}`">
    <ContentBox>
      <div class="top">
        <h1>{{ props.news.title }}</h1>
      </div>
      <div class="bottom">
        <div class="left">
          {{ appendReporterSuffix(props.news.writer) }}
        </div>
        <div class="right">
          <StateButton type="tag" size="sm">
            {{ formatDate(new Date(props.news.write_date)) }}
          </StateButton>
          <div class="bottom__icons">
            <span v-if="props.news.user_liked">💗</span>
            <span v-else>🤍</span>
          </div>
        </div>
      </div>
    </ContentBox>
  </component>
</template>

<style scoped lang="scss">
.top {
  h1 {
    font-size: 18px;
  }
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}

.bottom {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  margin-top: 10px;

  & .left {
    flex: 1;
    text-align: left;
  }

  & .right {
    display: flex;
    gap: 15px;
    align-items: center;
  }

  &__icons {
    display: flex;
    gap: 10px;
  }
}
</style>