<template>
  <div class="app-shell">
    <div class="ambient" aria-hidden="true">
      <span class="ambient-blob blob-a" />
      <span class="ambient-blob blob-b" />
    </div>

    <header class="app-header">
      <div class="header-inner">
        <router-link to="/" class="brand">
          <span class="brand-logo">
            <img src="/profile.png" alt="校园闲置集市 Logo" />
          </span>
          <span class="brand-text">
            <strong>校园闲置集市</strong>
            <small>CAMPUS MARKET</small>
          </span>
        </router-link>

        <nav class="nav">
          <router-link to="/" class="nav-link" :class="{ active: isActive('/') }">
            <AppIcon name="home" :size="16" />
            <span>首页</span>
          </router-link>
          <router-link
            to="/publish"
            class="nav-link"
            :class="{ active: isActive('/publish') }"
          >
            <AppIcon name="plus" :size="16" />
            <span>发布</span>
          </router-link>
          <router-link
            to="/profile"
            class="nav-link"
            :class="{ active: isActive('/profile') }"
          >
            <AppIcon name="user" :size="16" />
            <span>我的</span>
          </router-link>
          <router-link
            v-if="auth.isAdmin"
            to="/admin"
            class="nav-link"
            :class="{ active: isActive('/admin') }"
          >
            <AppIcon name="shield" :size="16" />
            <span>管理后台</span>
          </router-link>
        </nav>

        <div class="header-right">
          <template v-if="auth.isLoggedIn">
            <button
              type="button"
              class="user-chip"
              title="进入个人中心"
              @click="router.push('/profile')"
            >
              <span class="user-avatar">{{ avatarChar }}</span>
              <span class="user-name">{{ auth.displayName }}</span>
            </button>
            <button
              type="button"
              class="icon-btn"
              title="退出登录"
              aria-label="退出登录"
              @click="handleLogout"
            >
              <AppIcon name="logout" :size="18" />
            </button>
          </template>
          <template v-else>
            <button type="button" class="btn-ghost login-btn" @click="router.push('/login')">
              登录
            </button>
            <router-link to="/publish" class="btn-primary publish-btn">
              <AppIcon name="plus" :size="16" />
              发布闲置
            </router-link>
          </template>
        </div>
      </div>
    </header>

    <main class="app-main">
      <router-view v-slot="{ Component }">
        <transition name="page" mode="out-in">
          <component :is="Component" />
        </transition>
      </router-view>
    </main>

    <footer class="app-footer">
      <div class="footer-inner">
        <div class="footer-brand">
          <span class="footer-logo">
            <img src="/profile.png" alt="校园闲置集市" />
          </span>
          <div>
            <strong>校园闲置集市</strong>
            <p>让闲置在校园里继续发光</p>
          </div>
        </div>
        <div class="footer-links">
          <router-link to="/">逛集市</router-link>
          <router-link to="/publish">发布闲置</router-link>
          <router-link to="/profile">个人中心</router-link>
        </div>
        <div class="footer-meta">
          <span>© {{ year }} 校园闲置集市</span>
          <span class="dot">·</span>
          <span>校内面交 · 安心循环</span>
        </div>
      </div>
    </footer>
  </div>
</template>

<script setup>
import { computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import AppIcon from '@/components/AppIcon.vue'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const router = useRouter()
const route = useRoute()

const year = new Date().getFullYear()
const avatarChar = computed(() => (auth.displayName || '同').slice(0, 1))

function isActive(path) {
  if (path === '/') {
    return (
      route.path === '/' ||
      (route.path.startsWith('/items/') &&
        !route.path.endsWith('/edit') &&
        route.query.preview !== '1')
    )
  }
  if (path === '/profile') {
    return route.path.startsWith('/profile') || route.path.endsWith('/edit')
  }
  if (path === '/admin') {
    return route.path.startsWith('/admin') || route.query.preview === '1'
  }
  return route.path.startsWith(path)
}

function handleLogout() {
  auth.logout()
  router.push('/')
}

onMounted(() => {
  if (auth.isLoggedIn) {
    auth.fetchMe().catch(() => {})
  }
})
</script>

<style scoped>
.ambient {
  position: fixed;
  inset: 0;
  z-index: -1;
  pointer-events: none;
  overflow: hidden;
}

.ambient-blob {
  position: absolute;
  border-radius: 50%;
  filter: blur(90px);
  opacity: 0.5;
}

.blob-a {
  top: -160px;
  right: -120px;
  width: 420px;
  height: 420px;
  background: rgba(242, 177, 60, 0.18);
}

.blob-b {
  top: 120px;
  left: -180px;
  width: 460px;
  height: 460px;
  background: rgba(15, 155, 118, 0.14);
}

.app-header {
  position: sticky;
  top: 0;
  z-index: 30;
  background: rgba(255, 255, 255, 0.86);
  backdrop-filter: blur(18px) saturate(1.4);
  border-bottom: 1px solid rgba(226, 236, 231, 0.9);
}

.header-inner {
  width: 100%;
  max-width: 1240px;
  height: 72px;
  margin: 0 auto;
  padding: 0 22px;
  display: flex;
  align-items: center;
  gap: 24px;
}

.brand {
  display: flex;
  align-items: center;
  gap: 11px;
  text-decoration: none;
  color: var(--cm-text);
  flex: none;
}

.brand-logo {
  width: 42px;
  height: 42px;
  padding: 4px;
  border-radius: 14px;
  background: #fff;
  border: 1px solid var(--cm-border);
  box-shadow: 0 6px 16px rgba(15, 61, 51, 0.1);
  display: grid;
  place-items: center;
  overflow: hidden;
  transition: transform 0.25s ease;
}

.brand:hover .brand-logo {
  transform: rotate(-4deg) scale(1.04);
}

.brand-logo img {
  width: 100%;
  height: 100%;
  object-fit: contain;
  display: block;
}

.brand-text {
  display: flex;
  flex-direction: column;
  line-height: 1.15;
}

.brand-text strong {
  font-size: 17px;
  font-weight: 800;
  letter-spacing: -0.3px;
}

.brand-text small {
  margin-top: 3px;
  font-size: 9.5px;
  font-weight: 700;
  letter-spacing: 1.7px;
  color: var(--cm-muted);
}

.nav {
  flex: 1;
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 4px;
  border-radius: 999px;
  background: rgba(240, 247, 243, 0.75);
  border: 1px solid rgba(226, 236, 231, 0.8);
  width: fit-content;
  max-width: max-content;
}

.nav-link {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  height: 36px;
  padding: 0 14px;
  border-radius: 999px;
  color: var(--cm-muted);
  font-size: 13.5px;
  font-weight: 600;
  text-decoration: none;
  white-space: nowrap;
  transition:
    color 0.2s ease,
    background 0.2s ease,
    box-shadow 0.2s ease;
}

.nav-link:hover {
  color: var(--cm-primary-strong);
}

.nav-link.active {
  color: var(--cm-primary-strong);
  background: #fff;
  box-shadow: 0 4px 12px rgba(15, 61, 51, 0.08);
}

.header-right {
  margin-left: auto;
  display: flex;
  align-items: center;
  gap: 10px;
  flex: none;
}

.user-chip {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  height: 40px;
  padding: 4px 12px 4px 5px;
  border: 1px solid var(--cm-border);
  border-radius: 999px;
  background: #fff;
  cursor: pointer;
  transition:
    border-color 0.2s ease,
    box-shadow 0.2s ease;
}

.user-chip:hover {
  border-color: var(--cm-primary);
  box-shadow: 0 6px 16px rgba(15, 155, 118, 0.14);
}

.user-avatar {
  width: 30px;
  height: 30px;
  border-radius: 50%;
  display: grid;
  place-items: center;
  background: linear-gradient(135deg, #17aa83, #0b7d5f);
  color: #fff;
  font-size: 13px;
  font-weight: 800;
}

.user-name {
  max-width: 120px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  font-size: 13.5px;
  font-weight: 600;
  color: var(--cm-text);
}

.icon-btn {
  width: 38px;
  height: 38px;
  border-radius: 50%;
  border: 1px solid var(--cm-border);
  background: #fff;
  color: var(--cm-muted);
  display: grid;
  place-items: center;
  cursor: pointer;
  transition:
    color 0.2s ease,
    border-color 0.2s ease,
    background 0.2s ease;
}

.icon-btn:hover {
  color: #c44632;
  border-color: #f1c9c2;
  background: #fff5f3;
}

.login-btn {
  height: 40px;
  padding: 0 18px;
}

.publish-btn {
  height: 40px;
  padding: 0 18px;
  font-size: 13.5px;
}

.app-footer {
  border-top: 1px solid var(--cm-border);
  background: rgba(255, 255, 255, 0.72);
  backdrop-filter: blur(10px);
}

.footer-inner {
  max-width: 1240px;
  margin: 0 auto;
  padding: 26px 22px 30px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 24px;
  flex-wrap: wrap;
}

.footer-brand {
  display: flex;
  align-items: center;
  gap: 10px;
}

.footer-logo {
  width: 34px;
  height: 34px;
  padding: 3px;
  border-radius: 11px;
  border: 1px solid var(--cm-border);
  background: #fff;
  overflow: hidden;
}

.footer-logo img {
  width: 100%;
  height: 100%;
  object-fit: contain;
  display: block;
}

.footer-brand strong {
  display: block;
  font-size: 14px;
  font-weight: 800;
  color: var(--cm-text);
}

.footer-brand p {
  margin: 2px 0 0;
  font-size: 12px;
  color: var(--cm-muted);
}

.footer-links {
  display: flex;
  gap: 20px;
  font-size: 13px;
  color: var(--cm-muted);
}

.footer-links a {
  text-decoration: none;
  transition: color 0.2s ease;
}

.footer-links a:hover {
  color: var(--cm-primary);
}

.footer-meta {
  display: flex;
  gap: 8px;
  font-size: 12px;
  color: var(--cm-muted);
}

@media (max-width: 980px) {
  .header-inner {
    gap: 14px;
  }

  .brand-text small {
    display: none;
  }

  .nav-link {
    padding: 0 11px;
  }

  .publish-btn {
    display: none;
  }
}

@media (max-width: 760px) {
  .header-inner {
    height: auto;
    padding: 10px 14px 8px;
    flex-wrap: wrap;
    row-gap: 8px;
  }

  .brand {
    order: 1;
  }

  .header-right {
    order: 2;
  }

  .nav {
    order: 3;
    width: 100%;
    max-width: none;
    overflow-x: auto;
    justify-content: flex-start;
    scrollbar-width: none;
  }

  .nav::-webkit-scrollbar {
    display: none;
  }

  .user-name {
    max-width: 72px;
  }

  .login-btn {
    height: 36px;
    padding: 0 14px;
  }

  .brand-logo {
    width: 38px;
    height: 38px;
  }

  .footer-inner {
    flex-direction: column;
    align-items: flex-start;
    gap: 16px;
    padding: 22px 16px 26px;
  }
}
</style>
