<script setup>
import { computed } from 'vue'
import { TEXTS } from '../constants/texts'
import { formatMoney } from '../services/moneyService'
import { useAnalyticsStore } from '../stores/analyticsStore'

const store = useAnalyticsStore()

const stock_groups = computed(() => {
  const source_products = store.selected_product_id
    ? store.products.filter((item) => item.id === store.selected_product_id)
    : store.products

  return source_products.map((product) => {
    const batches = store.reports.stock
      .filter((row) => row.product_id === product.id)
      .map((row) => ({
        ...row,
        consumed_qty: row.qty - row.remaining_qty,
        remaining_pct: row.qty ? Math.round((row.remaining_qty / row.qty) * 100) : 0,
        value_kop: row.remaining_qty * row.unit_cost_kop,
      }))
    const qty = batches.reduce((total_qty, row) => total_qty + row.remaining_qty, 0)
    const value_kop = batches.reduce((total_kop, row) => total_kop + row.value_kop, 0)
    const avg_cost_kop = qty ? Math.round(value_kop / qty) : null

    return {
      product,
      batches,
      qty,
      value_kop,
      avg_cost_kop,
    }
  })
})
</script>

<template>
  <article class="surface-card flex flex-col p-5">
    <div class="flex flex-wrap items-start justify-between gap-2">
      <div>
        <h2 class="text-base font-semibold text-ink">{{ TEXTS.stock_title }}</h2>
        <p class="mt-0.5 text-xs text-muted">{{ TEXTS.stock_hint }}</p>
      </div>
      <div class="tabular rounded-xl bg-amber-50 px-3 py-1.5 text-xs font-semibold text-amber-900">
        Итого: {{ store.reports.summary.stock_units }} шт · {{ formatMoney(store.reports.summary.stock_value_kop) }}
      </div>
    </div>

    <div class="mt-4 grid flex-1 gap-3 sm:grid-cols-2 lg:grid-cols-1 xl:grid-cols-2">
      <section
        v-for="group in stock_groups"
        :key="group.product.id"
        class="flex flex-col justify-between rounded-2xl border border-line bg-paper/55 p-4"
      >
        <div>
          <div class="flex items-start justify-between gap-2">
            <div>
              <span class="rounded bg-white px-1.5 py-0.5 font-mono text-[10px] font-semibold text-slate-600 shadow-2xs">
                {{ group.product.sku }}
              </span>
              <h3 class="mt-1 text-sm font-semibold text-ink">{{ group.product.name }}</h3>
            </div>
            <div class="shrink-0 text-right">
              <p class="tabular whitespace-nowrap text-sm font-bold text-ink">{{ formatMoney(group.value_kop) }}</p>
              <p class="tabular whitespace-nowrap text-[11px] text-muted">
                {{ group.qty }} шт · ср. {{ formatMoney(group.avg_cost_kop) }}
              </p>
            </div>
          </div>

          <ul class="mt-3.5 space-y-2.5">
            <li
              v-for="batch in group.batches"
              :key="batch.id"
              class="rounded-xl border border-line/80 bg-card p-2.5 text-xs"
            >
              <div class="flex items-center justify-between gap-2">
                <span class="font-medium text-ink">
                  {{ batch.doc_no || TEXTS.batch }}
                  <span class="text-muted">· {{ batch.purchase_date }}</span>
                </span>
                <span class="tabular font-semibold text-ink">
                  {{ batch.remaining_qty }} / {{ batch.qty }} шт
                </span>
              </div>
              <div class="mt-2 h-1.5 w-full overflow-hidden rounded-full bg-slate-200">
                <div
                  class="h-full rounded-full transition-all duration-300"
                  :class="batch.remaining_pct <= 50 ? 'bg-amber-500' : 'bg-emerald-500'"
                  :style="{ width: `${batch.remaining_pct}%` }"
                />
              </div>
              <div class="tabular mt-1.5 flex items-center justify-between text-[11px] text-muted">
                <span>Цена партии: {{ formatMoney(batch.unit_cost_kop) }}</span>
                <span class="font-medium text-slate-700">Остаток: {{ formatMoney(batch.value_kop) }}</span>
              </div>
            </li>
            <li v-if="!group.batches.length" class="rounded-xl border border-dashed border-line p-3 text-center text-xs text-muted">
              Склад пуст на выбранную дату
            </li>
          </ul>
        </div>
      </section>
    </div>
  </article>
</template>
