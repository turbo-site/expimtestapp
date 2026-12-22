<script setup>
import { EXPENSE_KINDS } from '../constants/expenses'
import { MARKETPLACES } from '../constants/marketplaces'
import { TEXTS } from '../constants/texts'
import { formatCount, formatMoney, formatPercent } from '../services/moneyService'
import { useAnalyticsStore } from '../stores/analyticsStore'

const store = useAnalyticsStore()

/**
 * Считает процент статьи расхода от общих расходов площадки.
 *
 * @param {number} amount_kop
 * @param {number} total_kop
 * @returns {string}
 */
function expenseShareWidth(amount_kop, total_kop) {
  if (!total_kop || !amount_kop) {
    return '0%'
  }
  return `${Math.max((amount_kop / total_kop) * 100, 3)}%`
}
</script>

<template>
  <article class="surface-card flex flex-col p-5">
    <div class="flex items-start justify-between gap-2">
      <div>
        <h2 class="text-base font-semibold text-ink">{{ TEXTS.table_marketplaces }}</h2>
        <p class="mt-0.5 text-xs text-muted">{{ TEXTS.table_marketplaces_hint }}</p>
      </div>
      <button
        v-if="store.selected_marketplace"
        class="text-xs font-semibold text-accent hover:underline"
        type="button"
        @click="store.selectMarketplace(store.selected_marketplace)"
      >
        {{ TEXTS.clear_filter }}
      </button>
    </div>

    <div class="mt-4 flex flex-1 flex-col gap-3.5">
      <button
        v-for="row in store.reports.by_marketplace"
        :key="row.marketplace"
        class="group relative overflow-hidden rounded-2xl border p-4 text-left transition"
        :class="store.selected_marketplace === row.marketplace
          ? 'border-indigo-400 bg-indigo-50/40 ring-2 ring-indigo-500/20'
          : 'border-line bg-paper/40 hover:border-slate-300 hover:bg-paper/80'"
        type="button"
        @click="store.selectMarketplace(row.marketplace)"
      >
        <div
          class="absolute inset-x-0 top-0 h-1 bg-gradient-to-r"
          :class="MARKETPLACES[row.marketplace].accent_bar_class"
        />

        <div class="flex items-center justify-between gap-2">
          <div class="flex items-center gap-2.5">
            <span
              class="inline-flex h-7 w-7 items-center justify-center rounded-lg text-xs font-bold text-white"
              :style="{ backgroundColor: MARKETPLACES[row.marketplace].color }"
            >
              {{ MARKETPLACES[row.marketplace].short_label }}
            </span>
            <div>
              <p class="text-sm font-bold text-ink">{{ MARKETPLACES[row.marketplace].label }}</p>
              <p class="tabular text-[11px] text-muted">
                {{ formatCount(row.sales_count) }} заказ(а) · {{ formatCount(row.qty_sold) }} шт · ср. чек {{ formatMoney(row.avg_check_kop) }}
              </p>
            </div>
          </div>

          <div class="text-right">
            <span class="tabular rounded-full border px-2.5 py-0.5 text-xs font-semibold" :class="MARKETPLACES[row.marketplace].badge_class">
              Доля {{ formatPercent(row.revenue_share) }}
            </span>
          </div>
        </div>

        <div class="mt-3.5 grid grid-cols-3 gap-2 rounded-xl bg-card p-2.5 text-xs shadow-2xs">
          <div>
            <p class="text-[11px] text-muted">{{ TEXTS.revenue }}</p>
            <p class="tabular mt-0.5 font-bold text-ink">{{ formatMoney(row.revenue_kop) }}</p>
          </div>
          <div>
            <p class="text-[11px] text-muted">{{ TEXTS.profit }}</p>
            <p class="tabular mt-0.5 font-bold" :class="row.profit_kop >= 0 ? 'text-emerald-700' : 'text-danger'">
              {{ formatMoney(row.profit_kop) }}
            </p>
          </div>
          <div class="text-right">
            <p class="text-[11px] text-muted">{{ TEXTS.margin }} / ДРР</p>
            <p class="tabular mt-0.5 font-semibold text-ink">
              {{ formatPercent(row.margin) }}
              <span class="text-rose-600">/ {{ formatPercent(row.drr) }}</span>
            </p>
          </div>
        </div>

        <div class="mt-3">
          <div class="mb-1.5 flex h-2 w-full overflow-hidden rounded-full bg-slate-200/80">
            <div
              v-for="kind in Object.values(EXPENSE_KINDS)"
              :key="kind.id"
              class="h-full"
              :style="{
                width: expenseShareWidth(row.expenses[kind.id], row.expenses_kop),
                backgroundColor: kind.color,
              }"
              :title="`${kind.label}: ${formatMoney(row.expenses[kind.id])}`"
            />
          </div>
          <div class="tabular flex flex-wrap items-center justify-between gap-x-3 gap-y-1 text-[11px] text-muted">
            <span>Комиссия: <strong class="text-ink">{{ formatMoney(row.expenses.commission) }}</strong></span>
            <span>Логистика: <strong class="text-ink">{{ formatMoney(row.expenses.logistics) }}</strong></span>
            <span>Реклама: <strong class="text-ink">{{ formatMoney(row.expenses.ads) }}</strong></span>
            <span>FIFO: <strong class="text-ink">{{ formatMoney(row.cogs_kop) }}</strong></span>
          </div>
        </div>
      </button>
    </div>
  </article>
</template>
