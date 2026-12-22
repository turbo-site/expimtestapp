<script setup>
import { computed } from 'vue'
import { storeToRefs } from 'pinia'
import { MARKETPLACES } from '../constants/marketplaces'
import { TEXTS } from '../constants/texts'
import { useAnalyticsStore } from '../stores/analyticsStore'

const store = useAnalyticsStore()
const {
  period_from,
  period_to,
  selected_marketplace,
  selected_product_id,
  is_sidebar_collapsed,
  is_mobile_sidebar_open,
} = storeToRefs(store)

const nav_items = [
  { id: 'section-kpi', label: TEXTS.nav_kpi, icon: 'grid' },
  { id: 'section-charts', label: TEXTS.nav_charts, icon: 'chart' },
  { id: 'section-channels', label: TEXTS.nav_channels, icon: 'layers' },
  { id: 'section-products', label: TEXTS.nav_products, icon: 'box' },
  { id: 'section-operations', label: TEXTS.nav_operations, icon: 'list' },
]

const period_presets = [
  { key: 'all', label: TEXTS.preset_all, from: '', to: '' },
  { key: 'core', label: TEXTS.preset_core, from: '2026-11-22', to: '2026-11-25' },
  { key: 'nov', label: TEXTS.preset_november, from: '2026-11-01', to: '2026-11-30' },
]

const active_preset_key = computed(() => {
  const matched = period_presets.find(
    (preset) => preset.from === period_from.value && preset.to === period_to.value,
  )
  return matched ? matched.key : ''
})

/**
 * Применяет пресет периода.
 *
 * @param {string} from_date
 * @param {string} to_date
 * @returns {void}
 */
function applyPreset(from_date, to_date) {
  store.setPeriod(from_date, to_date)
}

/**
 * Обновляет фильтр товара из выпадающего списка.
 *
 * @param {Event} event
 * @returns {void}
 */
function onProductChange(event) {
  const raw_value = event.target.value
  store.selected_product_id = raw_value ? Number(raw_value) : null
}

/**
 * Переходит к разделу дашборда и закрывает мобильную панель.
 *
 * @param {string} section_id
 * @returns {void}
 */
function scrollToSection(section_id) {
  const target = document.getElementById(section_id)
  if (target) {
    target.scrollIntoView({ behavior: 'smooth', block: 'start' })
  }
  store.setMobileSidebar(false)
}

/**
 * Разворачивает боковую панель при клике на иконку фильтров.
 *
 * @returns {void}
 */
function expandForFilters() {
  if (is_sidebar_collapsed.value) {
    store.toggleSidebar()
  }
}

/**
 * Сбрасывает демо-данные после подтверждения пользователя.
 *
 * @returns {Promise<void>}
 */
async function handleResetDemo() {
  if (window.confirm(TEXTS.reset_confirm)) {
    await store.resetDemo()
    store.setMobileSidebar(false)
  }
}
</script>

<template>
  <div
    v-if="is_mobile_sidebar_open"
    class="fixed inset-0 z-30 bg-slate-950/50 backdrop-blur-[2px] lg:hidden"
    @click="store.setMobileSidebar(false)"
  />

  <aside
    class="sidebar-scroll fixed inset-y-0 left-0 z-40 flex flex-col border-r border-sidebar-line bg-sidebar text-slate-100 transition-all duration-200 ease-out lg:sticky lg:top-0 lg:h-screen lg:shrink-0"
    :class="[
      is_sidebar_collapsed ? 'lg:w-[76px]' : 'lg:w-72',
      is_mobile_sidebar_open ? 'translate-x-0 w-72' : '-translate-x-full lg:translate-x-0',
    ]"
  >
    <div
      class="flex border-b border-sidebar-line"
      :class="is_sidebar_collapsed ? 'flex-col items-center gap-2.5 px-2 py-3.5' : 'items-center justify-between px-4 py-4'"
    >
      <div class="flex items-center gap-3 overflow-hidden">
        <div
          class="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-gradient-to-br from-indigo-500 via-violet-500 to-emerald-400 text-sm font-bold text-white shadow-md shadow-indigo-950/40"
        >
          EX
        </div>
        <div v-if="!is_sidebar_collapsed" class="min-w-0">
          <p class="truncate text-sm font-semibold tracking-wide text-white">
            {{ TEXTS.app_name }}
            <span class="ml-1 rounded bg-emerald-500/15 px-1.5 py-0.5 text-[10px] font-medium text-emerald-300">
              {{ TEXTS.app_workspace }}
            </span>
          </p>
          <p class="truncate text-[11px] text-slate-400">Ozon · Wildberries</p>
        </div>
      </div>

      <button
        class="hidden h-8 w-8 shrink-0 items-center justify-center rounded-lg border border-sidebar-line bg-sidebar-surface text-slate-300 transition hover:border-slate-500 hover:text-white lg:flex"
        type="button"
        :title="is_sidebar_collapsed ? TEXTS.sidebar_expand : TEXTS.sidebar_collapse"
        :aria-label="is_sidebar_collapsed ? TEXTS.sidebar_expand : TEXTS.sidebar_collapse"
        @click="store.toggleSidebar()"
      >
        <svg class="h-4 w-4 transition-transform duration-200" :class="is_sidebar_collapsed ? 'rotate-180' : ''" viewBox="0 0 20 20" fill="none">
          <path d="M12.5 5L7.5 10L12.5 15" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" />
        </svg>
      </button>

      <button
        class="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg border border-sidebar-line text-slate-300 hover:text-white lg:hidden"
        type="button"
        :aria-label="TEXTS.close"
        @click="store.setMobileSidebar(false)"
      >
        <svg class="h-4 w-4" viewBox="0 0 20 20" fill="none">
          <path d="M5 5L15 15M15 5L5 15" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" />
        </svg>
      </button>
    </div>

    <div class="sidebar-scroll flex-1 overflow-y-auto px-3 py-4">
      <nav aria-label="Навигация по разделам">
        <p v-if="!is_sidebar_collapsed" class="mb-2 px-2 text-[11px] font-semibold tracking-wider text-slate-400 uppercase">
          {{ TEXTS.sidebar_navigation }}
        </p>
        <ul class="space-y-1">
          <li v-for="item in nav_items" :key="item.id">
            <button
              class="flex w-full items-center gap-3 rounded-xl px-2.5 py-2 text-left text-sm text-slate-300 transition hover:bg-sidebar-surface hover:text-white"
              :class="is_sidebar_collapsed ? 'justify-center px-0' : ''"
              type="button"
              :title="item.label"
              @click="scrollToSection(item.id)"
            >
              <svg v-if="item.icon === 'grid'" class="h-4 w-4 shrink-0 text-indigo-400" viewBox="0 0 20 20" fill="none">
                <rect x="3" y="3" width="6" height="6" rx="1.5" stroke="currentColor" stroke-width="1.6" />
                <rect x="11" y="3" width="6" height="6" rx="1.5" stroke="currentColor" stroke-width="1.6" />
                <rect x="3" y="11" width="6" height="6" rx="1.5" stroke="currentColor" stroke-width="1.6" />
                <rect x="11" y="11" width="6" height="6" rx="1.5" stroke="currentColor" stroke-width="1.6" />
              </svg>
              <svg v-else-if="item.icon === 'chart'" class="h-4 w-4 shrink-0 text-emerald-400" viewBox="0 0 20 20" fill="none">
                <path d="M4 15V9M8.5 15V5M13 15V11M17 15V7" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" />
              </svg>
              <svg v-else-if="item.icon === 'layers'" class="h-4 w-4 shrink-0 text-amber-400" viewBox="0 0 20 20" fill="none">
                <path d="M10 3L17 7L10 11L3 7L10 3Z" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" />
                <path d="M3 11L10 15L17 11" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" />
              </svg>
              <svg v-else-if="item.icon === 'box'" class="h-4 w-4 shrink-0 text-sky-400" viewBox="0 0 20 20" fill="none">
                <path d="M4 6.5L10 3.5L16 6.5V13.5L10 16.5L4 13.5V6.5Z" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" />
                <path d="M10 10V16.5M4 6.5L10 10L16 6.5" stroke="currentColor" stroke-width="1.4" />
              </svg>
              <svg v-else class="h-4 w-4 shrink-0 text-rose-400" viewBox="0 0 20 20" fill="none">
                <path d="M4 6H16M4 10H16M4 14H11" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" />
              </svg>
              <span v-if="!is_sidebar_collapsed" class="truncate">{{ item.label }}</span>
            </button>
          </li>
        </ul>
      </nav>

      <div class="my-4 border-t border-sidebar-line" />

      <div v-if="is_sidebar_collapsed" class="flex flex-col items-center gap-2">
        <button
          class="relative flex h-10 w-10 items-center justify-center rounded-xl border border-sidebar-line bg-sidebar-surface text-slate-200 transition hover:border-indigo-400 hover:text-white"
          type="button"
          :title="TEXTS.sidebar_filters"
          @click="expandForFilters"
        >
          <svg class="h-4 w-4" viewBox="0 0 20 20" fill="none">
            <path d="M3 5H17L12 11V16L8 14V11L3 5Z" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" />
          </svg>
          <span
            v-if="store.active_filters_count"
            class="absolute -top-1 -right-1 flex h-4 min-w-4 items-center justify-center rounded-full bg-emerald-500 px-1 text-[10px] font-bold text-slate-950"
          >
            {{ store.active_filters_count }}
          </span>
        </button>
      </div>

      <section v-else class="space-y-4 rounded-2xl border border-sidebar-line bg-sidebar-surface/75 p-3.5">
        <div class="flex items-center justify-between">
          <p class="text-[11px] font-semibold tracking-wider text-slate-300 uppercase">
            {{ TEXTS.sidebar_filters }}
          </p>
          <span
            v-if="store.active_filters_count"
            class="rounded-full bg-indigo-500/20 px-2 py-0.5 text-[11px] font-semibold text-indigo-300"
          >
            {{ store.active_filters_count }}
          </span>
        </div>

        <div class="space-y-2">
          <p class="text-xs font-medium text-slate-400">{{ TEXTS.period_label }}</p>
          <div class="grid grid-cols-1 gap-2">
            <label class="block text-[11px] text-slate-400">
              {{ TEXTS.period_from }}
              <input
                v-model="period_from"
                class="mt-1 block w-full rounded-lg border border-sidebar-line bg-sidebar px-2.5 py-1.5 text-xs text-slate-100 outline-none focus:border-indigo-400"
                type="date"
                aria-label="Начало периода"
              >
            </label>
            <label class="block text-[11px] text-slate-400">
              {{ TEXTS.period_to }}
              <input
                v-model="period_to"
                class="mt-1 block w-full rounded-lg border border-sidebar-line bg-sidebar px-2.5 py-1.5 text-xs text-slate-100 outline-none focus:border-indigo-400"
                type="date"
                aria-label="Конец периода"
              >
            </label>
          </div>
          <div class="flex flex-wrap gap-1.5 pt-1">
            <button
              v-for="preset in period_presets"
              :key="preset.key"
              class="rounded-lg px-2 py-1 text-[11px] font-medium transition"
              :class="active_preset_key === preset.key
                ? 'bg-indigo-500 text-white shadow-sm'
                : 'border border-sidebar-line bg-sidebar text-slate-300 hover:border-slate-500 hover:text-white'"
              type="button"
              @click="applyPreset(preset.from, preset.to)"
            >
              {{ preset.label }}
            </button>
          </div>
        </div>

        <div class="space-y-2 border-t border-sidebar-line/80 pt-3">
          <p class="text-xs font-medium text-slate-400">{{ TEXTS.marketplace_filter }}</p>
          <div class="grid grid-cols-3 gap-1.5">
            <button
              class="rounded-lg px-2 py-1.5 text-xs font-medium transition"
              :class="!selected_marketplace
                ? 'bg-white text-slate-900 shadow-sm'
                : 'border border-sidebar-line bg-sidebar text-slate-300 hover:text-white'"
              type="button"
              @click="store.selected_marketplace = ''"
            >
              Все
            </button>
            <button
              v-for="mp in MARKETPLACES"
              :key="mp.id"
              class="flex items-center justify-center gap-1.5 rounded-lg px-2 py-1.5 text-xs font-medium transition"
              :class="selected_marketplace === mp.id
                ? 'bg-white text-slate-900 shadow-sm'
                : 'border border-sidebar-line bg-sidebar text-slate-300 hover:text-white'"
              type="button"
              @click="store.selectMarketplace(mp.id)"
            >
              <span class="h-2 w-2 rounded-full" :style="{ backgroundColor: mp.color }" />
              <span>{{ mp.short_label }}</span>
            </button>
          </div>
        </div>

        <div class="space-y-1.5 border-t border-sidebar-line/80 pt-3">
          <label class="block text-xs font-medium text-slate-400">
            {{ TEXTS.product_filter }}
            <select
              :value="selected_product_id || ''"
              class="mt-1.5 block w-full rounded-lg border border-sidebar-line bg-sidebar px-2.5 py-1.5 text-xs text-slate-100 outline-none focus:border-indigo-400"
              @change="onProductChange"
            >
              <option value="">{{ TEXTS.product_all }}</option>
              <option v-for="product in store.products" :key="product.id" :value="product.id">
                {{ product.sku }} · {{ product.name }}
              </option>
            </select>
          </label>
        </div>

        <button
          v-if="store.active_filters_count"
          class="w-full rounded-lg border border-indigo-400/40 bg-indigo-500/15 px-3 py-1.5 text-xs font-medium text-indigo-200 transition hover:bg-indigo-500/25"
          type="button"
          @click="store.clearAllFilters()"
        >
          {{ TEXTS.clear_all_filters }}
        </button>
      </section>
    </div>

    <div class="border-t border-sidebar-line p-3">
      <div v-if="!is_sidebar_collapsed" class="mb-2.5 flex items-center justify-between px-1 text-[11px] text-slate-400">
        <span class="inline-flex items-center gap-1.5">
          <span class="h-2 w-2 rounded-full bg-emerald-400" />
          SQLite активна
        </span>
        <span class="tabular">{{ store.products.length }} SKU · {{ store.sales.length }} прод.</span>
      </div>
      <button
        class="flex w-full items-center justify-center gap-2 rounded-xl border border-sidebar-line bg-sidebar-surface px-3 py-2 text-xs font-medium text-slate-200 transition hover:border-rose-400/50 hover:bg-rose-500/15 hover:text-rose-200"
        type="button"
        :title="TEXTS.reset_demo"
        @click="handleResetDemo"
      >
        <svg class="h-3.5 w-3.5 shrink-0" viewBox="0 0 20 20" fill="none">
          <path d="M4.5 10A5.5 5.5 0 1 1 6.1 13.9M4.5 10V6.5M4.5 10H8" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" />
        </svg>
        <span v-if="!is_sidebar_collapsed">{{ TEXTS.reset_demo }}</span>
      </button>
    </div>
  </aside>
</template>
