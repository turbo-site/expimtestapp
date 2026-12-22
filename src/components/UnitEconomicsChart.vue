<script setup>
import { TEXTS } from '../constants/texts'
import { formatMoney, formatPercent } from '../services/moneyService'
import { useAnalyticsStore } from '../stores/analyticsStore'

const store = useAnalyticsStore()

/**
 * Возвращает ширину сегмента юнит-экономики в процентах.
 *
 * @param {number|null} share
 * @returns {string}
 */
function segmentWidth(share) {
  if (!share || share <= 0) {
    return '0%'
  }
  return `${Math.min(share, 100)}%`
}
</script>

<template>
  <article class="surface-card p-5">
    <div class="flex flex-wrap items-center justify-between gap-3">
      <div>
        <h2 class="text-base font-semibold text-ink">{{ TEXTS.chart_unit_economics }}</h2>
        <p class="mt-0.5 text-xs text-muted">{{ TEXTS.chart_unit_hint }}</p>
      </div>
      <div class="flex flex-wrap items-center gap-3 text-xs text-muted">
        <span class="inline-flex items-center gap-1.5">
          <span class="h-2.5 w-2.5 rounded-sm bg-slate-500" /> Себестоимость FIFO
        </span>
        <span class="inline-flex items-center gap-1.5">
          <span class="h-2.5 w-2.5 rounded-sm bg-amber-500" /> Расходы МП
        </span>
        <span class="inline-flex items-center gap-1.5">
          <span class="h-2.5 w-2.5 rounded-sm bg-emerald-600" /> Чистая прибыль
        </span>
      </div>
    </div>

    <div class="mt-4 space-y-3.5">
      <button
        v-for="row in store.reports.by_product"
        :key="row.product_id"
        class="block w-full rounded-xl border p-3 text-left transition"
        :class="store.selected_product_id === row.product_id
          ? 'border-indigo-300 bg-indigo-50/50'
          : 'border-line/80 bg-paper/45 hover:border-slate-300 hover:bg-paper'"
        type="button"
        @click="store.selectProduct(row.product_id)"
      >
        <div class="mb-2 flex flex-wrap items-baseline justify-between gap-2">
          <div class="flex items-center gap-2">
            <span class="rounded bg-slate-200/80 px-1.5 py-0.5 font-mono text-[11px] font-semibold text-slate-700">
              {{ row.sku }}
            </span>
            <span class="text-sm font-semibold text-ink">{{ row.name }}</span>
          </div>
          <div class="tabular flex flex-wrap items-center gap-3 text-xs">
            <span class="text-muted">Выручка: <strong class="text-ink">{{ formatMoney(row.revenue_kop) }}</strong></span>
            <span class="font-semibold text-emerald-700">Прибыль: {{ formatMoney(row.profit_kop) }}</span>
            <span class="rounded-full bg-emerald-100 px-2 py-0.5 text-[11px] font-semibold text-emerald-800">
              {{ formatPercent(row.margin) }}
            </span>
          </div>
        </div>

        <div v-if="row.revenue_kop > 0" class="flex h-3.5 w-full overflow-hidden rounded-full bg-slate-200/70">
          <div
            class="h-full bg-slate-500 transition-all duration-300"
            :style="{ width: segmentWidth(row.cogs_share) }"
            :title="`FIFO COGS: ${formatMoney(row.cogs_kop)} (${formatPercent(row.cogs_share)})`"
          />
          <div
            class="h-full bg-amber-500 transition-all duration-300"
            :style="{ width: segmentWidth(row.expenses_share) }"
            :title="`Расходы МП: ${formatMoney(row.expenses_kop)} (${formatPercent(row.expenses_share)})`"
          />
          <div
            class="h-full transition-all duration-300"
            :class="row.profit_kop >= 0 ? 'bg-emerald-600' : 'bg-rose-600'"
            :style="{ width: segmentWidth(Math.max(row.margin || 0, 0)) }"
            :title="`Чистая прибыль: ${formatMoney(row.profit_kop)} (${formatPercent(row.margin)})`"
          />
        </div>
        <div v-else class="text-xs text-muted">{{ TEXTS.empty_period }}</div>

        <div v-if="row.revenue_kop > 0" class="tabular mt-1.5 flex flex-wrap justify-between gap-2 text-[11px] text-muted">
          <span>FIFO {{ formatPercent(row.cogs_share) }} ({{ formatMoney(row.cogs_kop) }})</span>
          <span>Расходы {{ formatPercent(row.expenses_share) }} ({{ formatMoney(row.expenses_kop) }})</span>
          <span>Прибыль/шт: <strong class="text-ink">{{ formatMoney(row.profit_per_unit_kop) }}</strong></span>
        </div>
      </button>
    </div>
  </article>
</template>
