<template>
  <el-card class="form-card" shadow="never">
    <h2 class="panel-title">发布闲置</h2>
    <el-form :model="form" label-width="80px">
      <el-form-item label="标题" required>
        <el-input v-model="form.title" maxlength="100" show-word-limit />
      </el-form-item>
      <el-form-item label="类型" required>
        <el-radio-group v-model="form.type">
          <el-radio :value="1">出售</el-radio>
          <el-radio :value="2">求购</el-radio>
          <el-radio :value="3">交换</el-radio>
        </el-radio-group>
      </el-form-item>
      <el-form-item label="价格">
        <el-input-number
          v-model="form.price"
          :min="0"
          :precision="2"
          :disabled="form.type !== 1"
        />
        <span class="muted" style="margin-left: 8px">
          {{ form.type === 1 ? '元' : '求购 / 交换可不填' }}
        </span>
      </el-form-item>
      <el-form-item label="描述">
        <el-input
          v-model="form.description"
          type="textarea"
          :rows="4"
          maxlength="1000"
          show-word-limit
        />
      </el-form-item>
      <el-form-item label="联系方式" required>
        <el-input
          v-model="form.contact_info"
          maxlength="200"
          placeholder="手机号、微信、QQ、邮箱均可，例如：微信 abc123"
        />
        <div class="muted contact-tip">
          买家发起交易意向后才能在“我的订单”里看到，公开页面不展示
        </div>
      </el-form-item>
      <el-form-item label="图片">
        <ImageUploader v-model="form.files" />
      </el-form-item>
      <el-form-item>
        <el-button type="primary" :loading="loading" @click="submit">
          提交审核
        </el-button>
      </el-form-item>
    </el-form>
    <div class="muted">发布后需管理员审核通过，才会在首页展示。</div>
  </el-card>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'

import http from '@/api/http'
import ImageUploader from '@/components/ImageUploader.vue'

const loading = ref(false)
const form = reactive({
  title: '',
  type: 1,
  price: null,
  description: '',
  contact_info: '',
  files: [],
})

async function submit() {
  if (!form.title.trim()) {
    ElMessage.warning('请填写标题')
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
      price: form.price,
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
.contact-tip { margin-top: 4px; font-size: 12px; }
</style>
