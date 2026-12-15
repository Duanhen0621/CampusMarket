<template>
  <div class="uploader">
    <el-upload
      v-model:file-list="fileList"
      list-type="picture-card"
      :auto-upload="false"
      :limit="limit"
      accept="image/*"
      :on-change="handleChange"
      :on-remove="handleChange"
      :on-exceed="handleExceed"
    >
      <div class="upload-trigger">
        <AppIcon name="image" :size="24" />
        <span>添加图片</span>
      </div>
    </el-upload>
    <div class="upload-hint">
      <AppIcon name="info" :size="14" />
      <span>支持 JPG / PNG / WebP，单张不超过 5MB，最多 {{ limit }} 张；上传后会自动压缩并返回 URL。</span>
    </div>
  </div>
</template>

<script setup>
import { ref, watch } from 'vue'
import { ElMessage } from 'element-plus'

import AppIcon from '@/components/AppIcon.vue'

const props = defineProps({
  modelValue: { type: Array, default: () => [] },
  limit: { type: Number, default: 9 },
})

const emit = defineEmits(['update:modelValue'])

const fileList = ref([])

watch(
  () => props.modelValue,
  (value) => {
    fileList.value = Array.isArray(value) ? value : []
  },
)

function handleChange(file, files) {
  if (file.size && file.size > 5 * 1024 * 1024) {
    ElMessage.warning('单张图片不能超过 5MB')
    fileList.value = fileList.value.filter((item) => item.uid !== file.uid)
    files = fileList.value
  }
  emit('update:modelValue', files)
}

function handleExceed() {
  ElMessage.warning(`最多上传 ${props.limit} 张图片`)
}
</script>

<style scoped>
.uploader {
  width: 100%;
}

.upload-trigger {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 5px;
  color: inherit;
  font-size: 12px;
  font-weight: 600;
}

.upload-hint {
  display: flex;
  align-items: flex-start;
  gap: 6px;
  margin-top: 8px;
  color: var(--cm-muted);
  font-size: 12px;
  line-height: 1.6;
}

.upload-hint :deep(.app-icon) {
  margin-top: 2px;
  flex: none;
}
</style>
