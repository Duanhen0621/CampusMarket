<template>
  <div class="page detail-page">
    <div v-if="error" class="cm-card error-wrap fade-up">
      <div class="empty-state">
        <img src="/profile.png" alt="" />
        <h3>{{ error }}</h3>
        <p>商品可能已下架或尚未通过审核</p>
        <button type="button" class="btn-primary" @click="$router.push('/')">
          <AppIcon name="arrowLeft" :size="15" />
          返回首页逛逛
        </button>
      </div>
    </div>

    <template v-else>
      <div class="detail-topbar">
        <button type="button" class="back-link" @click="goBack">
          <AppIcon name="arrowLeft" :size="16" />
          返回
        </button>
        <span v-if="item" class="crumb">
          集市 / {{ typeText }} / {{ item.title }}
        </span>
      </div>

      <div v-if="loading && !item" class="detail-skeleton cm-card">
        <div class="skeleton sk-gallery" />
        <div class="sk-info">
          <div class="skeleton sk-line w-30" />
          <div class="skeleton sk-line w-90 tall" />
          <div class="skeleton sk-line w-40 price" />
          <div class="skeleton sk-line w-100 block" />
          <div class="skeleton sk-line w-80" />
          <div class="skeleton sk-line w-65" />
          <div class="skeleton sk-line w-50" />
        </div>
      </div>

      <template v-else-if="item">
        <div v-if="isPreview" class="preview-banner">
          <AppIcon name="eye" :size="18" />
          <div>
            <strong>管理员预览 · {{ statusText }}</strong>
            <span v-if="item.reject_reason">
              驳回原因：{{ item.reject_reason }}
            </span>
          </div>
        </div>

        <section class="detail-main cm-card fade-up">
          <div class="gallery">
            <div class="detail-cover">
              <img v-if="activeCover" :src="activeCover" :alt="item.title" />
              <div v-else class="cover-empty">
                <img src="/profile.png" alt="" />
                <span>暂无图片</span>
              </div>
            </div>

            <div v-if="images.length > 1" class="thumbs">
              <button
                v-for="url in images"
                :key="url"
                type="button"
                class="thumb"
                :class="{ active: url === activeCover }"
                @click="activeCover = url"
              >
                <img :src="url" alt="商品图片缩略图" />
              </button>
            </div>
          </div>

          <div class="detail-info">
            <div class="info-badges">
              <span class="type-badge" :class="typeKey">
                <AppIcon :name="typeIcon" :size="12" />
                {{ typeText }}
              </span>
              <span v-if="isPreview" class="status-badge" :class="statusClass">
                {{ statusText }}
              </span>
            </div>

            <h1 class="detail-title">{{ item.title }}</h1>

            <div class="detail-price">
              <template v-if="item.price !== null">
                <small>¥</small>{{ formatPrice(item.price) }}
              </template>
              <template v-else>面议</template>
            </div>

            <div class="meta-list">
              <div class="meta-item">
                <span class="meta-icon">
                  <AppIcon name="user" :size="16" />
                </span>
                <div>
                  <small>发布者</small>
                  <strong>{{ item.publisher_display_name || '#' + item.user_id }}</strong>
                </div>
              </div>
              <div class="meta-item">
                <span class="meta-icon">
                  <AppIcon name="clock" :size="16" />
                </span>
                <div>
                  <small>发布时间</small>
                  <strong>{{ formatTime(item.created_at) }}</strong>
                </div>
              </div>
              <div class="meta-item">
                <span class="meta-icon">
                  <AppIcon name="tag" :size="16" />
                </span>
                <div>
                  <small>交易方式</small>
                  <strong>{{ typeText }}</strong>
                </div>
              </div>
            </div>

            <div class="desc-block">
              <h3>物品描述</h3>
              <p>{{ item.description || '发布者暂未填写描述。' }}</p>
            </div>

            <div v-if="isPreview" class="detail-actions">
              <template v-if="item.status === 0">
                <el-button type="primary" size="large" :loading="auditing" @click="audit(1)">
                  <AppIcon name="check" :size="16" />
                  审核通过
                </el-button>
                <el-button type="danger" size="large" :loading="auditing" @click="audit(2)">
                  驳回
                </el-button>
              </template>
              <el-button size="large" @click="router.push('/admin')">
                返回审核列表
              </el-button>
            </div>

            <div v-else class="detail-actions">
              <el-button
                type="primary"
                size="large"
                class="main-action"
                :loading="ordering"
                @click="createOrder"
              >
                <AppIcon name="sparkles" :size="16" />
                {{ actionText }}
              </el-button>
              <el-button
                size="large"
                class="fav-btn"
                :class="{ 'is-fav': favorited }"
                :loading="favoriting"
                @click="toggleFavorite"
              >
                <AppIcon name="heart" :size="16" />
                {{ favorited ? '已收藏' : '收藏' }}
              </el-button>
            </div>

            <div v-if="!isPreview" class="secondary-actions">
              <button type="button" class="text-action" @click="reportItem">
                <AppIcon name="flag" :size="14" />
                举报商品
              </button>
              <span class="text-sep">·</span>
              <button type="button" class="text-action" @click="reportSeller">
                <AppIcon name="shieldAlert" :size="14" />
                举报卖家
              </button>
            </div>

            <div v-if="!isPreview" class="safety-tip">
              <AppIcon name="shield" :size="18" />
              <p>
                <strong>交易小贴士</strong>
                建议在图书馆、食堂等校内公共区域当面交易，验货后再确认完成。
              </p>
            </div>
          </div>
        </section>

        <section v-if="!isPreview" class="messages-card cm-card fade-up">
          <div class="messages-head">
            <div>
              <h2>
                留言
                <span class="message-count">{{ messages.length }}</span>
              </h2>
              <p>和发布者聊聊细节，约个方便的时间面交吧</p>
            </div>
            <AppIcon name="chat" :size="24" class="messages-head-icon" />
          </div>

          <div v-if="messages.length" class="message-list">
            <div
              v-for="message in messages"
              :key="message.id"
              class="message-row"
              :class="{ own: message.user_id === auth.user?.id }"
            >
              <span class="message-avatar">
                {{ (message.display_name || message.student_id || '同').slice(0, 1) }}
              </span>
              <div class="message-main">
                <div class="message-meta">
                  <strong>
                    {{ message.display_name || message.student_id || `#${message.user_id}` }}
                  </strong>
                  <span>{{ formatTime(message.created_at) }}</span>
                </div>
                <div class="message-bubble">{{ message.content }}</div>
              </div>
            </div>
          </div>

          <div v-else class="messages-empty">
            <AppIcon name="chat" :size="28" />
            <p>还没有留言，来问问商品还在不在吧～</p>
          </div>

          <form class="message-form" @submit.prevent="sendMessage">
            <el-input
              v-model="messageInput"
              placeholder="同学你好，商品还在吗？"
              maxlength="500"
              show-word-limit
              size="large"
            />
            <el-button
              type="primary"
              size="large"
              native-type="submit"
              :loading="sending"
            >
              发送留言
            </el-button>
          </form>
        </section>
      </template>
    </template>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'

import http from '@/api/http'
import AppIcon from '@/components/AppIcon.vue'
import { useAuthStore } from '@/stores/auth'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()

const item = ref(null)
const loading = ref(true)
const error = ref('')
const activeCover = ref('')
const messages = ref([])
const messageInput = ref('')
const favorited = ref(false)
const sending = ref(false)
const favoriting = ref(false)
const ordering = ref(false)
const auditing = ref(false)

const isPreview = computed(
  () => route.query.preview === '1' && auth.isAdmin,
)

const images = computed(() => item.value?.image_urls || [])

const typeMeta = {
  1: { text: '出售', key: 'sell', icon: 'bag', action: '我想要' },
  2: { text: '求购', key: 'buy', icon: 'search', action: '我要出售' },
  3: { text: '交换', key: 'swap', icon: 'swap', action: '我想交换' },
}

const typeText = computed(() => typeMeta[item.value?.type]?.text || '闲置')
const typeKey = computed(() => typeMeta[item.value?.type]?.key || 'sell')
const typeIcon = computed(() => typeMeta[item.value?.type]?.icon || 'tag')

const actionText = computed(
  () => typeMeta[item.value?.type]?.action || '联系卖家',
)

const statusMap = {
  0: { text: '待审核', className: 'warn' },
  1: { text: '展示中', className: 'ok' },
  2: { text: '已驳回', className: 'danger' },
  3: { text: '已下架', className: 'info' },
}

const statusText = computed(
  () => statusMap[item.value?.status]?.text || '',
)

const statusClass = computed(
  () => statusMap[item.value?.status]?.className || 'info',
)

function formatTime(value) {
  if (!value) return ''
  return String(value).replace('T', ' ').slice(0, 16)
}

function formatPrice(value) {
  const num = Number(value)
  if (Number.isNaN(num)) return value
  return Number.isInteger(num)
    ? String(num)
    : num.toFixed(2).replace(/0+$/, '').replace(/\.$/, '')
}

function goBack() {
  if (window.history.length > 1) {
    router.back()
  } else {
    router.push('/')
  }
}

async function load() {
  loading.value = true
  try {
    const url = isPreview.value
      ? `/admin/items/${route.params.id}`
      : `/items/${route.params.id}`
    const { data } = await http.get(url)
    item.value = data.data
    activeCover.value = data.data.cover_url || ''
  } catch (err) {
    error.value = err.response?.data?.detail || '商品加载失败'
  } finally {
    loading.value = false
  }
}

async function loadMessages() {
  try {
    const { data } = await http.get(`/items/${route.params.id}/messages`, {
      params: { page: 1, size: 100 },
    })
    messages.value = data.data.list
  } catch {
    messages.value = []
  }
}

async function checkFavorite() {
  if (!auth.isLoggedIn) return
  try {
    const { data } = await http.get(`/favorites/check/${route.params.id}`)
    favorited.value = data.data.favorited
  } catch {
    favorited.value = false
  }
}

function requireLogin() {
  if (auth.isLoggedIn) return true
  ElMessage.warning('请先登录')
  router.push({ name: 'login', query: { redirect: route.fullPath } })
  return false
}

async function sendMessage() {
  if (!requireLogin()) return
  const content = messageInput.value.trim()
  if (!content) {
    ElMessage.warning('请输入留言内容')
    return
  }
  sending.value = true
  try {
    const { data } = await http.post(`/items/${route.params.id}/messages`, {
      content,
    })
    messages.value.push(data.data)
    messageInput.value = ''
  } catch (err) {
    ElMessage.error(err.response?.data?.detail || '留言失败')
  } finally {
    sending.value = false
  }
}

async function toggleFavorite() {
  if (!requireLogin()) return
  favoriting.value = true
  try {
    if (favorited.value) {
      await http.delete(`/items/${route.params.id}/favorite`)
      favorited.value = false
      ElMessage.success('已取消收藏')
    } else {
      await http.post(`/items/${route.params.id}/favorite`)
      favorited.value = true
      ElMessage.success('收藏成功')
    }
  } catch (err) {
    ElMessage.error(err.response?.data?.detail || '操作失败')
  } finally {
    favoriting.value = false
  }
}

async function createOrder() {
  if (!requireLogin()) return
  ordering.value = true
  try {
    await http.post('/orders', { item_id: Number(route.params.id) })
    ElMessage.success('交易意向已发起，请等待卖家确认')
    router.push({ name: 'profile' })
  } catch (err) {
    ElMessage.error(err.response?.data?.detail || '发起交易意向失败')
  } finally {
    ordering.value = false
  }
}

async function reportItem() {
  if (!requireLogin()) return
  try {
    const { value } = await ElMessageBox.prompt('请描述举报原因', '举报商品', {
      inputPattern: /\S+/,
      inputErrorMessage: '请填写举报原因',
    })
    await http.post('/reports', {
      target_type: 1,
      target_id: Number(route.params.id),
      reason: value,
    })
    ElMessage.success('举报已提交，等待管理员处理')
  } catch (err) {
    if (err !== 'cancel' && err !== 'close') {
      ElMessage.error(err.response?.data?.detail || '举报失败')
    }
  }
}

async function reportSeller() {
  if (!requireLogin()) return
  try {
    const { value } = await ElMessageBox.prompt('请描述举报原因', '举报卖家', {
      inputPattern: /\S+/,
      inputErrorMessage: '请填写举报原因',
    })
    await http.post('/reports', {
      target_type: 2,
      target_id: item.value.user_id,
      reason: value,
    })
    ElMessage.success('举报已提交，等待管理员处理')
  } catch (err) {
    if (err !== 'cancel' && err !== 'close') {
      ElMessage.error(err.response?.data?.detail || '举报失败')
    }
  }
}

async function audit(status) {
  let reason = null
  try {
    if (status === 2) {
      const { value } = await ElMessageBox.prompt(
        '请输入驳回原因',
        '驳回商品',
        {
          inputPattern: /\S+/,
          inputErrorMessage: '请填写驳回原因',
        },
      )
      reason = value
    } else {
      await ElMessageBox.confirm('确定通过该商品审核吗？', '审核商品', {
        type: 'warning',
      })
    }
  } catch {
    return
  }

  auditing.value = true
  try {
    await http.put(`/admin/items/${route.params.id}/audit`, {
      status,
      reason,
    })
    ElMessage.success(status === 1 ? '审核通过' : '已驳回')
    router.push('/admin')
  } catch (err) {
    ElMessage.error(err.response?.data?.detail || '审核失败')
  } finally {
    auditing.value = false
  }
}

onMounted(async () => {
  await load()
  if (item.value && !isPreview.value) {
    loadMessages()
    checkFavorite()
  }
})
</script>

<style scoped>
.error-wrap {
  padding: 20px;
}

.error-wrap .btn-primary {
  margin-top: 10px;
}

.detail-topbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  margin-bottom: 16px;
}

.back-link {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 7px 12px 7px 9px;
  border: 1px solid var(--cm-border);
  border-radius: 999px;
  background: #fff;
  color: var(--cm-text-2);
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  transition:
    color 0.2s ease,
    border-color 0.2s ease,
    background 0.2s ease;
}

.back-link:hover {
  color: var(--cm-primary-strong);
  border-color: var(--cm-primary);
  background: var(--cm-primary-softer);
}

.crumb {
  color: var(--cm-muted);
  font-size: 12.5px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  max-width: 60%;
}

.preview-banner {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 16px;
  padding: 12px 16px;
  border-radius: 16px;
  border: 1px solid #f2dcab;
  background: #fff8e8;
  color: #7a5410;
}

.preview-banner strong {
  display: block;
  font-size: 13.5px;
}

.preview-banner span {
  display: block;
  margin-top: 2px;
  font-size: 12.5px;
  opacity: 0.86;
}

.detail-skeleton {
  display: grid;
  grid-template-columns: minmax(0, 1.05fr) minmax(0, 0.95fr);
  gap: 34px;
  padding: 26px;
}

.sk-gallery {
  aspect-ratio: 4 / 3;
  border-radius: 20px;
}

.sk-info {
  display: flex;
  flex-direction: column;
  gap: 13px;
  padding-top: 6px;
}

.sk-line {
  height: 13px;
  border-radius: 7px;
}

.sk-line.tall {
  height: 26px;
}

.sk-line.price {
  height: 30px;
  width: 42%;
}

.sk-line.block {
  height: 92px;
  margin-top: 4px;
}

.w-30 {
  width: 30%;
}

.w-40 {
  width: 40%;
}

.w-50 {
  width: 50%;
}

.w-65 {
  width: 65%;
}

.w-80 {
  width: 80%;
}

.w-90 {
  width: 90%;
}

.w-100 {
  width: 100%;
}

.detail-main {
  display: grid;
  grid-template-columns: minmax(0, 1.05fr) minmax(0, 0.95fr);
  gap: 36px;
  padding: 26px;
  border-radius: 28px;
}

.detail-cover {
  position: relative;
  aspect-ratio: 4 / 3;
  overflow: hidden;
  border-radius: 20px;
  background: var(--cm-primary-softer);
  border: 1px solid var(--cm-border);
}

.detail-cover img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}

.cover-empty {
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 8px;
  color: #9db0a9;
  font-size: 13px;
}

.cover-empty img {
  width: 76px;
  height: 76px;
  object-fit: contain;
  opacity: 0.9;
}

.thumbs {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-top: 12px;
}

.thumb {
  width: 68px;
  height: 68px;
  padding: 0;
  overflow: hidden;
  border: 2px solid transparent;
  border-radius: 14px;
  background: var(--cm-primary-softer);
  opacity: 0.72;
  cursor: pointer;
  transition:
    opacity 0.2s ease,
    border-color 0.2s ease,
    transform 0.2s ease;
}

.thumb img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}

.thumb:hover {
  opacity: 1;
  transform: translateY(-2px);
}

.thumb.active {
  border-color: var(--cm-primary);
  opacity: 1;
  box-shadow: 0 6px 14px rgba(15, 155, 118, 0.2);
}

.detail-info {
  display: flex;
  flex-direction: column;
  min-width: 0;
  padding: 4px 2px;
}

.info-badges {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}

.detail-title {
  margin: 12px 0 12px;
  font-size: clamp(22px, 2.6vw, 30px);
  font-weight: 800;
  line-height: 1.32;
  letter-spacing: -0.5px;
  color: var(--cm-text);
  word-break: break-word;
}

.detail-price {
  margin-bottom: 20px;
  color: var(--cm-price);
  font-size: 34px;
  font-weight: 800;
  line-height: 1;
  letter-spacing: -1px;
}

.detail-price small {
  margin-right: 3px;
  font-size: 18px;
  font-weight: 700;
}

.meta-list {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(120px, 1fr));
  gap: 10px;
  padding: 12px;
  margin-bottom: 18px;
  border-radius: 16px;
  background: var(--cm-primary-softer);
  border: 1px solid var(--cm-border);
}

.meta-item {
  display: flex;
  align-items: center;
  gap: 9px;
  min-width: 0;
}

.meta-icon {
  width: 32px;
  height: 32px;
  flex: none;
  display: grid;
  place-items: center;
  border-radius: 10px;
  background: #fff;
  border: 1px solid var(--cm-border);
  color: var(--cm-primary);
}

.meta-item small {
  display: block;
  color: var(--cm-muted);
  font-size: 11px;
  line-height: 1.2;
}

.meta-item strong {
  display: block;
  margin-top: 2px;
  color: var(--cm-text);
  font-size: 12.5px;
  font-weight: 700;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.desc-block {
  margin-bottom: 20px;
}

.desc-block h3 {
  margin: 0 0 8px;
  color: var(--cm-muted);
  font-size: 12.5px;
  font-weight: 700;
  letter-spacing: 0.6px;
}

.desc-block p {
  margin: 0;
  color: var(--cm-text-2);
  font-size: 14px;
  line-height: 1.85;
  white-space: pre-wrap;
  word-break: break-word;
}

.detail-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.detail-actions .el-button {
  height: 48px;
  border-radius: 14px;
  margin-left: 0;
}

.main-action {
  flex: 1;
  min-width: 160px;
  font-size: 15px;
}

.fav-btn {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  min-width: 108px;
}

.fav-btn.is-fav {
  color: var(--cm-price);
  border-color: #ffd3bc;
  background: var(--cm-price-soft);
}

.fav-btn.is-fav :deep(.app-icon) {
  fill: currentColor;
}

.secondary-actions {
  display: flex;
  align-items: center;
  gap: 7px;
  margin-top: 12px;
}

.text-action {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 4px 2px;
  border: 0;
  background: transparent;
  color: var(--cm-muted);
  font-size: 12.5px;
  font-family: inherit;
  cursor: pointer;
  transition: color 0.2s ease;
}

.text-action:hover {
  color: #c44632;
}

.text-sep {
  color: var(--cm-border-strong);
  font-size: 12px;
}

.safety-tip {
  display: flex;
  align-items: flex-start;
  gap: 9px;
  margin-top: 18px;
  padding: 12px 14px;
  border-radius: 14px;
  border: 1px solid #f0e5cd;
  background: #fbf7ee;
  color: #7a6a4a;
  font-size: 12px;
  line-height: 1.65;
}

.safety-tip :deep(.app-icon) {
  flex: none;
  margin-top: 1px;
  color: var(--cm-accent-strong);
}

.safety-tip p {
  margin: 0;
}

.safety-tip strong {
  margin-right: 4px;
  color: #5c4b2c;
}

.messages-card {
  margin-top: 22px;
  padding: 26px;
  border-radius: 24px;
}

.messages-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
  margin-bottom: 18px;
}

.messages-head h2 {
  display: flex;
  align-items: center;
  gap: 8px;
  margin: 0 0 5px;
  font-size: 18px;
  font-weight: 800;
  color: var(--cm-text);
}

.message-count {
  padding: 2px 9px;
  border-radius: 999px;
  background: var(--cm-primary-soft);
  color: var(--cm-primary-strong);
  font-size: 12px;
  font-weight: 700;
}

.messages-head p {
  margin: 0;
  color: var(--cm-muted);
  font-size: 13px;
}

.messages-head-icon {
  color: var(--cm-border-strong);
}

.message-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
  max-height: 460px;
  overflow-y: auto;
  padding: 2px 6px 2px 2px;
}

.message-row {
  display: flex;
  align-items: flex-start;
  gap: 10px;
}

.message-avatar {
  width: 34px;
  height: 34px;
  flex: none;
  display: grid;
  place-items: center;
  border-radius: 50%;
  border: 1px solid var(--cm-border);
  background: var(--cm-primary-soft);
  color: var(--cm-primary-strong);
  font-size: 13px;
  font-weight: 800;
}

.message-main {
  display: flex;
  flex-direction: column;
  gap: 4px;
  max-width: 78%;
  min-width: 0;
}

.message-meta {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 12px;
}

.message-meta strong {
  color: var(--cm-text-2);
  font-weight: 700;
}

.message-meta span {
  color: var(--cm-muted);
  font-size: 11px;
}

.message-bubble {
  padding: 10px 14px;
  border-radius: 4px 14px 14px 14px;
  border: 1px solid var(--cm-border);
  background: #f7faf8;
  color: var(--cm-text-2);
  font-size: 13.5px;
  line-height: 1.65;
  word-break: break-word;
}

.message-row.own {
  flex-direction: row-reverse;
}

.message-row.own .message-main {
  align-items: flex-end;
}

.message-row.own .message-meta {
  flex-direction: row-reverse;
}

.message-row.own .message-avatar {
  border-color: transparent;
  background: linear-gradient(135deg, #17aa83, #0b7d5f);
  color: #fff;
}

.message-row.own .message-bubble {
  border-radius: 14px 4px 14px 14px;
  border-color: rgba(15, 155, 118, 0.16);
  background: var(--cm-primary-soft);
  color: #1d4d40;
}

.messages-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  padding: 22px 0 18px;
  color: var(--cm-muted);
  font-size: 13px;
}

.messages-empty :deep(.app-icon) {
  color: var(--cm-border-strong);
}

.messages-empty p {
  margin: 0;
}

.message-form {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  margin-top: 18px;
}

.message-form .el-input {
  flex: 1;
}

.message-form .el-button {
  flex: none;
  height: 46px;
  border-radius: 14px;
  padding: 0 22px;
}

@media (max-width: 900px) {
  .detail-main,
  .detail-skeleton {
    grid-template-columns: 1fr;
    gap: 22px;
    padding: 18px;
  }

  .detail-main {
    border-radius: 22px;
  }

  .messages-card {
    padding: 18px;
    border-radius: 20px;
  }

  .message-form {
    flex-direction: column;
  }

  .message-form .el-button {
    width: 100%;
  }
}

@media (max-width: 560px) {
  .crumb {
    display: none;
  }

  .detail-cover {
    border-radius: 16px;
  }

  .detail-title {
    font-size: 22px;
  }

  .detail-price {
    font-size: 28px;
  }

  .main-action {
    min-width: 0;
  }

  .detail-actions {
    flex-wrap: nowrap;
  }

  .fav-btn {
    min-width: 96px;
    flex: none;
  }
}
</style>
