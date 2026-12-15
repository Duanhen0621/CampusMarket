<template>
  <div class="page publish-page">
    <div class="page-heading">
      <span class="eyebrow">
        <AppIcon name="plus" :size="14" />
        发布闲置
      </span>
      <h1>把闲置好物分享给同学</h1>
      <p>填写基本信息并上传图片，提交后由管理员审核，通过后即可在首页展示。</p>
    </div>

    <el-card class="form-card" shadow="never">
      <el-form :model="form" label-position="top" class="publish-form">
        <section class="form-section">
          <h3 class="section-title">
            <span class="section-num">01</span>
            选择发布类型
          </h3>
          <div class="type-picker">
            <button
              v-for="option in typeOptions"
              :key="option.value"
              type="button"
              class="type-option"
              :class="{ active: form.type === option.value }"
              :aria-pressed="form.type === option.value"
              @click="form.type = option.value"
            >
              <span class="option-icon" :class="option.key">
                <AppIcon :name="option.icon" :size="20" />
              </span>
              <strong>{{ option.label }}</strong>
              <small>{{ option.desc }}</small>
            </button>
          </div>
        </section>

        <section class="form-section">
          <h3 class="section-title">
            <span class="section-num">02</span>
            物品信息
          </h3>
          <el-form-item label="标题" required>
            <el-input
              v-model="form.title"
              size="large"
              maxlength="100"
              show-word-limit
              placeholder="例如：九成新山地自行车，毕业出可小刀"
            />
          </el-form-item>

          <el-form-item :label="form.type === 1 ? '出售价格' : '参考价格'">
            <div class="price-field">
              <span class="price-prefix">¥</span>
              <el-input-number
                v-model="form.price"
                :min="0"
                :precision="2"
                :disabled="form.type !== 1"
                controls-position="right"
              />
              <span class="field-inline-tip">
                {{
                  form.type === 1
                    ? '设置你的心理价位，填写 0 表示赠送'
                    : '求购 / 交换可不填，默认显示“面议”'
                }}
              </span>
            </div>
          </el-form-item>

          <el-form-item label="物品描述">
            <el-input
              v-model="form.description"
              type="textarea"
              :rows="5"
              maxlength="1000"
              show-word-limit
              placeholder="介绍一下物品成色、使用情况、交易方式等，让同学更了解它"
            />
          </el-form-item>
        </section>

        <section class="form-section">
          <h3 class="section-title">
            <span class="section-num">03</span>
            联系方式与图片
          </h3>
          <el-form-item label="联系方式" required>
            <el-input
              v-model="form.contact_info"
              size="large"
              maxlength="200"
              placeholder="手机号、微信、QQ、邮箱均可，例如：微信 abc123"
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

          <el-form-item label="商品图片">
            <ImageUploader v-model="form.files" />
          </el-form-item>
        </section>

        <div class="form-actions">
          <el-button
            type="primary"
            size="large"
            class="submit-btn"
            :loading="loading"
            @click="submit"
          >
            <AppIcon name="check" :size="16" />
            提交审核
          </el-button>
          <el-button size="large" class="reset-btn" @click="resetForm">
            清空重填
          </el-button>
        </div>
        <p class="form-note">
          <AppIcon name="info" :size="14" />
          发布后需管理员审核通过，才会在首页展示。
        </p>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'

import http from '@/api/http'
import AppIcon from '@/components/AppIcon.vue'
import ImageUploader from '@/components/ImageUploader.vue'

const loading = ref(false)

const typeOptions = [
  { value: 1, label: '出售', desc: '给闲置标个价，换点零花钱', icon: 'bag', key: 'sell' },
  { value: 2, label: '求购', desc: '想收什么？让同学来帮你', icon: 'search', key: 'buy' },
  { value: 3, label: '交换', desc: '以物易物，各取所需', icon: 'swap', key: 'swap' },
]

const form = reactive({
  title: '',
  type: 1,
  price: null,
  description: '',
  contact_info: '',
  files: [],
})

function resetForm() {
  form.title = ''
  form.type = 1
  form.price = null
  form.description = ''
  form.contact_info = ''
  form.files = []
}

async function submit() {
  if (!form.title.trim()) {
    ElMessage.warning('请填写标题')
    return
  }
  if (form.type === 1 && (form.price === null || form.price === undefined)) {
    ElMessage.warning('出售商品请填写价格')
    return
  }
  if (!form.contact_info.trim()) {
    ElMessage.warning('请填写联系方式（手机号、微信、QQ 或邮箱）')
    return
  }
  loading.value = true
  try {
    const imageUrls = []
    for (const file of form.files) {
      if (!file.raw) continue
      const formData = new FormData()
      formData.append('file', file.raw)
      const { data } = await http.post('/uploads/image', formData)
      imageUrls.push(data.data.url)
    }

    await http.post('/items', {
      title: form.title,
      description: form.description || null,
      type: form.type,
      price: form.type === 1 ? form.price : null,
      image_urls: imageUrls,
      contact_info: form.contact_info.trim(),
    })
    ElMessage.success('发布成功，等待审核')
    form.title = ''
    form.description = ''
    form.price = null
    form.contact_info = ''
    form.files = []
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '发布失败')
  } finally {
    loading.value = false
  }
}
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

.type-picker {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 12px;
}

.type-option {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  padding: 14px 15px;
  text-align: left;
  border: 1.5px solid var(--cm-border);
  border-radius: 16px;
  background: #fff;
  cursor: pointer;
  transition:
    border-color 0.2s ease,
    background 0.2s ease,
    box-shadow 0.2s ease,
    transform 0.2s ease;
}

.type-option:hover {
  border-color: var(--cm-border-strong);
  transform: translateY(-1px);
}

.type-option.active {
  border-color: var(--cm-primary);
  background: var(--cm-primary-softer);
  box-shadow: 0 8px 20px rgba(15, 155, 118, 0.12);
}

.option-icon {
  width: 38px;
  height: 38px;
  display: grid;
  place-items: center;
  border-radius: 12px;
}

.option-icon.sell {
  background: var(--cm-primary-soft);
  color: var(--cm-primary-strong);
}

.option-icon.buy {
  background: var(--cm-accent-soft);
  color: var(--cm-accent-strong);
}

.option-icon.swap {
  background: var(--cm-blue-soft);
  color: #2f66e0;
}

.type-option strong {
  margin-top: 10px;
  font-size: 14px;
  font-weight: 800;
  color: var(--cm-text);
}

.type-option small {
  margin-top: 3px;
  color: var(--cm-muted);
  font-size: 11.5px;
  line-height: 1.5;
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

.submit-btn {
  padding: 0 28px;
}

.reset-btn {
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

  .type-picker {
    grid-template-columns: 1fr;
  }

  .type-option {
    flex-direction: row;
    align-items: center;
    gap: 12px;
  }

  .type-option strong {
    margin-top: 0;
  }

  .type-option small {
    margin-top: 0;
  }

  .submit-btn {
    width: 100%;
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
