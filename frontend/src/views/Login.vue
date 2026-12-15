<template>
  <div class="login-page fade-up">
    <div class="login-shell">
      <aside class="login-brand">
        <span class="brand-glow glow-a" />
        <span class="brand-glow glow-b" />
        <span class="brand-watermark" aria-hidden="true">闲</span>

        <div class="brand-top">
          <span class="brand-badge">
            <img src="/profile.png" alt="校园闲置集市 Logo" />
          </span>
          <div class="brand-name">
            <strong>校园闲置集市</strong>
            <small>CAMPUS MARKET</small>
          </div>
        </div>

        <div class="brand-copy">
          <h1>让闲置好物<br />在校园里继续发光</h1>
          <p>
            一个属于同学们的校园二手流转平台。发布、求购、交换，
            让每一件闲置好物找到下一位主人。
          </p>
        </div>

        <ul class="brand-features">
          <li>
            <span class="feature-icon"><AppIcon name="shield" :size="16" /></span>
            <div>
              <strong>学号账号体系</strong>
              <small>同校同学之间安心交易</small>
            </div>
          </li>
          <li>
            <span class="feature-icon"><AppIcon name="heart" :size="16" /></span>
            <div>
              <strong>校内面交循环</strong>
              <small>约在图书馆、食堂，当面验货</small>
            </div>
          </li>
          <li>
            <span class="feature-icon"><AppIcon name="sparkles" :size="16" /></span>
            <div>
              <strong>管理员审核把关</strong>
              <small>商品发布前人工审核，环境更清爽</small>
            </div>
          </li>
        </ul>
      </aside>

      <section class="login-panel">
        <div class="panel-head">
          <span class="eyebrow">
            {{ mode === 'login' ? 'WELCOME BACK' : 'JOIN US' }}
          </span>
          <h2>{{ mode === 'login' ? '欢迎回来' : '加入校园闲置集市' }}</h2>
          <p>
            {{
              mode === 'login'
                ? '登录你的校园账号，继续发现身边的好物'
                : '用学号注册，几步就能开始发布闲置'
            }}
          </p>
        </div>

        <div class="mode-switch" role="tablist" aria-label="登录或注册">
          <button
            type="button"
            role="tab"
            :class="{ active: mode === 'login' }"
            :aria-selected="mode === 'login'"
            @click="mode = 'login'"
          >
            登录
          </button>
          <button
            type="button"
            role="tab"
            :class="{ active: mode === 'register' }"
            :aria-selected="mode === 'register'"
            @click="mode = 'register'"
          >
            注册
          </button>
        </div>

        <el-form
          v-if="mode === 'login'"
          :model="loginForm"
          label-position="top"
          class="auth-form"
          @submit.prevent="submitLogin"
        >
          <el-form-item label="学号">
            <el-input
              v-model="loginForm.student_id"
              size="large"
              placeholder="请输入学号"
              autocomplete="username"
            >
              <template #prefix>
                <AppIcon name="user" :size="17" />
              </template>
            </el-input>
          </el-form-item>
          <el-form-item label="密码">
            <el-input
              v-model="loginForm.password"
              type="password"
              show-password
              size="large"
              placeholder="请输入密码"
              autocomplete="current-password"
            >
              <template #prefix>
                <AppIcon name="lock" :size="17" />
              </template>
            </el-input>
          </el-form-item>

          <button type="submit" class="submit-btn" :disabled="loading">
            {{ loading ? '正在登录…' : '登录' }}
          </button>

          <div class="form-foot">
            <button type="button" class="demo-fill" @click="fillDemo">
              填入演示账号
            </button>
            <router-link to="/" class="browse-link">
              先去逛逛
              <AppIcon name="arrowRight" :size="14" />
            </router-link>
          </div>
        </el-form>

        <el-form
          v-else
          :model="registerForm"
          label-position="top"
          class="auth-form"
          @submit.prevent="submitRegister"
        >
          <el-form-item label="学号">
            <el-input
              v-model="registerForm.student_id"
              size="large"
              placeholder="4-20 位学号"
              autocomplete="username"
            >
              <template #prefix>
                <AppIcon name="user" :size="17" />
              </template>
            </el-input>
          </el-form-item>
          <el-form-item label="密码">
            <el-input
              v-model="registerForm.password"
              type="password"
              show-password
              size="large"
              placeholder="至少 6 位"
              autocomplete="new-password"
            >
              <template #prefix>
                <AppIcon name="lock" :size="17" />
              </template>
            </el-input>
          </el-form-item>
          <el-form-item label="昵称">
            <el-input
              v-model="registerForm.nickname"
              size="large"
              maxlength="50"
              placeholder="选填，不填则显示学号"
            >
              <template #prefix>
                <AppIcon name="tag" :size="17" />
              </template>
            </el-input>
          </el-form-item>
          <el-form-item label="手机号">
            <el-input
              v-model="registerForm.phone"
              size="large"
              placeholder="选填"
            >
              <template #prefix>
                <AppIcon name="phone" :size="17" />
              </template>
            </el-input>
          </el-form-item>

          <button type="submit" class="submit-btn" :disabled="loading">
            {{ loading ? '正在注册…' : '注册并登录' }}
          </button>

          <div class="form-foot">
            <span class="foot-note">注册即表示同意校园闲置交易规范</span>
            <router-link to="/" class="browse-link">
              先去逛逛
              <AppIcon name="arrowRight" :size="14" />
            </router-link>
          </div>
        </el-form>

        <p class="panel-tip">登录后可发布商品、留言、收藏与发起交易订单。</p>
      </section>
    </div>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'

import http from '@/api/http'
import AppIcon from '@/components/AppIcon.vue'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const route = useRoute()
const router = useRouter()

const mode = ref('login')
const loading = ref(false)

const loginForm = reactive({ student_id: '', password: '' })
const registerForm = reactive({
  student_id: '',
  password: '',
  nickname: '',
  phone: '',
})

function fillDemo() {
  loginForm.student_id = '20260002'
  loginForm.password = '20260002'
}

function goAfterLogin() {
  router.push(route.query.redirect || '/')
}

async function submitLogin() {
  if (!loginForm.student_id || !loginForm.password) {
    ElMessage.warning('请输入学号和密码')
    return
  }
  loading.value = true
  try {
    await auth.login({ ...loginForm })
    ElMessage.success('登录成功')
    goAfterLogin()
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '登录失败')
  } finally {
    loading.value = false
  }
}

async function submitRegister() {
  if (!registerForm.student_id || !registerForm.password) {
    ElMessage.warning('请填写学号和密码')
    return
  }
  if (registerForm.password.length < 6) {
    ElMessage.warning('密码至少 6 位')
    return
  }
  loading.value = true
  try {
    await http.post('/auth/register', {
      student_id: registerForm.student_id,
      password: registerForm.password,
      nickname: registerForm.nickname || null,
      phone: registerForm.phone || null,
    })
    await auth.login({
      student_id: registerForm.student_id,
      password: registerForm.password,
    })
    ElMessage.success('注册成功')
    goAfterLogin()
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '注册失败')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-page {
  display: flex;
  justify-content: center;
  padding: 14px 0 30px;
}

.login-shell {
  display: grid;
  grid-template-columns: 1.02fr 0.98fr;
  width: 100%;
  max-width: 1000px;
  overflow: hidden;
  border-radius: 32px;
  border: 1px solid var(--cm-border);
  background: #fff;
  box-shadow: 0 30px 70px rgba(10, 61, 49, 0.16);
}

.login-brand {
  position: relative;
  display: flex;
  flex-direction: column;
  padding: 40px 38px 36px;
  overflow: hidden;
  color: #f5fbf8;
  background:
    radial-gradient(420px 260px at 94% 4%, rgba(242, 177, 60, 0.3), transparent 62%),
    radial-gradient(460px 320px at 4% 100%, rgba(56, 198, 156, 0.26), transparent 62%),
    linear-gradient(150deg, #0b3a30 0%, #0e5746 52%, #0d7a5f 100%);
}

.brand-glow {
  position: absolute;
  border-radius: 50%;
  border: 1px dashed rgba(255, 255, 255, 0.16);
  pointer-events: none;
}

.glow-a {
  width: 300px;
  height: 300px;
  top: -120px;
  right: -110px;
}

.glow-b {
  width: 220px;
  height: 220px;
  bottom: -80px;
  left: -90px;
}

.brand-watermark {
  position: absolute;
  right: -8px;
  bottom: -46px;
  font-size: 210px;
  font-weight: 900;
  line-height: 1;
  color: rgba(255, 255, 255, 0.06);
  pointer-events: none;
  user-select: none;
}

.brand-top {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: center;
  gap: 11px;
}

.brand-badge {
  width: 46px;
  height: 46px;
  padding: 4px;
  border-radius: 14px;
  background: rgba(255, 255, 255, 0.96);
  box-shadow: 0 10px 24px rgba(2, 25, 19, 0.25);
  overflow: hidden;
}

.brand-badge img {
  width: 100%;
  height: 100%;
  object-fit: contain;
  display: block;
}

.brand-name strong {
  display: block;
  font-size: 16px;
  font-weight: 800;
  letter-spacing: -0.2px;
}

.brand-name small {
  display: block;
  margin-top: 3px;
  font-size: 9.5px;
  font-weight: 700;
  letter-spacing: 1.7px;
  color: rgba(231, 246, 240, 0.68);
}

.brand-copy {
  position: relative;
  z-index: 1;
  margin-top: 46px;
}

.brand-copy h1 {
  margin: 0 0 14px;
  font-size: 32px;
  font-weight: 800;
  line-height: 1.28;
  letter-spacing: -0.8px;
  color: #fff;
}

.brand-copy p {
  max-width: 340px;
  margin: 0;
  color: rgba(231, 245, 239, 0.8);
  font-size: 13.5px;
  line-height: 1.85;
}

.brand-features {
  position: relative;
  z-index: 1;
  display: flex;
  flex-direction: column;
  gap: 14px;
  margin: auto 0 0;
  padding: 32px 0 0;
  list-style: none;
}

.brand-features li {
  display: flex;
  align-items: center;
  gap: 10px;
}

.feature-icon {
  width: 34px;
  height: 34px;
  flex: none;
  display: grid;
  place-items: center;
  border-radius: 11px;
  border: 1px solid rgba(255, 255, 255, 0.18);
  background: rgba(255, 255, 255, 0.1);
  color: #ffe2a0;
}

.brand-features strong {
  display: block;
  font-size: 13px;
  font-weight: 700;
  color: #f2fbf7;
}

.brand-features small {
  display: block;
  margin-top: 2px;
  font-size: 11.5px;
  color: rgba(231, 245, 239, 0.64);
}

.login-panel {
  display: flex;
  flex-direction: column;
  justify-content: center;
  padding: 40px 42px 30px;
}

.panel-head h2 {
  margin: 8px 0 6px;
  font-size: 26px;
  font-weight: 800;
  letter-spacing: -0.5px;
  color: var(--cm-text);
}

.panel-head p {
  margin: 0;
  color: var(--cm-muted);
  font-size: 13.5px;
}

.mode-switch {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 4px;
  padding: 4px;
  margin: 22px 0 20px;
  border-radius: 999px;
  border: 1px solid var(--cm-border);
  background: var(--cm-primary-softer);
}

.mode-switch button {
  height: 38px;
  border: 0;
  border-radius: 999px;
  background: transparent;
  color: var(--cm-muted);
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition:
    background 0.2s ease,
    color 0.2s ease,
    box-shadow 0.2s ease;
}

.mode-switch button.active {
  background: #fff;
  color: var(--cm-primary-strong);
  box-shadow: 0 4px 12px rgba(15, 61, 51, 0.09);
}

.auth-form :deep(.el-form-item) {
  margin-bottom: 15px;
}

.auth-form :deep(.el-form-item__label) {
  padding-bottom: 5px;
  font-size: 13px;
  line-height: 1.4;
}

.auth-form :deep(.el-input__prefix) {
  color: var(--cm-muted);
  margin-right: 2px;
}

.submit-btn {
  width: 100%;
  height: 48px;
  margin-top: 4px;
  border: 0;
  border-radius: 14px;
  background: linear-gradient(135deg, #12a47d, #0b8262);
  color: #fff;
  font-size: 15px;
  font-weight: 700;
  font-family: inherit;
  cursor: pointer;
  box-shadow: 0 10px 24px rgba(15, 155, 118, 0.26);
  transition:
    transform 0.2s ease,
    box-shadow 0.2s ease,
    filter 0.2s ease;
}

.submit-btn:hover:not(:disabled) {
  transform: translateY(-1px);
  box-shadow: 0 14px 28px rgba(15, 155, 118, 0.3);
  filter: brightness(1.03);
}

.submit-btn:disabled {
  opacity: 0.72;
  cursor: not-allowed;
}

.form-foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  margin-top: 16px;
}

.demo-fill {
  padding: 6px 12px;
  border: 1px dashed var(--cm-border-strong);
  border-radius: 999px;
  background: #fff;
  color: var(--cm-muted);
  font-size: 12px;
  font-family: inherit;
  cursor: pointer;
  transition:
    color 0.2s ease,
    border-color 0.2s ease,
    background 0.2s ease;
}

.demo-fill:hover {
  color: var(--cm-primary-strong);
  border-color: var(--cm-primary);
  background: var(--cm-primary-softer);
}

.foot-note {
  color: var(--cm-muted);
  font-size: 12px;
}

.browse-link {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  color: var(--cm-primary-strong);
  font-size: 13px;
  font-weight: 600;
  text-decoration: none;
}

.browse-link:hover {
  gap: 8px;
  text-decoration: underline;
}

.panel-tip {
  margin: 20px 0 0;
  padding-top: 14px;
  border-top: 1px dashed var(--cm-border);
  color: var(--cm-muted);
  font-size: 12px;
  text-align: center;
}

@media (max-width: 860px) {
  .login-shell {
    grid-template-columns: 1fr;
    max-width: 520px;
    border-radius: 26px;
  }

  .login-brand {
    padding: 26px 24px 24px;
  }

  .brand-copy {
    margin-top: 26px;
  }

  .brand-copy h1 {
    font-size: 24px;
  }

  .brand-features {
    display: none;
  }

  .brand-watermark {
    font-size: 150px;
    bottom: -30px;
  }

  .login-panel {
    padding: 26px 22px 24px;
  }

  .panel-head h2 {
    font-size: 22px;
  }
}
</style>
