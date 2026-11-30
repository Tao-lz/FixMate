<template>
  <el-dialog
    :model-value="visible"
    title="参考来源详情"
    width="80%"
    top="6vh"
    @close="handleClose"
  >
    <div v-loading="loading" class="source-detail">
      <div v-if="error" class="error-tip">{{ error }}</div>

      <template v-else-if="!loading && rawContent !== null">
        <div class="detail-layout">
          <!-- 左：文档原文，高亮引用片段 -->
          <section class="raw-panel">
            <header class="panel-title">
              文档原文：<strong>{{ source?.source }}</strong>
            </header>
            <div class="raw-content">
              <template v-if="highlightParts">
                <span>{{ highlightParts.before }}</span>
                <mark class="highlight-chunk">{{ highlightParts.match }}</mark>
                <span>{{ highlightParts.after }}</span>
              </template>
              <template v-else>
                {{ rawContent }}
              </template>
            </div>
          </section>

          <!-- 右：检索到的片段 -->
          <aside class="chunk-panel">
            <header class="panel-title">检索片段</header>
            <div class="chunk-text">{{ source?.content }}</div>
            <p v-if="!highlightParts" class="fallback-tip">
              该片段未能在原文中精确匹配（可能因空白字符差异），请对照原文阅读。
            </p>
          </aside>
        </div>
      </template>
    </div>
  </el-dialog>
</template>

<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { getDocumentContent } from '../../api/documents'
import type { SourceReference } from '../../type/types'

const props = defineProps<{
  visible: boolean
  source: SourceReference | null
}>()

const emit = defineEmits<{
  (e: 'update:visible', val: boolean): void
}>()

const loading = ref(false)
const error = ref('')
const rawContent = ref<string | null>(null)

// 把原文拆成「前文 + 匹配片段 + 后文」三段
const highlightParts = computed(() => {
  if (rawContent.value === null || !props.source?.content) return null
  const idx = rawContent.value.indexOf(props.source.content)
  if (idx === -1) return null
  return {
    before: rawContent.value.slice(0, idx),
    match: props.source.content,
    after: rawContent.value.slice(idx + props.source.content.length),
  }
})

async function loadContent() {
  if (!props.source?.document_id) {
    error.value = '该来源缺少文档 ID，无法获取原文'
    return
  }

  loading.value = true
  error.value = ''
  rawContent.value = null

  try {
    const data = await getDocumentContent(props.source.document_id)
    rawContent.value = data.content
  } catch (e: any) {
    error.value = e.response?.data?.detail || '原文加载失败'
  } finally {
    loading.value = false
  }
}

function handleClose() {
  emit('update:visible', false)
}

// 弹窗打开时加载数据
watch(
  () => props.visible,
  (val) => {
    if (val && props.source) {
      loadContent()
    }
  }
)
</script>

<style scoped>
.source-detail {
  min-height: 300px;
}

.detail-layout {
  display: grid;
  grid-template-columns: 1.6fr 1fr;
  gap: 16px;
  height: 65vh;
}

.raw-panel,
.chunk-panel {
  display: flex;
  flex-direction: column;
  min-width: 0;
  border: 1px solid var(--fm-line);
  border-radius: 8px;
  background: var(--fm-surface);
  overflow: hidden;
}

.panel-title {
  flex-shrink: 0;
  padding: 12px 16px;
  color: var(--fm-muted);
  background: var(--fm-surface-muted);
  border-bottom: 1px solid var(--fm-line);
  font-size: 14px;
}

.raw-content {
  flex: 1;
  padding: 16px;
  overflow-y: auto;
  white-space: pre-wrap;
  line-height: 1.8;
  font-size: 14px;
  color: var(--fm-ink-soft);
}

.highlight-chunk {
  background: #f6deb2;
  color: #734c19;
  padding: 1px 2px;
  border-radius: 3px;
  font-weight: 500;
}

.chunk-text {
  flex: 1;
  padding: 16px;
  overflow-y: auto;
  white-space: pre-wrap;
  line-height: 1.7;
  font-size: 14px;
  color: var(--fm-ink);
  background: var(--fm-surface-muted);
}

.fallback-tip {
  padding: 8px 16px;
  margin: 0;
  font-size: 12px;
  color: #734c19;
  background: var(--fm-amber-soft);
  border-top: 1px solid #ecd3ab;
}

.error-tip {
  padding: 40px;
  text-align: center;
  color: var(--fm-red);
}

@media (max-width: 900px) {
  .detail-layout {
    grid-template-columns: 1fr;
    height: auto;
  }

  .raw-content,
  .chunk-text {
    max-height: 40vh;
  }
}
</style>
