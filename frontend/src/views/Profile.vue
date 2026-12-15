<template>
  <div class="page profile-page">
    <section class="profile-hero cm-card fade-up">
      <div class="profile-main">
        <span class="profile-avatar">{{ avatarChar }}</span>
        <div class="profile-identity">
          <div class="profile-name-row">
            <h1>{{ auth.displayName || '校园用户' }}</h1>
            <span class="role-badge" :class="roleClass">
              <AppIcon :name="roleIcon" :size="13" />
              {{ roleText }}
            </span>
          </div>
          <div class="profile-sub">
            <span>
              <AppIcon name="user" :size="14" />
              学号 {{ auth.user?.student_id || '-' }}
            </span>
            <span v-if="auth.user?.nickname">
              <AppIcon name="tag" :size="14" />
              昵称 {{ auth.user.nickname }}
            </span>
            <span v-if="auth.user?.phone">
              <AppIcon name="phone" :size="14" />
              {{ auth.user.phone }}
            </span>
          </div>
        </div>
        <el-button class="edit-profile-btn" size="large" @click="openProfileEdit">
          <AppIcon name="edit" :size="15" />
          编辑资料
        </el-button>
      </div>

      <div class="profile-stats">
        <div class="stat-tile">
          <strong>{{ myItems.length }}</strong>
          <span>我的发布</span>
        </div>
        <div class="stat-tile">
          <strong>{{ favorites.length }}</strong>
          <span>我的收藏</span>
        </div>
        <div class="stat-tile">
          <strong>{{ orders.length }}</strong>
          <span>我的订单</span>
        </div>
        <div class="stat-tile">
          <strong>{{ myReports.length }}</strong>
          <span>我的举报</span>
        </div>
      </div>
    </section>

    <section class="profile-tabs cm-card fade-up">
      <el-tabs v-model="activeTab">
        <el-tab-pane name="items">
          <template #label>
            <span class="tab-label">
              <AppIcon name="box" :size="15" />
              我的发布
              <em v-if="myItems.length">{{ myItems.length }}</em>
            </span>
          </template>

          <div v-loading="loading" class="panel-body">
            <div v-if="!loading && !myItems.length" class="empty-state">
              <img src="/profile.png" alt="" />
              <h3>还没有发布过闲置</h3>
              <p>把宿舍里用不上的好物分享给同学吧</p>
              <button type="button" class="btn-primary" @click="$router.push('/publish')">
                <AppIcon name="plus" :size="15" />
                去发布
              </button>
            </div>

            <div v-else class="item-list">
              <article v-for="row in myItems" :key="row.id" class="item-row">
                <div class="row-cover">
                  <img v-if="row.cover_url" :src="row.cover_url" :alt="row.title" />
                  <img v-else src="/profile.png" alt="" class="fallback-logo" />
                </div>

                <div class="row-main">
                  <div class="row-title-line">
                    <h3>{{ row.title }}</h3>
                    <span class="status-badge" :class="statusMap[row.status]?.badge">
                      {{ statusMap[row.status]?.text || '未知' }}
                    </span>
                  </div>
                  <div class="row-meta">
                    <span class="row-price">
                      {{ row.price !== null ? `¥ ${formatPrice(row.price)}` : '面议' }}
                    </span>
                    <span class="type-badge" :class="typeKey(row.type)">
                      {{ typeText(row.type) }}
                    </span>
                    <span class="row-time">
                      <AppIcon name="clock" :size="13" />
                      {{ formatTime(row.created_at) }}
                    </span>
                  </div>
                  <p v-if="row.reject_reason" class="reject-note">
                    驳回原因：{{ row.reject_reason }}
                  </p>
                </div>

                <div class="row-actions">
                  <template v-if="row.status !== 3">
                    <el-button
                      size="small"
                      type="primary"
                      @click="$router.push(`/items/${row.id}/edit`)"
                    >
                      <AppIcon name="edit" :size="13" />
                      编辑
                    </el-button>
                    <el-button size="small" @click="offShelf(row)">下架</el-button>
                  </template>
                  <span v-else class="muted">已下架</span>
                </div>
              </article>
            </div>
          </div>
        </el-tab-pane>

        <el-tab-pane name="favorites">
          <template #label>
            <span class="tab-label">
              <AppIcon name="heart" :size="15" />
              我的收藏
              <em v-if="favorites.length">{{ favorites.length }}</em>
            </span>
          </template>

          <div v-loading="favLoading" class="panel-body">
            <div v-if="!favLoading && !favorites.length" class="empty-state">
              <img src="/profile.png" alt="" />
              <h3>还没有收藏好物</h3>
              <p>遇到心动的商品，点一下收藏方便回来看看</p>
              <button type="button" class="btn-ghost" @click="$router.push('/')">
                去逛逛集市
              </button>
            </div>

            <div v-else class="item-list">
              <article v-for="row in favorites" :key="row.id" class="item-row">
                <div class="row-cover">
                  <img v-if="row.cover_url" :src="row.cover_url" :alt="row.title" />
                  <img v-else src="/profile.png" alt="" class="fallback-logo" />
                </div>

                <div class="row-main">
                  <div class="row-title-line">
                    <button
                      type="button"
                      class="row-title-btn"
                      @click="$router.push(`/items/${row.id}`)"
                    >
                      {{ row.title }}
                    </button>
                    <span class="status-badge" :class="statusMap[row.status]?.badge">
                      {{ statusMap[row.status]?.text || '未知' }}
                    </span>
                  </div>
                  <div class="row-meta">
                    <span class="row-price">
                      {{ row.price !== null ? `¥ ${formatPrice(row.price)}` : '面议' }}
                    </span>
                    <span class="type-badge" :class="typeKey(row.type)">
                      {{ typeText(row.type) }}
                    </span>
                    <span class="row-time">
                      <AppIcon name="user" :size="13" />
                      {{ row.publisher_display_name || '校园用户' }}
                    </span>
                  </div>
                </div>

                <div class="row-actions">
                  <el-button size="small" @click="removeFavorite(row)">
                    取消收藏
                  </el-button>
                </div>
              </article>
            </div>
          </div>
        </el-tab-pane>

        <el-tab-pane name="orders">
          <template #label>
            <span class="tab-label">
              <AppIcon name="bag" :size="15" />
              我的订单
              <em v-if="orders.length">{{ orders.length }}</em>
            </span>
          </template>

          <div v-loading="orderLoading" class="panel-body">
            <div v-if="!orderLoading && !orders.length" class="empty-state">
              <img src="/profile.png" alt="" />
              <h3>还没有交易订单</h3>
              <p>在商品详情页点击“我想要”，即可发起交易意向</p>
            </div>

            <div v-else class="order-list">
              <article v-for="row in orders" :key="row.id" class="order-card">
                <div class="order-cover">
                  <img v-if="row.item_cover_url" :src="row.item_cover_url" :alt="row.item_title" />
                  <img v-else src="/profile.png" alt="" class="fallback-logo" />
                </div>

                <div class="order-main">
                  <div class="order-head">
                    <button
                      type="button"
                      class="row-title-btn"
                      @click="$router.push(`/items/${row.item_id}`)"
                    >
                      {{ row.item_title }}
                    </button>
                    <div class="order-badges">
                      <span class="role-tag" :class="isSeller(row) ? 'seller' : 'buyer'">
                        {{ isSeller(row) ? '我是卖家' : '我是买家' }}
                      </span>
                      <span
                        class="status-badge"
                        :class="orderStatusMap[row.status]?.badge"
                      >
                        {{ orderStatusMap[row.status]?.text || '未知' }}
                      </span>
                    </div>
                  </div>

                  <div class="order-grid">
                    <div class="order-info">
                      <small>{{ isSeller(row) ? '买家' : '卖家' }}</small>
                      <strong>
                        {{
                          isSeller(row)
                            ? row.buyer_display_name || row.buyer_student_id
                            : row.seller_display_name || row.seller_student_id
                        }}
                      </strong>
                    </div>
                    <div class="order-info">
                      <small>{{ isSeller(row) ? '买家手机号' : '卖家联系方式' }}</small>
                      <strong>
                        {{
                          isSeller(row)
                            ? row.buyer_phone || '未填写'
                            : row.item_contact_info || row.seller_phone || '未填写'
                        }}
                      </strong>
                    </div>
                    <div class="order-info">
                      <small>创建时间</small>
                      <strong>{{ formatTime(row.created_at) }}</strong>
                    </div>
                    <div class="order-info">
                      <small>约见信息</small>
                      <div class="meeting-line">
                        <span v-if="row.meeting_time || row.meeting_place">
                          {{ row.meeting_time ? formatTime(row.meeting_time) : '时间待定' }}
                          ·
                          {{ row.meeting_place || '地点待定' }}
                        </span>
                        <span v-else class="muted-inline">未约定</span>
                        <button type="button" class="mini-link" @click="openMeeting(row)">
                          {{ row.status === 0 || row.status === 1 ? '设置' : '查看' }}
                        </button>
                      </div>
                    </div>
                  </div>

                  <div v-if="row.contact_note" class="order-note">
                    <AppIcon name="info" :size="13" />
                    备注：{{ row.contact_note }}
                  </div>
                </div>

                <div class="order-actions">
                  <template v-if="row.status === 0">
                    <el-button
                      v-if="isSeller(row)"
                      size="small"
                      type="primary"
                      @click="updateOrder(row, 1)"
                    >
                      确认交易
                    </el-button>
                    <el-button size="small" @click="updateOrder(row, 3)">
                      取消订单
                    </el-button>
                  </template>
                  <template v-else-if="row.status === 1">
                    <el-button size="small" type="primary" @click="updateOrder(row, 2)">
                      完成交易
                    </el-button>
                    <el-button size="small" @click="updateOrder(row, 3)">
                      取消订单
                    </el-button>
                  </template>
                  <span v-else class="muted">—</span>
                </div>
              </article>
            </div>
          </div>
        </el-tab-pane>

        <el-tab-pane name="reports">
          <template #label>
            <span class="tab-label">
              <AppIcon name="flag" :size="15" />
              我的举报
              <em v-if="myReports.length">{{ myReports.length }}</em>
            </span>
          </template>

          <div v-loading="reportLoading" class="panel-body">
            <div v-if="!reportLoading && !myReports.length" class="empty-state">
              <img src="/profile.png" alt="" />
              <h3>暂无举报记录</h3>
              <p>遇到违规内容可以及时举报，管理员会尽快处理</p>
            </div>

            <div v-else class="report-list">
              <article v-for="row in myReports" :key="row.id" class="report-card">
                <div class="report-head">
                  <div class="report-target">
                    <AppIcon name="flag" :size="15" />
                    <strong>{{ row.target_label }}</strong>
                  </div>
                  <span
                    class="status-badge"
                    :class="reportStatusMap[row.status]?.badge"
                  >
                    {{ reportStatusMap[row.status]?.text || '未知' }}
                  </span>
                </div>
                <p class="report-reason">{{ row.reason }}</p>
                <div class="report-foot">
                  <span>处理结果：{{ row.handle_note || '暂无说明' }}</span>
                  <span>{{ formatTime(row.created_at) }}</span>
                </div>
              </article>
            </div>
          </div>
        </el-tab-pane>

        <el-tab-pane v-if="!auth.isAdmin" name="apply">
          <template #label>
            <span class="tab-label">
              <AppIcon name="shield" :size="15" />
              管理员申请
            </span>
          </template>

          <div v-loading="appLoading" class="panel-body apply-panel">
            <div
              v-if="latestApplication && latestApplication.status === 0"
              class="notice notice-warn"
            >
              <AppIcon name="clock" :size="18" />
              <div>
                <strong>申请待超级管理员审批</strong>
                <span>提交时间：{{ formatTime(latestApplication.created_at) }}</span>
              </div>
            </div>
            <div
              v-else-if="latestApplication && latestApplication.status === 2"
              class="notice notice-danger"
            >
              <AppIcon name="shieldAlert" :size="18" />
              <div>
                <strong>上次申请被驳回</strong>
                <span>{{ latestApplication.review_note || '未填写驳回说明' }}</span>
              </div>
            </div>

            <div class="apply-intro">
              <h3>成为平台管理员</h3>
              <p>
                协助审核商品、处理举报，一起维护清爽的校园闲置集市。申请理由至少 10 个字。
              </p>
            </div>

            <el-input
              v-model="applyReason"
              type="textarea"
              :rows="4"
              maxlength="500"
              show-word-limit
              placeholder="请说明申请理由（至少 10 个字），例如：希望协助审核商品和处理举报"
            />
            <div class="apply-actions">
              <el-button
                type="primary"
                size="large"
                :loading="applying"
                :disabled="latestApplication?.status === 0"
                @click="submitApplication"
              >
                {{ latestApplication?.status === 0 ? '申请待审批' : '提交申请' }}
              </el-button>
            </div>

            <div v-if="myApplications.length" class="history-list">
              <h4>申请记录</h4>
              <article
                v-for="row in myApplications"
                :key="row.id"
                class="history-item"
              >
                <div class="history-head">
                  <span
                    class="status-badge"
                    :class="applicationStatusMap[row.status]?.badge"
                  >
                    {{ applicationStatusMap[row.status]?.text || '未知' }}
                  </span>
                  <span class="history-time">{{ formatTime(row.created_at) }}</span>
                </div>
                <p class="history-reason">{{ row.reason }}</p>
                <div v-if="row.review_note" class="history-note">
                  审批备注：{{ row.review_note }}
                </div>
              </article>
            </div>
          </div>
        </el-tab-pane>
      </el-tabs>
    </section>

    <el-dialog v-model="editVisible" title="编辑资料" width="480px" align-center>
      <el-form label-position="top" class="dialog-form">
        <el-form-item label="昵称">
          <el-input
            v-model="editNickname"
            maxlength="50"
            placeholder="留空则显示学号"
          />
        </el-form-item>
        <el-form-item label="手机号">
          <el-input v-model="editPhone" maxlength="20" placeholder="选填" />
        </el-form-item>
        <el-divider content-position="left">修改密码（可选）</el-divider>
        <el-form-item label="原密码">
          <el-input v-model="editOldPassword" type="password" show-password />
        </el-form-item>
        <el-form-item label="新密码">
          <el-input
            v-model="editNewPassword"
            type="password"
            show-password
            placeholder="至少 6 位"
          />
        </el-form-item>
        <el-form-item label="确认新密码">
          <el-input v-model="editConfirmPassword" type="password" show-password />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="editVisible = false">取消</el-button>
        <el-button type="primary" :loading="savingProfile" @click="saveProfile">
          保存
        </el-button>
      </template>
    </el-dialog>

    <el-dialog
      v-model="meetingVisible"
      :title="meetingReadOnly ? '约见信息' : '设置约见信息'"
      width="500px"
      align-center
    >
      <el-form label-position="top" class="dialog-form">
        <el-form-item label="对方联系方式">
          <span class="contact-value">
            {{ meetingCounterpartContact || '对方未填写联系方式' }}
          </span>
        </el-form-item>
        <el-form-item label="见面时间">
          <el-date-picker
            v-model="meetingForm.meeting_time"
            type="datetime"
            format="YYYY-MM-DD HH:mm"
            value-format="YYYY-MM-DD HH:mm:ss"
            placeholder="选择见面时间"
            :disabled="meetingReadOnly"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="见面地点">
          <el-input
            v-model="meetingForm.meeting_place"
            maxlength="255"
            :disabled="meetingReadOnly"
            placeholder="例如：图书馆东门"
          />
        </el-form-item>
        <el-form-item label="备注">
          <el-input
            v-model="meetingForm.contact_note"
            type="textarea"
            :rows="3"
            maxlength="255"
            show-word-limit
            :disabled="meetingReadOnly"
            placeholder="例如：到了打电话，请当面验货"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="meetingVisible = false">关闭</el-button>
        <el-button
          v-if="!meetingReadOnly"
          type="primary"
          :loading="savingMeeting"
          @click="saveMeeting"
        >
          保存
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'

import http from '@/api/http'
import AppIcon from '@/components/AppIcon.vue'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const activeTab = ref('items')
const loading = ref(false)
const myItems = ref([])
const favLoading = ref(false)
const favorites = ref([])
const orderLoading = ref(false)
const orders = ref([])
const meetingVisible = ref(false)
const meetingReadOnly = ref(false)
const savingMeeting = ref(false)
const meetingOrderId = ref(null)
const meetingCounterpartContact = ref('')
const meetingForm = ref({
  meeting_time: null,
  meeting_place: '',
  contact_note: '',
})
const reportLoading = ref(false)
const myReports = ref([])

const avatarChar = computed(() => (auth.displayName || '同').slice(0, 1))

const roleText = computed(() =>
  auth.isSuperAdmin ? '超级管理员' : auth.isAdmin ? '平台管理员' : '普通学生',
)

const roleClass = computed(() =>
  auth.isSuperAdmin ? 'danger' : auth.isAdmin ? 'warn' : 'ok',
)

const roleIcon = computed(() => (auth.isAdmin ? 'shield' : 'user'))

const reportStatusMap = {
  0: { text: '待处理', badge: 'warn' },
  1: { text: '已处理', badge: 'ok' },
  2: { text: '已驳回', badge: 'info' },
}

const appLoading = ref(false)
const applying = ref(false)
const applyReason = ref('')
const myApplications = ref([])

const applicationStatusMap = {
  0: { text: '待审批', badge: 'warn' },
  1: { text: '已通过', badge: 'ok' },
  2: { text: '已驳回', badge: 'danger' },
}

const latestApplication = computed(() => myApplications.value[0] || null)

const editVisible = ref(false)
const editNickname = ref('')
const editPhone = ref('')
const editOldPassword = ref('')
const editNewPassword = ref('')
const editConfirmPassword = ref('')
const savingProfile = ref(false)

function openProfileEdit() {
  editNickname.value = auth.user?.nickname || ''
  editPhone.value = auth.user?.phone || ''
  editOldPassword.value = ''
  editNewPassword.value = ''
  editConfirmPassword.value = ''
  editVisible.value = true
}

async function saveProfile() {
  if (editNewPassword.value) {
    if (!editOldPassword.value) {
      ElMessage.warning('修改密码请填写原密码')
      return
    }
    if (editNewPassword.value.length < 6) {
      ElMessage.warning('新密码至少 6 位')
      return
    }
    if (editNewPassword.value !== editConfirmPassword.value) {
      ElMessage.warning('两次输入的新密码不一致')
      return
    }
  }

  savingProfile.value = true
  try {
    const payload = {
      nickname: editNickname.value.trim() || null,
      phone: editPhone.value || null,
    }
    if (editNewPassword.value) {
      payload.old_password = editOldPassword.value
      payload.new_password = editNewPassword.value
    }
    await auth.updateProfile(payload)
    ElMessage.success(editNewPassword.value ? '资料与密码已更新' : '资料已更新')
    editVisible.value = false
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '保存失败')
  } finally {
    savingProfile.value = false
  }
}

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

const typeMeta = {
  1: { text: '出售', key: 'sell' },
  2: { text: '求购', key: 'buy' },
  3: { text: '交换', key: 'swap' },
}

function typeText(type) {
  return typeMeta[type]?.text || '闲置'
}

function typeKey(type) {
  return typeMeta[type]?.key || 'sell'
}

const orderStatusMap = {
  0: { text: '待确认', badge: 'warn' },
  1: { text: '交易中', badge: 'primary' },
  2: { text: '已完成', badge: 'ok' },
  3: { text: '已取消', badge: 'info' },
}

function isSeller(row) {
  return row.seller_id === auth.user?.id
}

const statusMap = {
  0: { text: '待审核', badge: 'warn' },
  1: { text: '展示中', badge: 'ok' },
  2: { text: '已驳回', badge: 'danger' },
  3: { text: '已下架', badge: 'info' },
}

async function loadMyItems() {
  loading.value = true
  try {
    const { data } = await http.get('/items/my', { params: { page: 1, size: 50 } })
    myItems.value = data.data.list
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '加载发布记录失败')
  } finally {
    loading.value = false
  }
}

async function offShelf(row) {
  try {
    await ElMessageBox.confirm(`确定下架「${row.title}」吗？`, '提示', {
      type: 'warning',
    })
    await http.delete(`/items/${row.id}`)
    ElMessage.success('已下架')
    loadMyItems()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error(error.response?.data?.detail || '下架失败')
    }
  }
}

async function loadFavorites() {
  favLoading.value = true
  try {
    const { data } = await http.get('/favorites/my', {
      params: { page: 1, size: 50 },
    })
    favorites.value = data.data.list
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '加载收藏失败')
  } finally {
    favLoading.value = false
  }
}

async function removeFavorite(row) {
  try {
    await http.delete(`/items/${row.id}/favorite`)
    ElMessage.success('已取消收藏')
    loadFavorites()
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '取消收藏失败')
  }
}

async function loadOrders() {
  orderLoading.value = true
  try {
    const { data } = await http.get('/orders/my', { params: { page: 1, size: 50 } })
    orders.value = data.data.list
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '加载订单失败')
  } finally {
    orderLoading.value = false
  }
}

async function updateOrder(row, targetStatus) {
  const labels = { 1: '确认交易', 2: '完成交易', 3: '取消订单' }
  try {
    await ElMessageBox.confirm(`确定${labels[targetStatus]}吗？`, '订单操作', {
      type: 'warning',
    })
    await http.put(`/orders/${row.id}/status`, { status: targetStatus })
    ElMessage.success(`${labels[targetStatus]}成功`)
    loadOrders()
  } catch (error) {
    if (error !== 'cancel' && error !== 'close') {
      ElMessage.error(error.response?.data?.detail || '操作失败')
    }
  }
}

function openMeeting(row) {
  meetingOrderId.value = row.id
  meetingReadOnly.value = !(row.status === 0 || row.status === 1)
  meetingCounterpartContact.value = isSeller(row)
    ? row.buyer_phone || ''
    : row.item_contact_info || row.seller_phone || ''
  meetingForm.value = {
    meeting_time: row.meeting_time
      ? String(row.meeting_time).replace('T', ' ').slice(0, 19)
      : null,
    meeting_place: row.meeting_place || '',
    contact_note: row.contact_note || '',
  }
  meetingVisible.value = true
}

async function saveMeeting() {
  savingMeeting.value = true
  try {
    await http.put(`/orders/${meetingOrderId.value}/meeting`, {
      meeting_time: meetingForm.value.meeting_time || null,
      meeting_place: meetingForm.value.meeting_place.trim() || null,
      contact_note: meetingForm.value.contact_note.trim() || null,
    })
    ElMessage.success('约见信息已保存')
    meetingVisible.value = false
    loadOrders()
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '保存约见信息失败')
  } finally {
    savingMeeting.value = false
  }
}

async function loadMyReports() {
  reportLoading.value = true
  try {
    const { data } = await http.get('/reports/my', {
      params: { page: 1, size: 50 },
    })
    myReports.value = data.data.list
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '加载举报记录失败')
  } finally {
    reportLoading.value = false
  }
}

async function loadMyApplications() {
  appLoading.value = true
  try {
    const { data } = await http.get('/admin-applications/my', {
      params: { page: 1, size: 20 },
    })
    myApplications.value = data.data.list
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '加载管理员申请失败')
  } finally {
    appLoading.value = false
  }
}

async function submitApplication() {
  const reason = applyReason.value.trim()
  if (reason.length < 10) {
    ElMessage.warning('申请理由至少 10 个字')
    return
  }
  applying.value = true
  try {
    await http.post('/admin-applications', { reason })
    ElMessage.success('申请已提交，请等待超级管理员审批')
    applyReason.value = ''
    loadMyApplications()
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '提交申请失败')
  } finally {
    applying.value = false
  }
}

onMounted(() => {
  loadMyItems()
  loadFavorites()
  loadOrders()
  loadMyReports()
  loadMyApplications()
})
</script>

<style scoped>
.profile-hero {
  margin-bottom: 20px;
  padding: 26px 28px;
  border-radius: 26px;
  background:
    radial-gradient(520px 220px at 100% 0%, rgba(242, 177, 60, 0.16), transparent 66%),
    linear-gradient(135deg, #ffffff 0%, #f4fbf7 62%, #fdf8ec 100%);
}

.profile-main {
  display: flex;
  align-items: center;
  gap: 16px;
  flex-wrap: wrap;
}

.profile-avatar {
  width: 64px;
  height: 64px;
  flex: none;
  display: grid;
  place-items: center;
  border-radius: 20px;
  background: linear-gradient(135deg, #17aa83, #0b7d5f);
  color: #fff;
  font-size: 26px;
  font-weight: 800;
  box-shadow: 0 12px 26px rgba(15, 155, 118, 0.26);
}

.profile-identity {
  flex: 1;
  min-width: 180px;
}

.profile-name-row {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}

.profile-name-row h1 {
  margin: 0;
  font-size: 24px;
  font-weight: 800;
  letter-spacing: -0.4px;
  color: var(--cm-text);
}

.role-badge {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 5px 10px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 700;
  line-height: 1;
}

.role-badge.warn {
  background: var(--cm-accent-soft);
  color: var(--cm-accent-strong);
}

.role-badge.danger {
  background: #ffedea;
  color: #c44632;
}

.role-badge.ok {
  background: var(--cm-primary-soft);
  color: var(--cm-primary-strong);
}

.profile-sub {
  display: flex;
  flex-wrap: wrap;
  gap: 6px 16px;
  margin-top: 8px;
  color: var(--cm-muted);
  font-size: 12.5px;
}

.profile-sub span {
  display: inline-flex;
  align-items: center;
  gap: 5px;
}

.edit-profile-btn {
  height: 42px;
  border-radius: 12px;
  flex: none;
}

.profile-stats {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 10px;
  margin-top: 22px;
  padding-top: 18px;
  border-top: 1px dashed var(--cm-border);
}

.stat-tile {
  display: flex;
  align-items: baseline;
  gap: 7px;
  padding: 11px 14px;
  border-radius: 14px;
  border: 1px solid var(--cm-border);
  background: rgba(255, 255, 255, 0.78);
}

.stat-tile strong {
  font-size: 22px;
  font-weight: 800;
  color: var(--cm-text);
  letter-spacing: -0.4px;
}

.stat-tile span {
  color: var(--cm-muted);
  font-size: 12.5px;
}

.profile-tabs {
  padding: 18px 22px 24px;
  border-radius: 24px;
}

.profile-tabs :deep(.el-tabs__header) {
  margin-bottom: 18px;
}

.tab-label {
  display: inline-flex;
  align-items: center;
  gap: 6px;
}

.tab-label em {
  padding: 1px 7px;
  border-radius: 999px;
  background: var(--cm-primary-soft);
  color: var(--cm-primary-strong);
  font-style: normal;
  font-size: 11px;
  font-weight: 700;
}

.panel-body {
  min-height: 170px;
}

.panel-body .empty-state {
  padding: 40px 16px;
}

.panel-body .empty-state .btn-primary,
.panel-body .empty-state .btn-ghost {
  margin-top: 8px;
  height: 38px;
  padding: 0 16px;
  font-size: 13px;
}

.item-list,
.order-list,
.report-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.item-row {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 12px;
  border: 1px solid var(--cm-border);
  border-radius: 18px;
  background: #fff;
  transition:
    border-color 0.2s ease,
    box-shadow 0.2s ease;
}

.item-row:hover {
  border-color: var(--cm-border-strong);
  box-shadow: var(--cm-shadow-sm);
}

.row-cover {
  width: 78px;
  height: 78px;
  flex: none;
  display: grid;
  place-items: center;
  overflow: hidden;
  border-radius: 14px;
  background: var(--cm-primary-softer);
}

.row-cover img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}

.row-cover img.fallback-logo {
  width: 40px;
  height: 40px;
  object-fit: contain;
}

.row-main {
  flex: 1;
  min-width: 0;
}

.row-title-line {
  display: flex;
  align-items: center;
  gap: 9px;
  flex-wrap: wrap;
}

.row-title-line h3 {
  margin: 0;
  font-size: 14.5px;
  font-weight: 700;
  color: var(--cm-text);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  max-width: 100%;
}

.row-title-btn {
  max-width: 100%;
  padding: 0;
  border: 0;
  background: transparent;
  color: var(--cm-text);
  font-family: inherit;
  font-size: 14.5px;
  font-weight: 700;
  text-align: left;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  cursor: pointer;
  transition: color 0.2s ease;
}

.row-title-btn:hover {
  color: var(--cm-primary-strong);
}

.row-meta {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 7px 12px;
  margin-top: 7px;
}

.row-price {
  color: var(--cm-price);
  font-size: 15px;
  font-weight: 800;
}

.row-time {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  color: var(--cm-muted);
  font-size: 12px;
}

.reject-note {
  display: inline-block;
  margin: 7px 0 0;
  padding: 5px 9px;
  border-radius: 8px;
  background: #fff1ee;
  color: #b64632;
  font-size: 12px;
  line-height: 1.5;
}

.row-actions {
  display: flex;
  align-items: center;
  gap: 8px;
  flex: none;
}

.row-actions .el-button {
  margin-left: 0;
}

.order-card {
  display: flex;
  align-items: flex-start;
  gap: 14px;
  padding: 14px;
  border: 1px solid var(--cm-border);
  border-radius: 18px;
  background: #fff;
  transition:
    border-color 0.2s ease,
    box-shadow 0.2s ease;
}

.order-card:hover {
  border-color: var(--cm-border-strong);
  box-shadow: var(--cm-shadow-sm);
}

.order-cover {
  width: 86px;
  height: 86px;
  flex: none;
  display: grid;
  place-items: center;
  overflow: hidden;
  border-radius: 14px;
  background: var(--cm-primary-softer);
}

.order-cover img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}

.order-cover img.fallback-logo {
  width: 42px;
  height: 42px;
  object-fit: contain;
}

.order-main {
  flex: 1;
  min-width: 0;
}

.order-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  flex-wrap: wrap;
}

.order-badges {
  display: flex;
  align-items: center;
  gap: 6px;
  flex-wrap: wrap;
}

.role-tag {
  padding: 4px 9px;
  border-radius: 999px;
  font-size: 11.5px;
  font-weight: 700;
  line-height: 1;
}

.role-tag.seller {
  background: var(--cm-accent-soft);
  color: var(--cm-accent-strong);
}

.role-tag.buyer {
  background: var(--cm-primary-soft);
  color: var(--cm-primary-strong);
}

.order-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 10px 16px;
  margin-top: 11px;
}

.order-info small {
  display: block;
  color: var(--cm-muted);
  font-size: 11px;
}

.order-info strong {
  display: block;
  margin-top: 2px;
  color: var(--cm-text-2);
  font-size: 12.5px;
  font-weight: 600;
  word-break: break-word;
}

.meeting-line {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 6px;
  margin-top: 2px;
  color: var(--cm-text-2);
  font-size: 12.5px;
}

.muted-inline {
  color: var(--cm-muted);
}

.mini-link {
  padding: 0;
  border: 0;
  background: transparent;
  color: var(--cm-primary-strong);
  font-family: inherit;
  font-size: 12px;
  font-weight: 700;
  cursor: pointer;
}

.mini-link:hover {
  text-decoration: underline;
}

.order-note {
  display: flex;
  align-items: center;
  gap: 5px;
  margin-top: 9px;
  color: var(--cm-muted);
  font-size: 12px;
}

.order-actions {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  justify-content: center;
  gap: 8px;
  flex: none;
  align-self: stretch;
}

.order-actions .el-button {
  margin-left: 0;
  min-width: 82px;
}

.report-card {
  padding: 14px 16px;
  border: 1px solid var(--cm-border);
  border-radius: 18px;
  background: #fff;
}

.report-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
}

.report-target {
  display: flex;
  align-items: center;
  gap: 7px;
  min-width: 0;
  color: var(--cm-text);
}

.report-target strong {
  font-size: 13.5px;
  font-weight: 700;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.report-reason {
  margin: 9px 0;
  color: var(--cm-text-2);
  font-size: 13.5px;
  line-height: 1.65;
  word-break: break-word;
}

.report-foot {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
  color: var(--cm-muted);
  font-size: 12px;
}

.apply-panel {
  max-width: 720px;
}

.notice {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  padding: 12px 14px;
  margin-bottom: 14px;
  border-radius: 14px;
  font-size: 13px;
}

.notice strong {
  display: block;
  font-size: 13.5px;
  font-weight: 700;
}

.notice span {
  display: block;
  margin-top: 2px;
  font-size: 12.5px;
  opacity: 0.86;
}

.notice-warn {
  border: 1px solid #f2dcab;
  background: #fff8e8;
  color: #7a5410;
}

.notice-danger {
  border: 1px solid #f4cfc7;
  background: #fff1ee;
  color: #a1402e;
}

.apply-intro h3 {
  margin: 0 0 5px;
  font-size: 15px;
  font-weight: 800;
  color: var(--cm-text);
}

.apply-intro p {
  margin: 0 0 12px;
  color: var(--cm-muted);
  font-size: 13px;
  line-height: 1.65;
}

.apply-actions {
  display: flex;
  justify-content: flex-end;
  margin-top: 12px;
}

.apply-actions .el-button {
  height: 44px;
  border-radius: 12px;
}

.history-list {
  margin-top: 26px;
}

.history-list h4 {
  margin: 0 0 10px;
  color: var(--cm-muted);
  font-size: 12.5px;
  font-weight: 800;
  letter-spacing: 0.5px;
}

.history-item {
  padding: 12px 14px;
  margin-bottom: 10px;
  border: 1px solid var(--cm-border);
  border-radius: 14px;
  background: #fff;
}

.history-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
}

.history-time {
  color: var(--cm-muted);
  font-size: 12px;
}

.history-reason {
  margin: 8px 0 0;
  color: var(--cm-text-2);
  font-size: 13px;
  line-height: 1.6;
  white-space: pre-wrap;
  word-break: break-word;
}

.history-note {
  margin-top: 6px;
  color: var(--cm-muted);
  font-size: 12px;
}

.dialog-form :deep(.el-form-item) {
  margin-bottom: 14px;
}

.contact-value {
  font-weight: 600;
  color: var(--cm-text-2);
}

@media (max-width: 760px) {
  .profile-hero {
    padding: 20px 16px;
    border-radius: 22px;
  }

  .profile-stats {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .profile-tabs {
    padding: 14px 12px 18px;
    border-radius: 20px;
  }

  .item-row,
  .order-card {
    flex-wrap: wrap;
  }

  .row-actions {
    width: 100%;
    justify-content: flex-end;
  }

  .order-actions {
    width: 100%;
    flex-direction: row;
    justify-content: flex-end;
    align-self: auto;
  }

  .edit-profile-btn {
    width: 100%;
  }
}
</style>
