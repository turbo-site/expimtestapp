<script setup>
import { computed } from 'vue'
import { MARKETPLACES } from '../constants/marketplaces'
import { TEXTS } from '../constants/texts'
import { formatMoney } from '../services/moneyService'
import { useAnalyticsStore } from '../stores/analyticsStore'

const emit = defineEmits(['open-operation'])
const store = useAnalyticsStore()

const selected_product_name = computed(() => {
  if (!store.selected_product_id) {
    return ''
  }
  return store.products.find((item) => item.id === store.selected_product_id)?.name || ''
})

const period_label = computed(() => {
  if (!store.period_from && !store.period_to) {
    return ''
  }
  return `${store.period_from || '…'} — ${store.period_to || '…'}`
})
</script>

<template>
  <header class="flex flex-col gap-3 pb-1 sm:flex-row sm:items-center sm:justify-between">
    <div class="flex items-start gap-3">
      <button
        class="relative mt-0.5 flex h-10 w-10 shrink-0 items-center justify-center rounded-xl border border-line bg-card text-ink shadow-xs lg:hidden"
        type="button"
        :aria-label="TEXTS.sidebar_open_filters"
        @click="store.setMobileSidebar(true)"
      >
        <svg class="h-5 w-5" viewBox="0 0 20 20" fill="none">
          <path d="M3 5H17M3 10H17M3 15H12" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" />
        </svg>
        <span
          v-if="store.active_filters_count"
          class="absolute -top-1 -right-1 flex h-4 min-w-4 items-center justify-center rounded-full bg-accent px-1 text-[10px] font-bold text-white"
        >
          {{ store.active_filters_count }}
        </span>
      </button>

      <div>
        <div class="flex flex-wrap items-center gap-2">
          <h1 class="text-xl font-bold tracking-tight text-ink sm:text-2xl">
            {{ TEXTS.workspace_heading }}
          </h1>
          <span class="rounded-full border border-emerald-200 bg-emerald-50 px-2.5 py-0.5 text-xs font-medium text-emerald-700">
            FIFO учёт
          </span>
        </div>
        <p class="mt-0.5 text-xs text-muted sm:text-sm">{{ TEXTS.app_subtitle }}</p>
      </div>
    </div>

    <div class="flex flex-wrap items-center gap-2.5">
      <div class="flex items-center gap-2 rounded-xl border border-line bg-card px-3 py-2 text-xs shadow-xs">
        <span class="h-2 w-2 rounded-full bg-amber-500" />
        <span class="text-muted">Склад:</span>
        <span class="tabular font-semibold text-ink">
          {{ store.reports.summary.stock_units }} шт · {{ formatMoney(store.reports.summary.stock_value_kop) }}
        </span>
      </div>

      <button
        class="inline-flex items-center gap-1.5 rounded-xl bg-accent px-3.5 py-2 text-xs font-semibold text-white shadow-sm shadow-indigo-900/15 transition hover:bg-indigo-700"
        type="button"
        @click="emit('open-operation')"
      >
        <svg class="h-3.5 w-3.5" viewBox="0 0 16 16" fill="none">
          <path d="M8 3V13M3 8H13" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" />
        </svg>
        {{ TEXTS.quick_add_op }}
      </button>
    </div>
  </header>

  <div v-if="store.active_filters_count" class="flex flex-wrap items-center gap-2">
    <span
      v-if="period_label"
      class="inline-flex items-center gap-1.5 rounded-full border border-indigo-200 bg-indigo-50 px-3 py-1 text-xs font-medium text-indigo-800"
    >
      <span>{{ TEXTS.filter_period }}: {{ period_label }}</span>
      <button class="text-indigo-500 hover:text-indigo-900" type="button" @click="store.setPeriod('', '')">×</button>
    </span>

    <span
      v-if="store.selected_marketplace"
      class="inline-flex items-center gap-1.5 rounded-full border px-3 py-1 text-xs font-medium"
      :class="MARKETPLACES[store.selected_marketplace].badge_class"
    >
      <span>{{ TEXTS.filter_marketplace }}: {{ MARKETPLACES[store.selected_marketplace].label }}</span>
      <button class="opacity-70 hover:opacity-100" type="button" @click="store.selectMarketplace(store.selected_marketplace)">×</button>
    </span>

    <span
      v-if="selected_product_name"
      class="inline-flex items-center gap-1.5 rounded-full border border-emerald-200 bg-emerald-50 px-3 py-1 text-xs font-medium text-emerald-800"
    >
      <span>{{ TEXTS.filter_product }}: {{ selected_product_name }}</span>
      <button class="text-emerald-600 hover:text-emerald-950" type="button" @click="store.selectProduct(store.selected_product_id)">×</button>
    </span>

    <button
      class="text-xs font-medium text-muted underline-offset-2 hover:text-ink hover:underline"
      type="button"
      @click="store.clearAllFilters()"
    >
      {{ TEXTS.clear_all_filters }}
    </button>
  </div>
</template>
