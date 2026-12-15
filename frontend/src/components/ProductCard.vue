<template>
  <article
    class="product-card"
    role="button"
    tabindex="0"
    @click="$emit('click')"
    @keydown.enter="$emit('click')"
  >
    <div class="cover">
      <img v-if="coverUrl" :src="coverUrl" :alt="item.title" loading="lazy" />
      <div v-else class="cover-fallback">
        <img src="/profile.png" alt="" />
        <span>暂无图片</span>
      </div>
      <span class="type-badge cover-badge" :class="typeKey">
        <AppIcon :name="typeIcon" :size="12" />
        {{ typeText }}
      </span>
      <span v-if="timeText" class="time-chip">{{ timeText }}</span>
    </div>

    <div class="info">
      <h3 class="title">{{ item.title }}</h3>
      <p v-if="item.description" class="desc">{{ item.description }}</p>

      <div class="price-row">
        <div v-if="priceText" class="price">
          <small>¥</small>{{ priceText }}
        </div>
        <div v-else class="price negotiable">面议</div>
        <span class="go">
          <AppIcon name="arrowRight" :size="15" />
        </span>
      </div>

      <div class="meta">
        <span class="seller-avatar">{{ sellerChar }}</span>
        <span class="seller-name">{{ sellerName }}</span>
      </div>
    </div>
  </article>
</template>

<script setup>
import { computed } from 'vue'

import AppIcon from '@/components/AppIcon.vue'

const props = defineProps({
  item: { type: Object, required: true },
})

defineEmits(['click'])

const coverUrl = computed(() => {
  if (props.item.cover_url) return props.item.cover_url
  const urls = props.item.image_urls
  if (Array.isArray(urls)) return urls[0] || ''
  return urls || ''
})

const typeMeta = {
  1: { text: '出售', key: 'sell', icon: 'bag' },
  2: { text: '求购', key: 'buy', icon: 'search' },
  3: { text: '交换', key: 'swap', icon: 'swap' },
}

const typeText = computed(() => typeMeta[props.item.type]?.text || '闲置')
const typeKey = computed(() => typeMeta[props.item.type]?.key || 'sell')
const typeIcon = computed(() => typeMeta[props.item.type]?.icon || 'tag')

const priceText = computed(() => {
  const value = props.item.price
  if (value === null || value === undefined || value === '') return ''
  const num = Number(value)
  if (Number.isNaN(num)) return String(value)
  return Number.isInteger(num)
    ? String(num)
    : num.toFixed(2).replace(/0+$/, '').replace(/\.$/, '')
})

const sellerName = computed(() => props.item.publisher_display_name || '校园用户')
const sellerChar = computed(() => sellerName.value.slice(0, 1))

const timeText = computed(() => {
  const value = props.item.created_at
  if (!value) return ''
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return ''
  const diff = Date.now() - date.getTime()
  const hour = 3600 * 1000
  const day = 24 * hour
  if (diff < hour) return '刚刚'
  if (diff < day) return `${Math.floor(diff / hour)} 小时前`
  if (diff < 30 * day) return `${Math.floor(diff / day)} 天前`
  return String(value).slice(0, 10)
})
</script>

<style scoped>
.product-card {
  display: flex;
  flex-direction: column;
  overflow: hidden;
  cursor: pointer;
  background: var(--cm-surface);
  border: 1px solid var(--cm-border);
  border-radius: var(--cm-radius-lg);
  box-shadow: var(--cm-shadow-sm);
  transition:
    transform 0.25s ease,
    box-shadow 0.25s ease,
    border-color 0.25s ease;
}

.product-card:hover {
  transform: translateY(-5px);
  border-color: var(--cm-border-strong);
  box-shadow: var(--cm-shadow);
}

.product-card:focus-visible {
  outline: 2px solid var(--cm-primary);
  outline-offset: 2px;
}

.cover {
  position: relative;
  aspect-ratio: 4 / 3;
  overflow: hidden;
  background: var(--cm-primary-softer);
}

.cover img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
  transition: transform 0.45s ease;
}

.product-card:hover .cover img {
  transform: scale(1.05);
}

.cover-fallback {
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 6px;
  color: #9db0a9;
  font-size: 12px;
  background:
    radial-gradient(circle at 30% 20%, rgba(242, 177, 60, 0.14), transparent 55%),
    linear-gradient(135deg, #eef8f3, #f7fbf9);
}

.cover-fallback img {
  width: 46px;
  height: 46px;
  object-fit: contain;
  opacity: 0.85;
  transform: none;
}

.cover-badge {
  position: absolute;
  top: 10px;
  left: 10px;
  padding: 5px 10px;
  backdrop-filter: blur(8px);
  box-shadow: 0 4px 12px rgba(15, 61, 51, 0.1);
}

.cover-badge.sell {
  background: rgba(255, 255, 255, 0.92);
  color: var(--cm-primary-strong);
}

.cover-badge.buy {
  background: rgba(255, 245, 222, 0.95);
  color: var(--cm-accent-strong);
}

.cover-badge.swap {
  background: rgba(236, 242, 255, 0.95);
  color: #2f66e0;
}

.time-chip {
  position: absolute;
  right: 10px;
  bottom: 10px;
  padding: 4px 9px;
  border-radius: 999px;
  background: rgba(10, 35, 29, 0.52);
  color: #fff;
  font-size: 11px;
  font-weight: 600;
  backdrop-filter: blur(6px);
}

.info {
  display: flex;
  flex-direction: column;
  flex: 1;
  padding: 13px 15px 14px;
}

.title {
  margin: 0;
  font-size: 14.5px;
  font-weight: 700;
  line-height: 1.4;
  color: var(--cm-text);
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  min-height: 2.8em;
}

.desc {
  margin: 6px 0 0;
  color: var(--cm-muted);
  font-size: 12px;
  line-height: 1.5;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.price-row {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 8px;
  margin-top: 12px;
}

.price {
  color: var(--cm-price);
  font-size: 22px;
  font-weight: 800;
  line-height: 1;
  letter-spacing: -0.5px;
}

.price small {
  margin-right: 2px;
  font-size: 13px;
  font-weight: 700;
}

.price.negotiable {
  font-size: 16px;
  letter-spacing: 0;
  color: var(--cm-accent-strong);
}

.go {
  width: 28px;
  height: 28px;
  border-radius: 50%;
  display: grid;
  place-items: center;
  color: var(--cm-primary);
  background: var(--cm-primary-soft);
  opacity: 0;
  transform: translateX(-4px);
  transition:
    opacity 0.2s ease,
    transform 0.2s ease;
}

.product-card:hover .go {
  opacity: 1;
  transform: translateX(0);
}

.meta {
  display: flex;
  align-items: center;
  gap: 7px;
  margin-top: 12px;
  padding-top: 10px;
  border-top: 1px dashed var(--cm-border);
  color: var(--cm-muted);
  font-size: 12px;
}

.seller-avatar {
  width: 21px;
  height: 21px;
  border-radius: 50%;
  display: grid;
  place-items: center;
  background: var(--cm-primary-soft);
  color: var(--cm-primary-strong);
  font-size: 11px;
  font-weight: 800;
  flex: none;
}

.seller-name {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

@media (max-width: 640px) {
  .info {
    padding: 10px 11px 12px;
  }

  .title {
    font-size: 13px;
    min-height: 2.7em;
  }

  .desc {
    display: none;
  }

  .price {
    font-size: 18px;
  }

  .price.negotiable {
    font-size: 14px;
  }

  .meta {
    margin-top: 8px;
    padding-top: 8px;
    font-size: 11px;
  }

  .go {
    display: none;
  }
}
</style>
