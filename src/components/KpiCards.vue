<script setup>
import { computed } from 'vue'
import { MARKETPLACES } from '../constants/marketplaces'
import { TEXTS } from '../constants/texts'
import { formatCount, formatMoney, formatPercent } from '../services/moneyService'
import { useAnalyticsStore } from '../stores/analyticsStore'

const store = useAnalyticsStore()

const summary = computed(() => store.reports.summary)

const ozon_share = computed(() => {
  const row = store.reports.by_marketplace.find((item) => item.marketplace === 'ozon')
  return row?.revenue_share || 0
})

const wb_share = computed(() => {
  const row = store.reports.by_marketplace.find((item) => item.marketplace === 'wb')
  return row?.revenue_share || 0
})

const secondary_metrics = computed(() => [
  {
    key: 'gross',
    label: TEXTS.kpi_gross_profit,
    value: formatMoney(summary.value.gross_profit_kop),
    sub: `${TEXTS.kpi_gross_margin}: ${formatPercent(summary.value.gross_margin)}`,
    accent_class: 'border-l-teal-500',
    badge_class: 'bg-teal-50 text-teal-800',
  },
  {
    key: 'cogs',
    label: TEXTS.kpi_cogs,
    value: formatMoney(summary.value.cogs_kop),
    sub: `${formatPercent(summary.value.cogs_share)} от выручки`,
    accent_class: 'border-l-slate-500',
    badge_class: 'bg-slate-100 text-slate-700',
  },
  {
    key: 'expenses',
    label: TEXTS.kpi_expenses,
    value: formatMoney(summary.value.expenses_kop),
    sub: `${formatPercent(summary.value.expenses_share)} от выручки`,
    accent_class: 'border-l-amber-500',
    badge_class: 'bg-amber-50 text-amber-800',
  },
  {
    key: 'drr',
    label: TEXTS.kpi_drr,
    value: formatPercent(summary.value.drr),
    sub: `Реклама: ${formatMoney(summary.value.expenses.ads)}`,
    accent_class: 'border-l-rose-500',
    badge_class: 'bg-rose-50 text-rose-700',
  },
  {
    key: 'profit_unit',
    label: TEXTS.kpi_profit_per_unit,
    value: formatMoney(summary.value.profit_per_unit_kop),
    sub: `Продано: ${formatCount(summary.value.units_sold)} шт.`,
    accent_class: 'border-l-indigo-500',
    badge_class: 'bg-indigo-50 text-indigo-700',
  },
  {
    key: 'stock',
    label: TEXTS.kpi_stock_value,
    value: formatMoney(summary.value.stock_value_kop),
    sub: `На складе: ${formatCount(summary.value.stock_units)} шт.`,
    accent_class: 'border-l-emerald-500',
    badge_class: 'bg-emerald-50 text-emerald-700',
  },
])
</script>

<template>
  <section id="section-kpi" class="space-y-3.5 scroll-mt-4">
    <div class="grid gap-4 lg:grid-cols-2">
      <article
        class="relative overflow-hidden rounded-2xl bg-gradient-to-br from-emerald-950 via-teal-900 to-emerald-800 p-5 text-white shadow-md shadow-emerald-950/15"
      >
        <div class="flex items-start justify-between gap-3">
          <div>
            <p class="text-xs font-semibold tracking-wider text-emerald-200/90 uppercase">
              {{ TEXTS.kpi_profit }}
            </p>
            <p class="tabular mt-2 text-3xl font-bold tracking-tight sm:text-4xl">
              {{ formatMoney(summary.net_profit_kop) }}
            </p>
          </div>
          <div class="flex flex-col items-end gap-1.5">
            <span class="tabular rounded-full bg-white/15 px-3 py-1 text-xs font-semibold text-emerald-50 backdrop-blur-xs">
              Маржа {{ formatPercent(summary.net_margin) }}
            </span>
            <span class="tabular text-xs text-emerald-200/85">
              {{ TEXTS.kpi_roi_cogs }}: {{ formatPercent(summary.roi_on_cogs) }}
            </span>
          </div>
        </div>

        <div class="mt-5 grid grid-cols-3 gap-2 border-t border-white/15 pt-3.5 text-xs">
          <div>
            <p class="text-emerald-200/75">Валовая</p>
            <p class="tabular mt-0.5 font-semibold text-white">{{ formatMoney(summary.gross_profit_kop) }}</p>
          </div>
          <div>
            <p class="text-emerald-200/75">FIFO COGS</p>
            <p class="tabular mt-0.5 font-semibold text-white">{{ formatMoney(summary.cogs_kop) }}</p>
          </div>
          <div>
            <p class="text-emerald-200/75">Расходы МП</p>
            <p class="tabular mt-0.5 font-semibold text-amber-200">{{ formatMoney(summary.expenses_kop) }}</p>
          </div>
        </div>
      </article>

      <article
        class="relative overflow-hidden rounded-2xl bg-gradient-to-br from-slate-900 via-indigo-950 to-indigo-800 p-5 text-white shadow-md shadow-indigo-950/15"
      >
        <div class="flex items-start justify-between gap-3">
          <div>
            <p class="text-xs font-semibold tracking-wider text-indigo-200/90 uppercase">
              {{ TEXTS.kpi_revenue }}
            </p>
            <p class="tabular mt-2 text-3xl font-bold tracking-tight sm:text-4xl">
              {{ formatMoney(summary.revenue_kop) }}
            </p>
          </div>
          <div class="flex flex-col items-end gap-1.5">
            <span class="tabular rounded-full bg-white/15 px-3 py-1 text-xs font-semibold text-indigo-50 backdrop-blur-xs">
              Ср. чек {{ formatMoney(summary.avg_check_kop) }}
            </span>
            <span class="tabular text-xs text-indigo-200/85">
              {{ formatCount(summary.sales_count) }} заказ(а) · {{ formatCount(summary.units_sold) }} шт.
            </span>
          </div>
        </div>

        <div class="mt-5 border-t border-white/15 pt-3.5">
          <div class="mb-1.5 flex items-center justify-between text-xs text-indigo-100/90">
            <span class="inline-flex items-center gap-1.5">
              <span class="h-2 w-2 rounded-full bg-sky-400" />
              {{ MARKETPLACES.ozon.label }} {{ formatPercent(ozon_share) }}
            </span>
            <span class="inline-flex items-center gap-1.5">
              <span class="h-2 w-2 rounded-full bg-fuchsia-400" />
              {{ MARKETPLACES.wb.label }} {{ formatPercent(wb_share) }}
            </span>
          </div>
          <div class="flex h-2.5 w-full overflow-hidden rounded-full bg-white/15">
            <div class="h-full bg-sky-400 transition-all duration-300" :style="{ width: `${ozon_share}%` }" />
            <div class="h-full bg-fuchsia-400 transition-all duration-300" :style="{ width: `${wb_share}%` }" />
          </div>
        </div>
      </article>
    </div>

    <div class="grid gap-3 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6">
      <article
        v-for="item in secondary_metrics"
        :key="item.key"
        class="surface-card border-l-4 p-3.5 transition hover:-translate-y-0.5"
        :class="item.accent_class"
      >
        <p class="text-xs font-medium text-muted">{{ item.label }}</p>
        <p class="tabular mt-1.5 text-xl font-bold text-ink">{{ item.value }}</p>
        <p class="tabular mt-1.5 inline-block rounded-md px-2 py-0.5 text-[11px] font-medium" :class="item.badge_class">
          {{ item.sub }}
        </p>
      </article>
    </div>
  </section>
</template>
