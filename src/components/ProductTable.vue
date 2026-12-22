<script setup>
import { computed, ref } from 'vue'
import { MARKETPLACES } from '../constants/marketplaces'
import { TEXTS } from '../constants/texts'
import { formatMoney, formatPercent } from '../services/moneyService'
import { useAnalyticsStore } from '../stores/analyticsStore'

const store = useAnalyticsStore()
const sort_key = ref('profit_kop')
const sort_dir = ref('desc')

const sorted_rows = computed(() => {
  const rows = [...store.reports.by_product]
  rows.sort((left, right) => {
    const a = left[sort_key.value] ?? -Infinity
    const b = right[sort_key.value] ?? -Infinity
    return sort_dir.value === 'desc' ? b - a : a - b
  })
  return rows
})

/**
 * Переключает колонку или направление сортировки таблицы SKU.
 *
 * @param {string} key
 * @returns {void}
 */
function toggleSort(key) {
  if (sort_key.value === key) {
    sort_dir.value = sort_dir.value === 'desc' ? 'asc' : 'desc'
    return
  }
  sort_key.value = key
  sort_dir.value = 'desc'
}

/**
 * Возвращает класс цветовой индикации маржинальности.
 *
 * @param {number|null} margin
 * @returns {string}
 */
function marginPillClass(margin) {
  if (margin === null || margin === undefined) {
    return 'bg-slate-100 text-slate-600'
  }
  if (margin >= 35) {
    return 'bg-emerald-100 text-emerald-800'
  }
  if (margin >= 25) {
    return 'bg-teal-100 text-teal-800'
  }
  if (margin >= 0) {
    return 'bg-amber-100 text-amber-800'
  }
  return 'bg-rose-100 text-rose-800'
}

/**
 * Возвращает индикатор активной сортировки для заголовка.
 *
 * @param {string} key
 * @returns {string}
 */
function sortMarker(key) {
  if (sort_key.value !== key) {
    return ''
  }
  return sort_dir.value === 'desc' ? ' ↓' : ' ↑'
}
</script>

<template>
  <article class="surface-card overflow-hidden">
    <div class="flex flex-wrap items-center justify-between gap-2 border-b border-line px-5 py-4">
      <div>
        <h2 class="text-base font-semibold text-ink">{{ TEXTS.table_products }}</h2>
        <p class="mt-0.5 text-xs text-muted">{{ TEXTS.table_products_hint }}</p>
      </div>
      <button
        v-if="store.selected_product_id"
        class="rounded-lg border border-indigo-200 bg-indigo-50 px-3 py-1.5 text-xs font-semibold text-indigo-700 hover:bg-indigo-100"
        type="button"
        @click="store.selectProduct(store.selected_product_id)"
      >
        {{ TEXTS.clear_filter }}
      </button>
    </div>

    <div class="overflow-x-auto">
      <table class="min-w-full text-left text-sm">
        <thead class="bg-paper/80 text-xs text-muted">
          <tr>
            <th class="px-5 py-3 font-semibold">{{ TEXTS.product }}</th>
            <th class="cursor-pointer px-3 py-3 text-right font-semibold hover:text-ink" @click="toggleSort('qty_sold')">
              {{ TEXTS.sold }}{{ sortMarker('qty_sold') }}
            </th>
            <th class="cursor-pointer px-3 py-3 text-right font-semibold hover:text-ink" @click="toggleSort('revenue_kop')">
              {{ TEXTS.revenue }}{{ sortMarker('revenue_kop') }}
            </th>
            <th class="cursor-pointer px-3 py-3 text-right font-semibold hover:text-ink" @click="toggleSort('cogs_kop')">
              {{ TEXTS.cogs }}{{ sortMarker('cogs_kop') }}
            </th>
            <th class="cursor-pointer px-3 py-3 text-right font-semibold hover:text-ink" @click="toggleSort('expenses_kop')">
              {{ TEXTS.expenses }}{{ sortMarker('expenses_kop') }}
            </th>
            <th class="cursor-pointer px-3 py-3 text-right font-semibold hover:text-ink" @click="toggleSort('profit_kop')">
              {{ TEXTS.profit }}{{ sortMarker('profit_kop') }}
            </th>
            <th class="cursor-pointer px-3 py-3 text-right font-semibold hover:text-ink" @click="toggleSort('margin')">
              {{ TEXTS.margin }}{{ sortMarker('margin') }}
            </th>
            <th class="cursor-pointer px-3 py-3 text-right font-semibold hover:text-ink" @click="toggleSort('profit_per_unit_kop')">
              {{ TEXTS.profit_per_unit }}{{ sortMarker('profit_per_unit_kop') }}
            </th>
            <th class="cursor-pointer px-5 py-3 text-right font-semibold hover:text-ink" @click="toggleSort('stock_value_kop')">
              {{ TEXTS.stock_qty }} / {{ TEXTS.stock_value }}{{ sortMarker('stock_value_kop') }}
            </th>
          </tr>
        </thead>
        <tbody>
          <tr
            v-for="row in sorted_rows"
            :key="row.product_id"
            class="cursor-pointer border-t border-line transition hover:bg-indigo-50/45"
            :class="{ 'bg-indigo-50/70': store.selected_product_id === row.product_id }"
            @click="store.selectProduct(row.product_id)"
          >
            <td class="px-5 py-3.5">
              <div class="font-semibold text-ink">{{ row.name }}</div>
              <div class="mt-1 flex flex-wrap items-center gap-1.5">
                <span class="rounded bg-paper px-1.5 py-0.5 font-mono text-[10px] font-semibold text-slate-600">
                  {{ row.sku }}
                </span>
                <span
                  v-for="listing in store.listings_by_product[row.product_id] || []"
                  :key="listing.id"
                  class="rounded border px-1.5 py-0.5 font-mono text-[10px] font-medium"
                  :class="MARKETPLACES[listing.marketplace].badge_class"
                >
                  {{ listing.external_sku }}
                </span>
              </div>
            </td>
            <td class="tabular px-3 py-3.5 text-right font-medium">{{ row.qty_sold }} шт</td>
            <td class="tabular px-3 py-3.5 text-right font-medium">{{ formatMoney(row.revenue_kop) }}</td>
            <td class="tabular px-3 py-3.5 text-right text-muted">{{ formatMoney(row.cogs_kop) }}</td>
            <td class="tabular px-3 py-3.5 text-right text-amber-800">{{ formatMoney(row.expenses_kop) }}</td>
            <td class="tabular px-3 py-3.5 text-right">
              <div class="font-bold" :class="row.profit_kop >= 0 ? 'text-emerald-700' : 'text-danger'">
                {{ formatMoney(row.profit_kop) }}
              </div>
              <div v-if="row.profit_share !== null" class="text-[11px] text-muted">
                {{ formatPercent(row.profit_share) }} итога
              </div>
            </td>
            <td class="tabular px-3 py-3.5 text-right">
              <span class="inline-block rounded-full px-2.5 py-0.5 text-xs font-semibold" :class="marginPillClass(row.margin)">
                {{ formatPercent(row.margin) }}
              </span>
            </td>
            <td class="tabular px-3 py-3.5 text-right font-medium text-ink">
              {{ formatMoney(row.profit_per_unit_kop) }}
            </td>
            <td class="tabular px-5 py-3.5 text-right">
              <div class="font-semibold text-ink">{{ formatMoney(row.stock_value_kop) }}</div>
              <div class="text-[11px] text-muted">{{ row.stock_qty }} шт на складе</div>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </article>
</template>
