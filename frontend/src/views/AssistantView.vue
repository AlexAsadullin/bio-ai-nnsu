<template>
  <div class="assistant-page container">
    <SectionHeading
      title="ИИ-Ассистент GigaChat"
      subtitle="Автоматическое определение дисциплины и умный подбор параграфов учебников ННГУ для бесплатного API GigaChat"
    />

    <AiAssistantWidget
      :disciplines="disciplines"
      :initial-query="initialQuery"
    />
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import SectionHeading from '../components/SectionHeading.vue'
import AiAssistantWidget from '../components/AiAssistantWidget.vue'

defineProps({
  disciplines: { type: Array, default: () => [] },
})

const route = useRoute()
const initialQuery = computed(() => (typeof route.query.q === 'string' ? route.query.q : ''))
</script>

<style scoped>
.assistant-page {
  padding-top: 48px;
}
</style>
