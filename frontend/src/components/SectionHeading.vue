<template>
  <div class="section-heading-wrap">
    <h2 class="section-heading">
      <span class="bracket bracket-bl" aria-hidden="true"></span>
      <span class="heading-text">{{ title }}</span>
      <span class="bracket bracket-tr" aria-hidden="true"></span>
    </h2>
    <p v-if="subtitle" class="section-subtitle">{{ subtitle }}</p>
  </div>
</template>

<script setup>
defineProps({
  title: { type: String, required: true },
  subtitle: { type: String, default: '' },
})
</script>

<style scoped>
.section-heading-wrap {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  margin-bottom: 56px;
}

.section-heading {
  position: relative;
  display: inline-block;
  padding: 12px 28px;
  font-size: clamp(30px, 3.6vw, 50px);
  font-weight: 600;
  letter-spacing: -0.01em;
  color: #FFFFFF;
  line-height: 1.15;
}

.bracket {
  position: absolute;
  width: 44px;
  height: 44px;
  pointer-events: none;
}

.bracket-bl {
  left: 0;
  bottom: 0;
  border-left: 4px solid #55B000;
  border-bottom: 4px solid #55B000;
  border-bottom-left-radius: 16px;
  opacity: 0.9;
}

.bracket-tr {
  right: 0;
  top: 0;
  border-right: 4px solid #55B000;
  border-top: 4px solid #55B000;
  border-top-right-radius: 16px;
  opacity: 0.9;
}

.section-subtitle {
  margin-top: 14px;
  max-width: 680px;
  color: var(--text-secondary);
  font-size: 16px;
}
</style>
