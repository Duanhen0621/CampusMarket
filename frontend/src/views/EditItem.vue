<template>
  <div class="page edit-page">
    <div class="page-heading">
      <span class="eyebrow">
        <AppIcon name="edit" :size="14" />
        编辑商品
      </span>
      <h1>完善商品信息</h1>
      <p>修改后会清空原审核结果，重新进入待审核状态。</p>
    </div>

    <el-card v-loading="loading" class="form-card" shadow="never">
      <el-form v-if="item" :model="form" label-position="top" class="edit-form">
        <section class="form-section">
          <h3 class="section-title">
            <span class="section-num">01</span>
            基本信息
          </h3>
          <el-form-item label="标题" required>
            <el-input
              v-model="form.title"
              size="large"
              maxlength="100"
              show-word-limit
            />
          </el-form-item>

          <div class="inline-fields">
            <el-form-item label="发布类型">
              <span class="type-badge" :class="typeKey">
                <AppIcon :name="typeIcon" :size="12" />
                {{ typeText }}
              </span>
            </el-form-item>

            <el-form-item :label="item.type === 1 ? '出售价格' : '参考价格'">
              <div class="price-field">
                <span class="price-prefix">¥</span>
                <el-input-number
                  v-model="form.price"
                  :min="0"
                  :precision="2"
                  :disabled="item.type !== 1"
                  controls-position="right"
                />
                <span class="field-inline-tip">
                  {{ item.type === 1 ? '元' : '求购 / 交换可不填' }}
                </span>
              </div>
            </el-form-item>
          </div>

          <el-form-item label="物品描述">
            <el-input
              v-model="form.description"
              type="textarea"
              :rows="5"
              maxlength="1000"
              show-word-limit
              placeholder="补充物品成色、使用情况等信息"
            />
          </el-form-item>
        </section>

        <section class="form-section">
          <h3 class="section-title">
            <span class="section-num">02</span>
            联系方式与图片
          </h3>
          <el-form-item label="联系方式" required>
            <el-input
              v-model="form.contact_info"
              size="large"
              maxlength="200"
              placeholder="手机号、微信、QQ、邮箱均可"
            >
              <template #prefix>
                <AppIcon name="phone" :size="16" />
              </template>
            </el-input>
            <div class="field-tip">
              <AppIcon name="lock" :size="13" />
              买家发起交易意向后才能在“我的订单”里看到，公开页面不展示
            </div>
          </el-form-item>

          <el-form-item label="现有图片">
            <div v-if="existingImages.length" class="existing-images">
              <div
                v-for="(url, index) in existingImages"
                :key="url"
                class="image-item"
              >
                <img :src="url" alt="商品图片" />
                <button
                  type="button"
                  class="remove-btn"
                  aria-label="移除图片"
                  @click="removeImage(index)"
                >
                  <AppIcon name="close" :size="13" />
                </button>
              </div>
            </div>
            <span v-else class="muted">暂无图片</span>
          </el-form-item>

          <el-form-item label="新增图片">
            <ImageUploader v-model="newFiles" />
          </el-form-item>
        </section>

        <div class="form-actions">
          <el-button
            type="primary"
            size="large"
            class="save-btn"
            :loading="saving"
            @click="submit"
          >
            <AppIcon name="check" :size="16" />
            保存并重新提交审核
          </el-button>
          <el-button size="large" class="cancel-btn" @click="$router.back()">
            取消
          </el-button>
        </div>
        <p class="form-note">
          <AppIcon name="info" :size="14" />
          修改后会清空原审核结果，重新进入待审核状态。
        </p>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'

import http from '@/api/http'
import AppIcon from '@/components/AppIcon.vue'
import ImageUploader from '@/components/ImageUploader.vue'

const route = useRoute()
const router = useRouter()

const loading = ref(true)
const saving = ref(false)
const item = ref(null)
const existingImages = ref([])
const newFiles = ref([])

const form = reactive({ title: '', description: '', price: null, contact_info: '' })

const typeMeta = {
  1: { text: '出售', key: 'sell', icon: 'bag' },
  2: { text: '求购', key: 'buy', icon: 'search' },
  3: { text: '交换', key: 'swap', icon: 'swap' },
}

const typeText = computed(() => typeMeta[item.value?.type]?.text || '闲置')
const typeKey = computed(() => typeMeta[item.value?.type]?.key || 'sell')
const typeIcon = computed(() => typeMeta[item.value?.type]?.icon || 'tag')

async function load() {
  loading.value = true
  try {
    const { data } = await http.get(`/items/${route.params.id}/edit`)
    item.value = data.data
    form.title = data.data.title
    form.description = data.data.description || ''
    form.price = data.data.price !== null ? Number(data.data.price) : null
    form.contact_info = data.data.contact_info || ''
    existingImages.value = [...(data.data.image_urls || [])]
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '加载商品失败')
    router.push('/profile')
  } finally {
    loading.value = false
  }
}

function removeImage(index) {
  existingImages.value.splice(index, 1)
}

async function submit() {
  if (!form.title.trim()) {
    ElMessage.warning('请填写标题')
    return
  }
  if (!form.contact_info.trim()) {
    ElMessage.warning('请填写联系方式（手机号、微信、QQ 或邮箱）')
    return
  }
  saving.value = true
  try {
    const uploaded = []
    for (const file of newFiles.value) {
      if (!file.raw) continue
      const formData = new FormData()
      formData.append('file', file.raw)
      const { data } = await http.post('/uploads/image', formData)
      uploaded.push(data.data.url)
    }
    await http.put(`/items/${route.params.id}`, {
      title: form.title,
      description: form.description || null,
      price: item.value.type === 1 ? form.price : null,
      image_urls: [...existingImages.value, ...uploaded],
      contact_info: form.contact_info.trim(),
    })
    ElMessage.success('已保存，重新进入审核')
    router.push('/profile')
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '保存失败')
  } finally {
    saving.value = false
  }
}

onMounted(load)
</script>

<style scoped>
.form-card {
  max-width: 780px;
  margin: 0 auto;
  border-radius: 26px;
}

.form-card :deep(.el-card__body) {
  padding: 30px 32px 26px;
}

.form-section {
  padding-bottom: 22px;
  margin-bottom: 22px;
  border-bottom: 1px dashed var(--cm-border);
}

.form-section:last-of-type {
  border-bottom: 0;
}

.section-title {
  display: flex;
  align-items: center;
  gap: 9px;
  margin: 0 0 18px;
  font-size: 15px;
  font-weight: 800;
  color: var(--cm-text);
}

.section-num {
  padding: 3px 8px;
  border-radius: 999px;
  background: var(--cm-primary-soft);
  color: var(--cm-primary-strong);
  font-size: 11px;
  font-weight: 800;
  letter-spacing: 0.8px;
}

.inline-fields {
  display: grid;
  grid-template-columns: minmax(0, 0.7fr) minmax(0, 1.3fr);
  gap: 18px;
}

.inline-fields :deep(.el-form-item) {
  margin-bottom: 16px;
}

.price-field {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
}

.price-prefix {
  color: var(--cm-price);
  font-size: 18px;
  font-weight: 800;
}

.field-inline-tip {
  color: var(--cm-muted);
  font-size: 12.5px;
}

.field-tip {
  display: flex;
  align-items: center;
  gap: 5px;
  margin-top: 5px;
  color: var(--cm-muted);
  font-size: 12px;
  line-height: 1.5;
}

.existing-images {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(104px, 1fr));
  gap: 12px;
  width: 100%;
}

.image-item {
  position: relative;
  aspect-ratio: 1;
  overflow: hidden;
  border-radius: 14px;
  border: 1px solid var(--cm-border);
  background: var(--cm-primary-softer);
}

.image-item img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}

.remove-btn {
  position: absolute;
  top: 6px;
  right: 6px;
  width: 26px;
  height: 26px;
  display: grid;
  place-items: center;
  border: 0;
  border-radius: 50%;
  background: rgba(10, 35, 29, 0.62);
  color: #fff;
  cursor: pointer;
  backdrop-filter: blur(4px);
  transition: background 0.2s ease;
}

.remove-btn:hover {
  background: #c44632;
}

.form-actions {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
  margin-top: 6px;
}

.form-actions .el-button {
  height: 46px;
  border-radius: 14px;
  margin-left: 0;
}

.save-btn {
  padding: 0 26px;
}

.cancel-btn {
  padding: 0 20px;
}

.form-note {
  display: flex;
  align-items: center;
  gap: 6px;
  margin: 14px 0 0;
  color: var(--cm-muted);
  font-size: 12px;
}

@media (max-width: 640px) {
  .form-card :deep(.el-card__body) {
    padding: 20px 16px 18px;
  }

  .inline-fields {
    grid-template-columns: 1fr;
    gap: 0;
  }

  .form-actions {
    flex-direction: column;
    align-items: stretch;
  }

  .form-actions .el-button {
    width: 100%;
    margin-left: 0;
  }
}
</style>
