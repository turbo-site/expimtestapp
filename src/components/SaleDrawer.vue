<script setup>
import { computed, onMounted, onUnmounted } from 'vue'
import { EXPENSE_KINDS } from '../constants/expenses'
import { MARKETPLACES } from '../constants/marketplaces'
import { TEXTS } from '../constants/texts'
import { formatMoney, formatPercent } from '../services/moneyService'
import { useAnalyticsStore } from '../stores/analyticsStore'

const store = useAnalyticsStore()

const anatomy_shares = computed(() => {
  const details = store.sale_details
  if (!details || !details.revenue_kop) {
    return { cogs: 0, expenses: 0, profit: 0 }
  }
  return {
    cogs: Math.round((details.cogs_kop / details.revenue_kop) * 10000) / 100,
    expenses: Math.round((details.expenses_kop / details.revenue_kop) * 10000) / 100,
    profit: Math.max(Math.round((details.profit_kop / details.revenue_kop) * 10000) / 100, 0),
  }
})

/**
 * Считает долю статьи расхода от выручки конкретной продажи.
 *
 * @param {number} amount_kop
 * @returns {number|null}
 */
function shareOfSaleRevenue(amount_kop) {
  const revenue_kop = store.sale_details?.revenue_kop
  if (!revenue_kop) {
    return null
  }
  return Math.round((amount_kop / revenue_kop) * 10000) / 100
}

/**
 * Закрывает панель по Escape.
 *
 * @param {KeyboardEvent} event
 * @returns {void}
 */
function onKeydown(event) {
  if (event.key === 'Escape') {
    store.selectSale(null)
  }
}

onMounted(() => window.addEventListener('keydown', onKeydown))
onUnmounted(() => window.removeEventListener('keydown', onKeydown))
</script>

<template>
  <div
    v-if="store.sale_details"
    class="fixed inset-0 z-50 flex justify-end bg-slate-950/45 backdrop-blur-[2px]"
    @click.self="store.selectSale(null)"
  >
    <aside class="flex h-full w-full max-w-lg flex-col bg-card shadow-2xl">
      <div class="flex items-start justify-between gap-3 border-b border-line bg-paper/60 px-6 py-5">
        <div>
          <div class="flex items-center gap-2">
            <span class="text-xs font-semibold tracking-wider text-muted uppercase">{{ TEXTS.sale_details }}</span>
            <span
              class="rounded-full border px-2 py-0.5 text-[11px] font-semibold"
              :class="MARKETPLACES[store.sale_details.sale.marketplace].badge_class"
            >
              {{ MARKETPLACES[store.sale_details.sale.marketplace].label }}
            </span>
          </div>
          <h2 class="mt-1.5 text-lg font-bold text-ink">
            {{ store.sale_details.product?.name }}
          </h2>
          <p class="tabular mt-0.5 text-xs text-muted">
            {{ store.sale_details.sale.sale_date }} · {{ store.sale_details.sale.qty }} шт × {{ formatMoney(store.sale_details.sale.unit_price_kop) }}
          </p>
        </div>
        <button
          class="rounded-xl border border-line bg-card px-3 py-1.5 text-xs font-semibold text-ink hover:bg-paper"
          type="button"
          @click="store.selectSale(null)"
        >
          {{ TEXTS.close }}
        </button>
      </div>

      <div class="flex-1 space-y-6 overflow-y-auto px-6 py-5">
        <div class="grid grid-cols-2 gap-2.5 sm:grid-cols-4">
          <div class="rounded-xl border border-line bg-paper/60 p-3">
            <p class="text-[11px] text-muted">{{ TEXTS.revenue }}</p>
            <p class="tabular mt-1 text-sm font-bold text-ink">{{ formatMoney(store.sale_details.revenue_kop) }}</p>
          </div>
          <div class="rounded-xl border border-line bg-paper/60 p-3">
            <p class="text-[11px] text-muted">{{ TEXTS.cogs }}</p>
            <p class="tabular mt-1 text-sm font-bold text-slate-700">{{ formatMoney(store.sale_details.cogs_kop) }}</p>
          </div>
          <div class="rounded-xl border border-line bg-paper/60 p-3">
            <p class="text-[11px] text-muted">{{ TEXTS.expenses }}</p>
            <p class="tabular mt-1 text-sm font-bold text-amber-800">{{ formatMoney(store.sale_details.expenses_kop) }}</p>
          </div>
          <div class="rounded-xl border border-emerald-200 bg-emerald-50 p-3">
            <p class="text-[11px] text-emerald-700">{{ TEXTS.profit }}</p>
            <p class="tabular mt-1 text-sm font-bold text-emerald-900">{{ formatMoney(store.sale_details.profit_kop) }}</p>
          </div>
        </div>

        <section>
          <div class="mb-1.5 flex items-center justify-between text-xs text-muted">
            <span class="font-medium text-ink">Анатомия чека</span>
            <span class="tabular font-semibold text-emerald-700">Маржа {{ formatPercent(store.sale_details.margin) }}</span>
          </div>
          <div class="flex h-3 w-full overflow-hidden rounded-full bg-slate-200">
            <div class="bg-slate-500" :style="{ width: `${anatomy_shares.cogs}%` }" />
            <div class="bg-amber-500" :style="{ width: `${anatomy_shares.expenses}%` }" />
            <div class="bg-emerald-600" :style="{ width: `${anatomy_shares.profit}%` }" />
          </div>
          <div class="tabular mt-1.5 flex justify-between text-[11px] text-muted">
            <span>FIFO {{ formatPercent(anatomy_shares.cogs) }}</span>
            <span>Расходы {{ formatPercent(anatomy_shares.expenses) }}</span>
            <span>Прибыль {{ formatPercent(anatomy_shares.profit) }}</span>
          </div>
        </section>

        <section>
          <h3 class="text-xs font-semibold tracking-wider text-muted uppercase">{{ TEXTS.fifo_layers }}</h3>
          <ul class="mt-2.5 space-y-2 text-sm">
            <li
              v-for="layer in store.sale_details.layers"
              :key="`${layer.sale_id}-${layer.purchase_id}`"
              class="flex items-center justify-between rounded-xl border border-line bg-paper/55 px-3.5 py-2.5"
            >
              <div>
                <p class="font-semibold text-ink">{{ layer.doc_no }}</p>
                <p class="text-xs text-muted">Закупка от {{ layer.purchase_date }}</p>
              </div>
              <div class="tabular text-right">
                <p class="font-semibold text-ink">{{ formatMoney(layer.amount_kop) }}</p>
                <p class="text-xs text-muted">{{ layer.qty }} шт × {{ formatMoney(layer.unit_cost_kop) }}</p>
              </div>
            </li>
          </ul>
        </section>

        <section>
          <h3 class="text-xs font-semibold tracking-wider text-muted uppercase">{{ TEXTS.expenses }}</h3>
          <ul class="mt-2.5 space-y-2 text-sm">
            <li
              v-for="expense in store.sale_details.expenses"
              :key="expense.id"
              class="flex items-center justify-between rounded-xl border border-line/70 px-3.5 py-2"
            >
              <span class="inline-flex items-center gap-2">
                <span class="h-2.5 w-2.5 rounded-full" :style="{ backgroundColor: EXPENSE_KINDS[expense.kind].color }" />
                <span>{{ EXPENSE_KINDS[expense.kind].label }}</span>
              </span>
              <span class="tabular font-medium text-ink">
                {{ formatMoney(expense.amount_kop) }}
                <span class="ml-1 text-xs text-muted">({{ formatPercent(shareOfSaleRevenue(expense.amount_kop)) }})</span>
              </span>
            </li>
          </ul>
        </section>

        <dl class="space-y-2 border-t border-line pt-4 text-sm">
          <div class="flex justify-between">
            <dt class="text-muted">{{ TEXTS.gross_profit }}</dt>
            <dd class="tabular font-medium">{{ formatMoney(store.sale_details.gross_profit_kop) }}</dd>
          </div>
          <div class="flex justify-between text-base font-bold text-ink">
            <dt>{{ TEXTS.profit }}</dt>
            <dd class="tabular text-emerald-700">{{ formatMoney(store.sale_details.profit_kop) }}</dd>
          </div>
        </dl>
      </div>
    </aside>
  </div>
</template>
