<template>
  <div class="page home-page">
    <section class="hero fade-up">
      <div class="hero-copy">
        <span class="hero-eyebrow">
          <AppIcon name="sparkles" :size="14" />
          校园闲置 · 好物循环
        </span>
        <h1>
          让闲置好物<br />
          <span>在校园里继续发光</span>
        </h1>
        <p class="hero-desc">
          教材、数码、出行与生活好物，来自身边的同学。
          管理员审核把关，校内当面交易，让每件闲置遇见下一位主人。
        </p>

        <form class="hero-search" @submit.prevent="search">
          <AppIcon name="search" :size="19" class="search-icon" />
          <input
            v-model="keyword"
            type="text"
            placeholder="搜索你想要的校园好物，如：自行车、高数教材…"
            aria-label="搜索商品"
          />
          <button type="submit" class="hero-search-btn">搜索</button>
        </form>

        <div class="hot-keywords">
          <span class="hot-label">试试搜索</span>
          <button
            v-for="word in quickKeywords"
            :key="word"
            type="button"
            class="keyword-chip"
            @click="pickKeyword(word)"
          >
            {{ word }}
          </button>
        </div>
      </div>

      <div class="hero-visual" aria-hidden="true">
        <span class="hero-ring ring-1" />
        <span class="hero-ring ring-2" />

        <div class="hero-stamp">
          <img src="/profile.png" alt="" />
        </div>

        <div class="float-card card-a">
          <span class="float-emoji">📚</span>
          <div>
            <strong>教材循环</strong>
            <small>淘到学长学姐的重点笔记</small>
          </div>
        </div>

        <div class="float-card card-b">
          <span class="float-emoji">🚲</span>
          <div>
            <strong>校内面交</strong>
            <small>下课顺路，当面验货更安心</small>
          </div>
        </div>

        <div class="hero-total">
          <strong>{{ total }}</strong>
          <span>{{ statLabel }}</span>
        </div>
      </div>
    </section>

    <section class="toolbar fade-up">
      <div class="type-tabs" role="tablist" aria-label="商品类型">
        <button
          v-for="tab in typeTabs"
          :key="tab.label"
          type="button"
          role="tab"
          class="type-tab"
          :class="{ active: type === tab.value }"
          :aria-selected="type === tab.value"
          @click="changeType(tab.value)"
        >
          <AppIcon :name="tab.icon" :size="15" />
          {{ tab.label }}
        </button>
      </div>

      <div class="toolbar-meta">
        <span v-if="appliedKeyword" class="active-filter">
          “{{ appliedKeyword }}”
          <button type="button" aria-label="清除关键词" @click="clearKeyword">
            <AppIcon name="close" :size="11" />
          </button>
        </span>
        <span class="result-count">共 <b>{{ total }}</b> 件好物</span>
      </div>
    </section>

    <div v-if="loading" class="product-grid">
      <div v-for="n in 8" :key="n" class="skeleton-card">
        <div class="skeleton sk-cover" />
        <div class="sk-body">
          <div class="skeleton sk-line w-90" />
          <div class="skeleton sk-line w-60" />
          <div class="sk-row">
            <div class="skeleton sk-price" />
            <div class="skeleton sk-avatar" />
          </div>
        </div>
      </div>
    </div>

    <template v-else>
      <div v-if="items.length" class="product-grid">
        <ProductCard
          v-for="(item, index) in items"
          :key="item.id"
          :item="item"
          class="card-enter"
          :style="{ animationDelay: `${Math.min(index, 11) * 35}ms` }"
          @click="$router.push(`/items/${item.id}`)"
        />
      </div>

      <div v-else class="empty-wrap cm-card">
        <div class="empty-state">
          <img src="/profile.png" alt="" />
          <h3>{{ hasFilter ? '没有找到匹配的好物' : '集市正在准备中' }}</h3>
          <p>
            {{ hasFilter ? '换个关键词，或切换其他分类看看' : '很快就会有同学发布闲置好物，敬请期待' }}
          </p>
          <button v-if="hasFilter" type="button" class="btn-ghost reset-btn" @click="resetAll">
            <AppIcon name="refresh" :size="15" />
            重置筛选
          </button>
        </div>
      </div>
    </template>

    <Pagination v-model:page="page" :size="size" :total="total" @change="load" />
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'

import http from '@/api/http'
import AppIcon from '@/components/AppIcon.vue'
import Pagination from '@/components/Pagination.vue'
import ProductCard from '@/components/ProductCard.vue'

const keyword = ref('')
const appliedKeyword = ref('')
const type = ref(null)
const page = ref(1)
const size = ref(12)
const total = ref(0)
const items = ref([])
const loading = ref(false)

const typeTabs = [
  { label: '全部', value: null, icon: 'sparkles' },
  { label: '出售', value: 1, icon: 'bag' },
  { label: '求购', value: 2, icon: 'search' },
  { label: '交换', value: 3, icon: 'swap' },
]

const quickKeywords = ['自行车', '高数教材', '机械键盘', '台灯', '蓝牙音箱']

const hasFilter = computed(
  () => Boolean(appliedKeyword.value) || type.value !== null,
)

const statLabel = computed(() =>
  hasFilter.value ? '件匹配好物' : '件好物正在流转',
)

async function load() {
  loading.value = true
  try {
    const { data } = await http.get('/items', {
      params: {
        page: page.value,
        size: size.value,
        keyword: appliedKeyword.value || undefined,
        type: type.value || undefined,
      },
    })
    items.value = data.data.list
    total.value = data.data.total
  } catch (error) {
    items.value = []
    total.value = 0
    ElMessage.error(error.response?.data?.detail || '加载商品失败')
  } finally {
    loading.value = false
  }
}

function search() {
  appliedKeyword.value = keyword.value.trim()
  page.value = 1
  load()
}

function pickKeyword(word) {
  keyword.value = word
  search()
}

function changeType(value) {
  if (type.value === value) return
  type.value = value
  page.value = 1
  load()
}

function clearKeyword() {
  keyword.value = ''
  appliedKeyword.value = ''
  page.value = 1
  load()
}

function resetAll() {
  keyword.value = ''
  appliedKeyword.value = ''
  type.value = null
  page.value = 1
  load()
}

onMounted(load)
</script>

<style scoped>
.hero {
  position: relative;
  display: grid;
  grid-template-columns: minmax(0, 1.2fr) minmax(0, 0.8fr);
  gap: 28px;
  margin-bottom: 26px;
  padding: 46px 48px;
  overflow: hidden;
  border-radius: 32px;
  color: #f5fbf8;
  background:
    radial-gradient(620px 320px at 94% 0%, rgba(242, 177, 60, 0.3), transparent 62%),
    radial-gradient(560px 380px at 6% 112%, rgba(56, 198, 156, 0.26), transparent 62%),
    linear-gradient(135deg, #0b3a30 0%, #0e5746 50%, #0d7a5f 100%);
  box-shadow: 0 28px 60px rgba(10, 61, 49, 0.22);
}

.hero::before {
  content: "";
  position: absolute;
  inset: 0;
  background-image: radial-gradient(rgba(255, 255, 255, 0.14) 1px, transparent 1px);
  background-size: 22px 22px;
  opacity: 0.35;
  mask-image: linear-gradient(120deg, rgba(0, 0, 0, 0.9), transparent 72%);
  pointer-events: none;
}

.hero-copy {
  position: relative;
  z-index: 1;
}

.hero-eyebrow {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  border-radius: 999px;
  border: 1px solid rgba(255, 255, 255, 0.18);
  background: rgba(255, 255, 255, 0.1);
  color: #ffe2a0;
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 0.6px;
  backdrop-filter: blur(8px);
}

.hero h1 {
  margin: 18px 0 14px;
  font-size: clamp(30px, 4.2vw, 46px);
  font-weight: 800;
  line-height: 1.18;
  letter-spacing: -1.2px;
  color: #fff;
}

.hero h1 span {
  background: linear-gradient(92deg, #ffe7ae 0%, #f6c45c 100%);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
}

.hero-desc {
  max-width: 470px;
  margin: 0;
  color: rgba(231, 245, 239, 0.82);
  font-size: 14.5px;
  line-height: 1.8;
}

.hero-search {
  display: flex;
  align-items: center;
  gap: 8px;
  max-width: 540px;
  margin-top: 26px;
  padding: 6px 6px 6px 18px;
  border-radius: 999px;
  background: #fff;
  box-shadow: 0 16px 38px rgba(3, 30, 23, 0.28);
}

.search-icon {
  color: var(--cm-muted);
  flex: none;
}

.hero-search input {
  flex: 1;
  min-width: 0;
  height: 44px;
  border: 0;
  outline: none;
  background: transparent;
  color: var(--cm-text);
  font-size: 14.5px;
  font-family: inherit;
}

.hero-search input::placeholder {
  color: #9db0a9;
}

.hero-search-btn {
  flex: none;
  height: 44px;
  padding: 0 24px;
  border: 0;
  border-radius: 999px;
  background: linear-gradient(135deg, #f6bb4b, #e69a1c);
  color: #3a2703;
  font-size: 14px;
  font-weight: 800;
  cursor: pointer;
  box-shadow: 0 8px 18px rgba(230, 154, 28, 0.35);
  transition:
    transform 0.2s ease,
    filter 0.2s ease;
}

.hero-search-btn:hover {
  transform: translateY(-1px);
  filter: brightness(1.04);
}

.hot-keywords {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 16px;
}

.hot-label {
  color: rgba(231, 245, 239, 0.62);
  font-size: 12px;
  margin-right: 2px;
}

.keyword-chip {
  padding: 5px 12px;
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.08);
  color: #e9f6f1;
  font-size: 12px;
  font-family: inherit;
  cursor: pointer;
  transition:
    background 0.2s ease,
    border-color 0.2s ease;
}

.keyword-chip:hover {
  background: rgba(255, 255, 255, 0.18);
  border-color: rgba(255, 255, 255, 0.36);
}

.hero-visual {
  position: relative;
  z-index: 1;
  min-height: 290px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.hero-ring {
  position: absolute;
  border-radius: 50%;
  border: 1px dashed rgba(255, 255, 255, 0.22);
  pointer-events: none;
}

.ring-1 {
  width: 220px;
  height: 220px;
}

.ring-2 {
  width: 310px;
  height: 310px;
  border-color: rgba(255, 255, 255, 0.12);
}

.hero-stamp {
  position: relative;
  z-index: 2;
  width: 132px;
  height: 132px;
  padding: 10px;
  border-radius: 34px;
  background: rgba(255, 255, 255, 0.96);
  box-shadow: 0 24px 50px rgba(2, 25, 19, 0.32);
  transform: rotate(-6deg);
}

.hero-stamp img {
  width: 100%;
  height: 100%;
  object-fit: contain;
  display: block;
}

.float-card {
  position: absolute;
  z-index: 3;
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 14px 10px 12px;
  border-radius: 16px;
  background: rgba(255, 255, 255, 0.94);
  color: var(--cm-text);
  box-shadow: 0 18px 38px rgba(2, 25, 19, 0.24);
  backdrop-filter: blur(10px);
  font-size: 12px;
  animation: float-bob 5s ease-in-out infinite;
}

.float-card strong {
  display: block;
  font-size: 12.5px;
  font-weight: 800;
}

.float-card small {
  display: block;
  margin-top: 2px;
  color: var(--cm-muted);
  font-size: 11px;
  white-space: nowrap;
}

.float-emoji {
  font-size: 21px;
  line-height: 1;
}

.card-a {
  top: 4px;
  left: -4px;
}

.card-b {
  right: -6px;
  bottom: 42px;
  animation-delay: -2.4s;
}

@keyframes float-bob {
  0%,
  100% {
    transform: translateY(0);
  }
  50% {
    transform: translateY(-6px);
  }
}

.hero-total {
  position: absolute;
  left: 6px;
  bottom: 6px;
  z-index: 3;
  display: flex;
  align-items: baseline;
  gap: 7px;
}

.hero-total strong {
  color: #ffd886;
  font-size: 30px;
  font-weight: 800;
  letter-spacing: -0.6px;
}

.hero-total span {
  color: rgba(235, 248, 242, 0.78);
  font-size: 12px;
}

.toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
  flex-wrap: wrap;
  margin-bottom: 20px;
}

.type-tabs {
  display: flex;
  gap: 4px;
  padding: 5px;
  border-radius: 999px;
  background: #fff;
  border: 1px solid var(--cm-border);
  box-shadow: var(--cm-shadow-sm);
  overflow-x: auto;
  max-width: 100%;
  scrollbar-width: none;
}

.type-tabs::-webkit-scrollbar {
  display: none;
}

.type-tab {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  height: 36px;
  padding: 0 16px;
  border: 0;
  border-radius: 999px;
  background: transparent;
  color: var(--cm-muted);
  font-size: 13.5px;
  font-weight: 600;
  font-family: inherit;
  white-space: nowrap;
  cursor: pointer;
  transition:
    background 0.2s ease,
    color 0.2s ease,
    box-shadow 0.2s ease;
}

.type-tab:hover {
  color: var(--cm-primary-strong);
}

.type-tab.active {
  background: linear-gradient(135deg, #12a47d, #0b8262);
  color: #fff;
  box-shadow: 0 6px 14px rgba(15, 155, 118, 0.24);
}

.toolbar-meta {
  display: flex;
  align-items: center;
  gap: 10px;
}

.active-filter {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 5px 7px 5px 12px;
  border-radius: 999px;
  background: var(--cm-primary-soft);
  color: var(--cm-primary-strong);
  font-size: 12.5px;
  font-weight: 600;
}

.active-filter button {
  width: 18px;
  height: 18px;
  border: 0;
  border-radius: 50%;
  background: rgba(15, 155, 118, 0.16);
  color: inherit;
  display: grid;
  place-items: center;
  cursor: pointer;
}

.result-count {
  color: var(--cm-muted);
  font-size: 13px;
}

.result-count b {
  color: var(--cm-text);
  font-weight: 800;
}

.product-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(232px, 1fr));
  gap: 20px;
}

.card-enter {
  animation: cm-fade-up 0.45s ease both;
}

.skeleton-card {
  overflow: hidden;
  background: #fff;
  border: 1px solid var(--cm-border);
  border-radius: var(--cm-radius-lg);
}

.sk-cover {
  aspect-ratio: 4 / 3;
  border-radius: 0;
}

.sk-body {
  display: flex;
  flex-direction: column;
  gap: 9px;
  padding: 14px 15px 16px;
}

.sk-line {
  height: 12px;
  border-radius: 6px;
}

.w-90 {
  width: 90%;
}

.w-60 {
  width: 60%;
}

.sk-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-top: 8px;
}

.sk-price {
  width: 70px;
  height: 20px;
}

.sk-avatar {
  width: 74px;
  height: 12px;
}

.empty-wrap {
  padding: 10px;
}

.reset-btn {
  margin-top: 10px;
  height: 38px;
  padding: 0 16px;
  font-size: 13px;
}

@media (max-width: 920px) {
  .hero {
    grid-template-columns: 1fr;
    gap: 18px;
    padding: 34px 30px;
  }

  .hero-visual {
    min-height: 0;
    justify-content: flex-start;
    gap: 18px;
  }

  .hero-ring,
  .float-card {
    display: none;
  }

  .hero-stamp {
    width: 84px;
    height: 84px;
    padding: 7px;
    border-radius: 22px;
    transform: rotate(-5deg);
  }

  .hero-total {
    position: static;
  }

  .hero-total strong {
    font-size: 24px;
  }
}

@media (max-width: 640px) {
  .hero {
    padding: 26px 18px;
    border-radius: 24px;
    margin-bottom: 18px;
  }

  .hero h1 {
    font-size: 29px;
    margin: 14px 0 10px;
  }

  .hero-desc {
    font-size: 13.5px;
  }

  .hero-search {
    margin-top: 18px;
    padding: 5px 5px 5px 14px;
  }

  .hero-search input {
    height: 40px;
    font-size: 13.5px;
  }

  .hero-search-btn {
    height: 40px;
    padding: 0 18px;
  }

  .hot-keywords {
    gap: 6px;
    margin-top: 12px;
  }

  .type-tab {
    height: 34px;
    padding: 0 13px;
    font-size: 13px;
  }

  .product-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 12px;
  }

  .sk-body {
    padding: 10px;
  }
}
</style>