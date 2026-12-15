<template>
  <div class="page admin-page">
    <div class="page-heading admin-heading">
      <div>
        <span class="eyebrow">
          <AppIcon name="shield" :size="14" />
          管理后台
        </span>
        <h1>运营管理台</h1>
        <p>审核商品、管理用户、处理举报与管理员申请，维护清爽的校园集市。</p>
      </div>
      <span class="admin-tag">
        <AppIcon name="shield" :size="14" />
        {{ auth.isSuperAdmin ? '超级管理员' : '平台管理员' }}
      </span>
    </div>

    <div class="stat-grid fade-up">
      <div class="stat-card">
        <span class="stat-icon primary">
          <AppIcon name="clipboard" :size="20" />
        </span>
        <div>
          <strong>{{ pendingItems.length }}</strong>
          <span>待审核商品</span>
        </div>
      </div>
      <div class="stat-card">
        <span class="stat-icon blue">
          <AppIcon name="users" :size="20" />
        </span>
        <div>
          <strong>{{ users.length }}</strong>
          <span>用户总数</span>
        </div>
      </div>
      <div class="stat-card">
        <span class="stat-icon amber">
          <AppIcon name="flag" :size="20" />
        </span>
        <div>
          <strong>{{ reports.length }}</strong>
          <span>举报工单</span>
        </div>
      </div>
      <div v-if="auth.isSuperAdmin" class="stat-card">
        <span class="stat-icon violet">
          <AppIcon name="shield" :size="20" />
        </span>
        <div>
          <strong>{{ applications.length }}</strong>
          <span>管理员申请</span>
        </div>
      </div>
    </div>

    <section class="admin-card cm-card fade-up">
      <el-tabs v-model="activeTab">
        <el-tab-pane name="audit">
          <template #label>
            <span class="tab-label">
              <AppIcon name="clipboard" :size="15" />
              商品审核
              <em v-if="pendingItems.length">{{ pendingItems.length }}</em>
            </span>
          </template>

          <div v-loading="loading" class="panel-body">
            <el-table v-if="pendingItems.length" :data="pendingItems" border>
              <el-table-column label="商品" min-width="260">
                <template #default="{ row }">
                  <div class="item-cell">
                    <div class="table-cover">
                      <img v-if="row.cover_url" :src="row.cover_url" :alt="row.title" />
                      <img v-else src="/profile.png" alt="" class="fallback-logo" />
                    </div>
                    <div class="item-cell-main">
                      <button
                        type="button"
                        class="title-link"
                        @click="$router.push({ name: 'item-detail', params: { id: row.id }, query: { preview: '1' } })"
                      >
                        {{ row.title }}
                      </button>
                      <div class="item-cell-meta">
                        <span class="type-badge" :class="typeKey(row.type)">
                          {{ typeText(row.type) }}
                        </span>
                        <span>{{ row.publisher_display_name || '#' + row.user_id }}</span>
                        <span>{{ formatTime(row.created_at) }}</span>
                      </div>
                    </div>
                  </div>
                </template>
              </el-table-column>
              <el-table-column label="价格" width="110">
                <template #default="{ row }">
                  <span class="price-text">
                    {{ row.price !== null ? `¥ ${formatPrice(row.price)}` : '面议' }}
                  </span>
                </template>
              </el-table-column>
              <el-table-column label="操作" width="220">
                <template #default="{ row }">
                  <div class="table-actions">
                    <el-button
                      size="small"
                      @click="$router.push({ name: 'item-detail', params: { id: row.id }, query: { preview: '1' } })"
                    >
                      查看
                    </el-button>
                    <el-button size="small" type="primary" @click="audit(row, 1)">
                      通过
                    </el-button>
                    <el-button size="small" type="danger" @click="audit(row, 2)">
                      驳回
                    </el-button>
                  </div>
                </template>
              </el-table-column>
            </el-table>
            <div v-else-if="!loading" class="empty-state">
              <img src="/profile.png" alt="" />
              <h3>暂无待审核商品</h3>
              <p>新发布的商品会第一时间出现在这里</p>
            </div>
          </div>
        </el-tab-pane>

        <el-tab-pane name="users">
          <template #label>
            <span class="tab-label">
              <AppIcon name="users" :size="15" />
              用户管理
            </span>
          </template>

          <div class="filter-bar">
            <el-input
              v-model="userKeyword"
              placeholder="按学号搜索用户"
              clearable
              class="filter-input"
              @keyup.enter="loadUsers"
            >
              <template #prefix>
                <AppIcon name="search" :size="16" />
              </template>
            </el-input>
            <el-button type="primary" @click="loadUsers">搜索</el-button>
          </div>

          <div v-loading="userLoading" class="panel-body">
            <el-table v-if="users.length" :data="users" border>
              <el-table-column prop="student_id" label="学号" width="130" />
              <el-table-column label="昵称" width="130">
                <template #default="{ row }">{{ row.nickname || '—' }}</template>
              </el-table-column>
              <el-table-column label="手机号" min-width="140">
                <template #default="{ row }">{{ row.phone || '—' }}</template>
              </el-table-column>
              <el-table-column label="角色" width="120">
                <template #default="{ row }">
                  <span class="status-badge" :class="roleMap[row.role]?.badge || 'info'">
                    {{ roleMap[row.role]?.text || '未知' }}
                  </span>
                </template>
              </el-table-column>
              <el-table-column label="状态" width="100">
                <template #default="{ row }">
                  <span class="status-badge" :class="row.status === 1 ? 'ok' : 'danger'">
                    {{ row.status === 1 ? '正常' : '已封禁' }}
                  </span>
                </template>
              </el-table-column>
              <el-table-column label="注册时间" width="160">
                <template #default="{ row }">{{ formatTime(row.created_at) }}</template>
              </el-table-column>
              <el-table-column label="操作" width="160">
                <template #default="{ row }">
                  <div class="table-actions">
                    <template v-if="row.role === 0">
                      <el-button
                        size="small"
                        :type="row.status === 1 ? 'danger' : 'primary'"
                        @click="toggleUserStatus(row)"
                      >
                        {{ row.status === 1 ? '封禁' : '解封' }}
                      </el-button>
                    </template>
                    <template v-else-if="row.role === 1">
                      <el-button
                        v-if="auth.isSuperAdmin"
                        size="small"
                        type="danger"
                        @click="revokeAdmin(row)"
                      >
                        撤销管理员
                      </el-button>
                      <span v-else class="muted">管理员账号</span>
                    </template>
                    <span v-else class="muted">超级管理员</span>
                  </div>
                </template>
              </el-table-column>
            </el-table>
            <div v-else-if="!userLoading" class="empty-state">
              <img src="/profile.png" alt="" />
              <h3>暂无用户</h3>
              <p>可以尝试更换搜索关键词</p>
            </div>
          </div>
        </el-tab-pane>

        <el-tab-pane v-if="auth.isSuperAdmin" name="applications">
          <template #label>
            <span class="tab-label">
              <AppIcon name="shield" :size="15" />
              管理员申请
              <em v-if="applications.length">{{ applications.length }}</em>
            </span>
          </template>

          <div class="filter-bar">
            <el-select
              v-model="applicationStatus"
              placeholder="全部状态"
              clearable
              class="filter-select"
              @change="loadApplications"
            >
              <el-option label="待审批" :value="0" />
              <el-option label="已通过" :value="1" />
              <el-option label="已驳回" :value="2" />
            </el-select>
          </div>

          <div v-loading="applicationLoading" class="panel-body">
            <el-table v-if="applications.length" :data="applications" border>
              <el-table-column label="申请人" width="140">
                <template #default="{ row }">
                  <strong class="text-strong">
                    {{ row.applicant_display_name || row.applicant_student_id }}
                  </strong>
                </template>
              </el-table-column>
              <el-table-column prop="reason" label="申请理由" min-width="240" />
              <el-table-column label="状态" width="120">
                <template #default="{ row }">
                  <span
                    class="status-badge"
                    :class="applicationStatusMap[row.status]?.badge || 'info'"
                  >
                    {{ applicationStatusMap[row.status]?.text || '未知' }}
                  </span>
                </template>
              </el-table-column>
              <el-table-column label="审批备注" width="170">
                <template #default="{ row }">{{ row.review_note || '—' }}</template>
              </el-table-column>
              <el-table-column label="提交时间" width="160">
                <template #default="{ row }">{{ formatTime(row.created_at) }}</template>
              </el-table-column>
              <el-table-column label="操作" width="150">
                <template #default="{ row }">
                  <div class="table-actions">
                    <template v-if="row.status === 0">
                      <el-button
                        size="small"
                        type="primary"
                        @click="reviewApplication(row, 1)"
                      >
                        通过
                      </el-button>
                      <el-button
                        size="small"
                        type="danger"
                        @click="reviewApplication(row, 2)"
                      >
                        驳回
                      </el-button>
                    </template>
                    <span v-else class="muted">—</span>
                  </div>
                </template>
              </el-table-column>
            </el-table>
            <div v-else-if="!applicationLoading" class="empty-state">
              <img src="/profile.png" alt="" />
              <h3>暂无管理员申请</h3>
              <p>同学提交的申请会汇总在这里</p>
            </div>
          </div>
        </el-tab-pane>

        <el-tab-pane name="reports">
          <template #label>
            <span class="tab-label">
              <AppIcon name="flag" :size="15" />
              举报工单
              <em v-if="reports.length">{{ reports.length }}</em>
            </span>
          </template>

          <div class="filter-bar">
            <el-select
              v-model="reportStatus"
              placeholder="全部状态"
              clearable
              class="filter-select"
              @change="loadReports"
            >
              <el-option label="待处理" :value="0" />
              <el-option label="已处理 / 属实" :value="1" />
              <el-option label="已驳回 / 不属实" :value="2" />
            </el-select>
          </div>

          <div v-loading="reportLoading" class="panel-body">
            <el-table v-if="reports.length" :data="reports" border>
              <el-table-column label="举报人" width="130">
                <template #default="{ row }">
                  {{ row.reporter_display_name || row.reporter_student_id }}
                </template>
              </el-table-column>
              <el-table-column prop="target_label" label="举报对象" width="200" />
              <el-table-column prop="reason" label="举报原因" min-width="220" />
              <el-table-column label="状态" width="140">
                <template #default="{ row }">
                  <span
                    class="status-badge"
                    :class="reportStatusMap[row.status]?.badge || 'info'"
                  >
                    {{ reportStatusMap[row.status]?.text || '未知' }}
                  </span>
                </template>
              </el-table-column>
              <el-table-column label="处理备注" width="180">
                <template #default="{ row }">{{ row.handle_note || '—' }}</template>
              </el-table-column>
              <el-table-column label="操作" width="160">
                <template #default="{ row }">
                  <div class="table-actions">
                    <template v-if="row.status === 0">
                      <el-button size="small" type="primary" @click="handle(row, 1)">
                        属实
                      </el-button>
                      <el-button size="small" type="danger" @click="handle(row, 2)">
                        不属实
                      </el-button>
                    </template>
                    <span v-else class="muted">—</span>
                  </div>
                </template>
              </el-table-column>
            </el-table>
            <div v-else-if="!reportLoading" class="empty-state">
              <img src="/profile.png" alt="" />
              <h3>暂无举报工单</h3>
              <p>所有举报都已处理完毕或暂无新的举报</p>
            </div>
          </div>
        </el-tab-pane>
      </el-tabs>
    </section>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'

import http from '@/api/http'
import AppIcon from '@/components/AppIcon.vue'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const activeTab = ref('audit')
const loading = ref(false)
const pendingItems = ref([])
const reports = ref([])
const reportLoading = ref(false)
const reportStatus = ref(null)
const userLoading = ref(false)
const userKeyword = ref('')
const users = ref([])
const applicationLoading = ref(false)
const applicationStatus = ref(null)
const applications = ref([])

const applicationStatusMap = {
  0: { text: '待审批', badge: 'warn' },
  1: { text: '已通过', badge: 'ok' },
  2: { text: '已驳回', badge: 'danger' },
}

const roleMap = {
  0: { text: '学生', badge: 'info' },
  1: { text: '管理员', badge: 'warn' },
  2: { text: '超级管理员', badge: 'danger' },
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

const reportStatusMap = {
  0: { text: '待处理', badge: 'warn' },
  1: { text: '已处理 / 属实', badge: 'ok' },
  2: { text: '已驳回 / 不属实', badge: 'info' },
}

async function loadPending() {
  loading.value = true
  try {
    const { data } = await http.get('/admin/items/pending', {
      params: { page: 1, size: 50 },
    })
    pendingItems.value = data.data.list
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '加载待审核商品失败')
  } finally {
    loading.value = false
  }
}

async function audit(row, status) {
  try {
    let reason = null
    if (status === 2) {
      const { value } = await ElMessageBox.prompt('请输入驳回原因', '驳回商品', {
        inputPattern: /\S+/,
        inputErrorMessage: '请填写驳回原因',
      })
      reason = value
    } else {
      await ElMessageBox.confirm(`确定通过「${row.title}」吗？`, '审核商品', {
        type: 'warning',
      })
    }
    await http.put(`/admin/items/${row.id}/audit`, { status, reason })
    ElMessage.success('操作成功')
    loadPending()
  } catch (error) {
    if (error !== 'cancel' && error !== 'close') {
      ElMessage.error(error.response?.data?.detail || '操作失败')
    }
  }
}

async function loadReports() {
  reportLoading.value = true
  try {
    const { data } = await http.get('/admin/reports', {
      params: {
        page: 1,
        size: 50,
        status:
          reportStatus.value === null || reportStatus.value === ''
            ? undefined
            : reportStatus.value,
      },
    })
    reports.value = data.data.list
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '加载举报工单失败')
  } finally {
    reportLoading.value = false
  }
}

async function handle(row, targetStatus) {
  try {
    const { value } = await ElMessageBox.prompt(
      targetStatus === 1 ? '处理备注（可选）' : '驳回说明（可选）',
      targetStatus === 1 ? '标记举报属实' : '标记举报不属实',
      { inputPlaceholder: '可留空' },
    )
    await http.put(`/admin/reports/${row.id}`, {
      status: targetStatus,
      handle_note: value || null,
    })
    ElMessage.success('处理成功')
    loadReports()
  } catch (error) {
    if (error !== 'cancel' && error !== 'close') {
      ElMessage.error(error.response?.data?.detail || '处理失败')
    }
  }
}

async function loadApplications() {
  applicationLoading.value = true
  try {
    const { data } = await http.get('/admin/applications', {
      params: {
        page: 1,
        size: 50,
        status:
          applicationStatus.value === null || applicationStatus.value === ''
            ? undefined
            : applicationStatus.value,
      },
    })
    applications.value = data.data.list
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '加载管理员申请失败')
  } finally {
    applicationLoading.value = false
  }
}

async function reviewApplication(row, targetStatus) {
  const label = targetStatus === 1 ? '通过' : '驳回'
  try {
    const { value } = await ElMessageBox.prompt(
      '审批备注（可选）',
      `确认${label}该申请`,
      { inputPlaceholder: '可留空' },
    )
    await http.put(`/admin/applications/${row.id}`, {
      status: targetStatus,
      review_note: value || null,
    })
    ElMessage.success(`已${label}`)
    loadApplications()
  } catch (error) {
    if (error !== 'cancel' && error !== 'close') {
      ElMessage.error(error.response?.data?.detail || '审批失败')
    }
  }
}

async function loadUsers() {
  userLoading.value = true
  try {
    const { data } = await http.get('/admin/users', {
      params: {
        page: 1,
        size: 100,
        keyword: userKeyword.value || undefined,
      },
    })
    users.value = data.data.list
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '加载用户失败')
  } finally {
    userLoading.value = false
  }
}

async function revokeAdmin(row) {
  try {
    await ElMessageBox.confirm(
      `确定撤销 ${row.student_id} 的管理员权限吗？撤销后需要重新申请。`,
      '撤销管理员',
      { type: 'warning' },
    )
    await http.put(`/admin/users/${row.id}/role`, { role: 0 })
    ElMessage.success('管理员已撤销')
    loadUsers()
  } catch (error) {
    if (error !== 'cancel' && error !== 'close') {
      ElMessage.error(error.response?.data?.detail || '操作失败')
    }
  }
}

async function toggleUserStatus(row) {
  const next = row.status === 1 ? 0 : 1
  const label = next === 0 ? '封禁' : '解封'
  try {
    await ElMessageBox.confirm(`确定${label}用户 ${row.student_id} 吗？`, '用户管理', {
      type: 'warning',
    })
    await http.put(`/admin/users/${row.id}/status`, { status: next })
    ElMessage.success(`${label}成功`)
    loadUsers()
  } catch (error) {
    if (error !== 'cancel' && error !== 'close') {
      ElMessage.error(error.response?.data?.detail || '操作失败')
    }
  }
}

onMounted(() => {
  loadPending()
  loadReports()
  loadUsers()
  if (auth.isSuperAdmin) loadApplications()
})
</script>

<style scoped>
.admin-heading {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
  flex-wrap: wrap;
}

.admin-tag {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 8px 14px;
  border-radius: 999px;
  border: 1px solid var(--cm-border);
  background: #fff;
  color: var(--cm-primary-strong);
  font-size: 13px;
  font-weight: 700;
  box-shadow: var(--cm-shadow-sm);
}

.stat-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
  gap: 14px;
  margin-bottom: 20px;
}

.stat-card {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 16px 18px;
  border: 1px solid var(--cm-border);
  border-radius: 18px;
  background: #fff;
  box-shadow: var(--cm-shadow-sm);
}

.stat-icon {
  width: 42px;
  height: 42px;
  flex: none;
  display: grid;
  place-items: center;
  border-radius: 13px;
}

.stat-icon.primary {
  background: var(--cm-primary-soft);
  color: var(--cm-primary-strong);
}

.stat-icon.amber {
  background: var(--cm-accent-soft);
  color: var(--cm-accent-strong);
}

.stat-icon.blue {
  background: var(--cm-blue-soft);
  color: #2f66e0;
}

.stat-icon.violet {
  background: var(--cm-violet-soft);
  color: var(--cm-violet);
}

.stat-card strong {
  display: block;
  font-size: 22px;
  font-weight: 800;
  line-height: 1.1;
  color: var(--cm-text);
}

.stat-card span {
  display: block;
  margin-top: 3px;
  color: var(--cm-muted);
  font-size: 12.5px;
}

.admin-card {
  padding: 18px 22px 24px;
  border-radius: 24px;
}

.admin-card :deep(.el-tabs__header) {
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
  min-height: 190px;
}

.panel-body .empty-state {
  padding: 44px 16px;
}

.filter-bar {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
  margin-bottom: 16px;
}

.filter-input {
  max-width: 260px;
}

.filter-select {
  width: 190px;
}

.item-cell {
  display: flex;
  align-items: center;
  gap: 10px;
  min-width: 0;
}

.table-cover {
  width: 54px;
  height: 54px;
  flex: none;
  display: grid;
  place-items: center;
  overflow: hidden;
  border-radius: 12px;
  background: var(--cm-primary-softer);
}

.table-cover img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}

.table-cover img.fallback-logo {
  width: 30px;
  height: 30px;
  object-fit: contain;
}

.item-cell-main {
  min-width: 0;
}

.title-link {
  max-width: 100%;
  padding: 0;
  border: 0;
  background: transparent;
  color: var(--cm-text);
  font-family: inherit;
  font-size: 13.5px;
  font-weight: 700;
  text-align: left;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  cursor: pointer;
  transition: color 0.2s ease;
}

.title-link:hover {
  color: var(--cm-primary-strong);
}

.item-cell-meta {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 4px 8px;
  margin-top: 4px;
  color: var(--cm-muted);
  font-size: 11.5px;
}

.price-text {
  color: var(--cm-price);
  font-weight: 800;
}

.table-actions {
  display: flex;
  align-items: center;
  gap: 6px;
  flex-wrap: wrap;
}

.table-actions .el-button {
  margin-left: 0;
}

.text-strong {
  font-weight: 700;
  color: var(--cm-text);
}

@media (max-width: 760px) {
  .admin-card {
    padding: 14px 12px 18px;
    border-radius: 20px;
  }

  .filter-input,
  .filter-select {
    width: 100%;
    max-width: none;
  }

  .stat-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 10px;
  }

  .stat-card {
    padding: 12px;
  }
}
</style>
