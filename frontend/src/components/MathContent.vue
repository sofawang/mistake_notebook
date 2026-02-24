<template>
  <div class="math-content" v-html="renderedContent"></div>
</template>

<script setup>
import { computed } from 'vue'
import katex from 'katex'
import 'katex/dist/katex.min.css'

const props = defineProps({
  content: {
    type: String,
    default: ''
  }
})

const renderedContent = computed(() => {
  if (!props.content) return ''

  let result = props.content

  // 渲染块级公式 $$...$$ (先处理块级，避免与行内公式冲突)
  result = result.replace(/\$\$([^\$]+?)\$\$/g, (match, formula) => {
    try {
      return katex.renderToString(formula, {
        throwOnError: false,
        displayMode: true
      })
    } catch (e) {
      return match
    }
  })

  // 渲染行内公式 $...$
  result = result.replace(/\$([^\$]+?)\$/g, (match, formula) => {
    try {
      return katex.renderToString(formula, {
        throwOnError: false,
        displayMode: false
      })
    } catch (e) {
      return match
    }
  })

  // 保留换行
  result = result.replace(/\n/g, '<br>')

  return result
})
</script>

<style scoped>
.math-content {
  line-height: 1.8;
  word-wrap: break-word;
}

.math-content :deep(.katex) {
  font-size: 1.1em;
}

.math-content :deep(.katex-display) {
  margin: 1em 0;
}
</style>
