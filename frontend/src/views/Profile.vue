<template>
  <div class="page">
    <el-card shadow="never">
      <div class="profile-head">
        <div>
          <h2 class="panel-title" style="margin-bottom: 6px">个人中心</h2>
          <div class="muted">
            学号：{{ auth.user?.student_id || '-' }}
            <span v-if="auth.user?.nickname">· 昵称：{{ auth.user.nickname }}</span>
          </div>
        </div>
        <div class="profile-actions">
          <el-button size="small" @click="openProfileEdit">编辑资料</el-button>
          <el-tag
            :type="auth.isSuperAdmin ? 'danger' : auth.isAdmin ? 'warning' : 'info'"
          >
            {{
              auth.isSuperAdmin
                ? '超级管理员'
                : auth.isAdmin
                  ? '平台管理员'
                  : '普通学生'
            }}
          </el-tag>
        </div>
      </div>
    </el-card>

    <el-card shadow="never" style="margin-top: 16px">
      <el-tabs v-model="activeTab">
        <el-tab-pane label="我的发布" name="items">
          <el-table empty-text=" " v-loading="loading" :data="myItems" border>
            <el-table-column prop="id" label="ID" width="70" />
            <el-table-column prop="title" label="标题" />
            <el-table-column label="价格" width="110">
              <template #default="{ row }">
                {{ row.price !== null ? `¥ ${row.price}` : '面议' }}
              </template>
            </el-table-column>
            <el-table-column label="状态" width="100">
              <template #default="{ row }">
                <el-tag :type="statusMap[row.status]?.type || 'info'">
                  {{ statusMap[row.status]?.text || '未知' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="reject_reason" label="驳回原因" width="180" />
            <el-table-column label="操作" width="170">
              <template #default="{ row }">
                <template v-if="row.status !== 3">
                  <el-button
                    size="small"
                    type="primary"
                    @click="$router.push(`/items/${row.id}/edit`)"
                  >
                    编辑
                  </el-button>
                  <el-button size="small" @click="offShelf(row)">下架</el-button>
                </template>
              </template>
            </el-table-column>
          </el-table>
          <el-empty
            v-if="!loading && !myItems.length"
            description="暂无发布记录"
            :image-size="80"
          />
        </el-tab-pane>

        <el-tab-pane label="我的收藏" name="favorites">
          <el-table empty-text=" " v-loading="favLoading" :data="favorites" border>
            <el-table-column prop="id" label="ID" width="70" />
            <el-table-column label="标题">
              <template #default="{ row }">
                <el-link type="primary" @click="$router.push(`/items/${row.id}`)">
                  {{ row.title }}
                </el-link>
              </template>
            </el-table-column>
            <el-table-column label="价格" width="110">
              <template #default="{ row }">
                {{ row.price !== null ? `¥ ${row.price}` : '面议' }}
              </template>
            </el-table-column>
            <el-table-column label="状态" width="100">
              <template #default="{ row }">
                <el-tag :type="statusMap[row.status]?.type || 'info'">
                  {{ statusMap[row.status]?.text || '未知' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="120">
              <template #default="{ row }">
                <el-button size="small" @click="removeFavorite(row)">
                  取消收藏
                </el-button>
              </template>
            </el-table-column>
          </el-table>
          <el-empty
            v-if="!favLoading && !favorites.length"
            description="暂无收藏"
            :image-size="80"
          />
        </el-tab-pane>

        <el-tab-pane label="我的订单" name="orders">
          <el-table empty-text=" " v-loading="orderLoading" :data="orders" border>
            <el-table-column label="商品">
              <template #default="{ row }">
                <el-link type="primary" @click="$router.push(`/items/${row.item_id}`)">
                  {{ row.item_title }}
                </el-link>
              </template>
            </el-table-column>
            <el-table-column label="我的身份" width="90">
              <template #default="{ row }">
                {{ isSeller(row) ? '卖家' : '买家' }}
              </template>
            </el-table-column>
            <el-table-column label="对方" width="170">
              <template #default="{ row }">
                <div>
                  {{
                    isSeller(row)
                      ? row.buyer_display_name || row.buyer_student_id
                      : row.seller_display_name || row.seller_student_id
                  }}
                </div>
                <div class="muted">
                  {{
                    isSeller(row)
                      ? `买家手机号：${row.buyer_phone || '未填写'}`
                      : `卖家联系方式：${row.item_contact_info || row.seller_phone || '未填写'}`
                  }}
                </div>
              </template>
            </el-table-column>
            <el-table-column label="约见信息" width="190">
              <template #default="{ row }">
                <div v-if="row.meeting_time || row.meeting_place">
                  <div>{{ row.meeting_time ? formatTime(row.meeting_time) : '时间待定' }}</div>
                  <div class="muted">{{ row.meeting_place || '地点待定' }}</div>
                </div>
                <span v-else class="muted">未约定</span>
                <el-button link type="primary" size="small" @click="openMeeting(row)">
                  {{ row.status === 0 || row.status === 1 ? '设置' : '查看' }}
                </el-button>
              </template>
            </el-table-column>
            <el-table-column label="状态" width="100">
              <template #default="{ row }">
                <el-tag :type="orderStatusMap[row.status]?.type || 'info'">
                  {{ orderStatusMap[row.status]?.text || '未知' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="创建时间" width="170">
              <template #default="{ row }">
                {{ row.created_at?.replace('T', ' ').slice(0, 16) }}
              </template>
            </el-table-column>
            <el-table-column label="操作" width="220">
              <template #default="{ row }">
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
                  <el-button size="small" type="success" @click="updateOrder(row, 2)">
                    完成交易
                  </el-button>
                  <el-button size="small" @click="updateOrder(row, 3)">
                    取消订单
                  </el-button>
                </template>
                <span v-else class="muted">—</span>
              </template>
            </el-table-column>
          </el-table>
          <el-empty
            v-if="!orderLoading && !orders.length"
            description="暂无订单"
            :image-size="80"
          />
        </el-tab-pane>

        <el-tab-pane label="我的举报" name="reports">
          <el-table empty-text=" " v-loading="reportLoading" :data="myReports" border>
            <el-table-column prop="target_label" label="举报对象" width="220" />
            <el-table-column prop="reason" label="举报原因" />
            <el-table-column label="状态" width="110">
              <template #default="{ row }">
                <el-tag :type="reportStatusMap[row.status]?.type || 'info'">
                  {{ reportStatusMap[row.status]?.text || '未知' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="handle_note" label="处理结果" width="180" />
            <el-table-column label="提交时间" width="170">
              <template #default="{ row }">
                {{ row.created_at?.replace('T', ' ').slice(0, 16) }}
              </template>
            </el-table-column>
          </el-table>
          <el-empty
            v-if="!reportLoading && !myReports.length"
            description="暂无举报记录"
            :image-size="80"
          />
        </el-tab-pane>

        <el-tab-pane v-if="!auth.isAdmin" label="管理员申请" name="apply">
          <el-alert
            v-if="latestApplication && latestApplication.status === 0"
            type="warning"
            :closable="false"
            title="申请待超级管理员审批"
            :description="`提交时间：${formatTime(latestApplication.created_at)}`"
            style="margin-bottom: 12px"
          />
          <el-alert
            v-else-if="latestApplication && latestApplication.status === 2"
            type="error"
            :closable="false"
            title="上次申请被驳回"
            :description="latestApplication.review_note || '未填写驳回说明'"
            style="margin-bottom: 12px"
          />

          <el-input
            v-model="applyReason"
            type="textarea"
            :rows="3"
            maxlength="500"
            show-word-limit
            placeholder="请说明申请理由（至少 10 个字），例如：希望协助审核商品和处理举报"
          />
          <el-button
            type="primary"
            :loading="applying"
            :disabled="latestApplication?.status === 0"
            style="margin-top: 12px"
            @click="submitApplication"
          >
            {{ latestApplication?.status === 0 ? '申请待审批' : '提交申请' }}
          </el-button>

          <el-table
            v-if="myApplications.length"
            :data="myApplications"
            border
            style="margin-top: 16px"
          >
            <el-table-column prop="id" label="ID" width="70" />
            <el-table-column prop="reason" label="申请理由" />
            <el-table-column label="状态" width="110">
              <template #default="{ row }">
                <el-tag :type="applicationStatusMap[row.status]?.type || 'info'">
                  {{ applicationStatusMap[row.status]?.text || '未知' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="review_note" label="审批备注" width="180" />
            <el-table-column label="提交时间" width="170">
              <template #default="{ row }">
                {{ formatTime(row.created_at) }}
              </template>
            </el-table-column>
          </el-table>
        </el-tab-pane>
      </el-tabs>
    </el-card>

    <el-dialog v-model="editVisible" title="编辑资料" width="460px">
      <el-form label-width="90px">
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
      width="480px"
    >
      <el-form label-width="100px">
        <el-form-item label="对方联系方式">
          <span>{{ meetingCounterpartContact || '对方未填写联系方式' }}</span>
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

const reportStatusMap = {
  0: { text: '待处理', type: 'warning' },
  1: { text: '已处理', type: 'success' },
  2: { text: '已驳回', type: 'info' },
}

const appLoading = ref(false)
const applying = ref(false)
const applyReason = ref('')
const myApplications = ref([])

const applicationStatusMap = {
  0: { text: '待审批', type: 'warning' },
  1: { text: '已通过', type: 'success' },
  2: { text: '已驳回', type: 'danger' },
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
  return value.replace('T', ' ').slice(0, 16)
}

const orderStatusMap = {
  0: { text: '待确认', type: 'warning' },
  1: { text: '交易中', type: 'primary' },
  2: { text: '已完成', type: 'success' },
  3: { text: '已取消', type: 'info' },
}

function isSeller(row) {
  return row.seller_id === auth.user?.id
}

const statusMap = {
  0: { text: '待审核', type: 'warning' },
  1: { text: '展示中', type: 'success' },
  2: { text: '已驳回', type: 'danger' },
  3: { text: '已下架', type: 'info' },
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
    meeting_time: row.meeting_time ? row.meeting_time.replace('T', ' ').slice(0, 19) : null,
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
.profile-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.profile-actions {
  display: flex;
  align-items: center;
  gap: 12px;
}
</style>
