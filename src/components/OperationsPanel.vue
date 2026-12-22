<script setup>
import { computed, reactive, ref } from 'vue'
import { EXPENSE_KINDS } from '../constants/expenses'
import { MARKETPLACES } from '../constants/marketplaces'
import { TEXTS } from '../constants/texts'
import { formatMoney, formatPercent, toKopecks } from '../services/moneyService'
import { useAnalyticsStore } from '../stores/analyticsStore'

const store = useAnalyticsStore()
const active_tab = ref('sales')
const is_form_open = ref(false)

const purchase_form = reactive({
  product_id: 1,
  purchase_date: '2026-11-29',
  qty: 2,
  unit_cost_rub: 455,
  doc_no: '',
})

const sale_form = reactive({
  product_id: 1,
  marketplace: 'ozon',
  sale_date: '2026-11-29',
  qty: 1,
  unit_price_rub: 990,
  commission_rub: 150,
  logistics_rub: 45,
  ads_rub: 50,
  other_rub: 0,
})

const filtered_purchases = computed(() => {
  return [...store.purchases]
    .filter((item) => !store.selected_product_id || item.product_id === store.selected_product_id)
    .sort((left, right) => (left.purchase_date === right.purchase_date ? right.id - left.id : right.purchase_date.localeCompare(left.purchase_date)))
})

const sale_preview = computed(() => {
  const revenue_kop = Number(sale_form.qty || 0) * toKopecks(sale_form.unit_price_rub || 0)
  const expenses_kop =
    toKopecks(sale_form.commission_rub || 0) +
    toKopecks(sale_form.logistics_rub || 0) +
    toKopecks(sale_form.ads_rub || 0) +
    toKopecks(sale_form.other_rub || 0)

  return {
    revenue_kop,
    expenses_kop,
    after_expenses_kop: revenue_kop - expenses_kop,
  }
})

/**
 * Раскрывает форму добавления операции из внешнего триггера.
 *
 * @returns {void}
 */
function openForm() {
  is_form_open.value = true
}

defineExpose({ openForm })

/**
 * Отправляет форму поступления.
 *
 * @returns {Promise<void>}
 */
async function submitPurchase() {
  const is_saved = await store.createPurchase({
    product_id: Number(purchase_form.product_id),
    purchase_date: purchase_form.purchase_date,
    qty: Number(purchase_form.qty),
    unit_cost_kop: toKopecks(purchase_form.unit_cost_rub),
    doc_no: purchase_form.doc_no,
  })
  if (is_saved) {
    purchase_form.doc_no = ''
  }
}

/**
 * Отправляет форму продажи.
 *
 * @returns {Promise<void>}
 */
async function submitSale() {
  await store.createSale({
    product_id: Number(sale_form.product_id),
    marketplace: sale_form.marketplace,
    sale_date: sale_form.sale_date,
    qty: Number(sale_form.qty),
    unit_price_kop: toKopecks(sale_form.unit_price_rub),
    expenses: [
      { kind: 'commission', amount_kop: toKopecks(sale_form.commission_rub) },
      { kind: 'logistics', amount_kop: toKopecks(sale_form.logistics_rub) },
      { kind: 'ads', amount_kop: toKopecks(sale_form.ads_rub) },
      { kind: 'other', amount_kop: toKopecks(sale_form.other_rub) },
    ],
  })
}

/**
 * Возвращает название товара по идентификатору.
 *
 * @param {number} product_id
 * @returns {string}
 */
function productName(product_id) {
  return store.products.find((product) => product.id === product_id)?.name || TEXTS.empty_value
}
</script>

<template>
  <article id="section-operations" class="surface-card scroll-mt-4 overflow-hidden">
    <div class="flex flex-wrap items-center justify-between gap-3 border-b border-line px-5 py-4">
      <div class="flex flex-wrap items-center gap-3">
        <h2 class="text-base font-semibold text-ink">{{ TEXTS.operations_title }}</h2>
        <div class="inline-flex rounded-xl border border-line bg-paper p-1 text-xs font-semibold">
          <button
            class="rounded-lg px-3 py-1.5 transition"
            :class="active_tab === 'sales' ? 'bg-card text-accent shadow-xs' : 'text-muted hover:text-ink'"
            type="button"
            @click="active_tab = 'sales'"
          >
            {{ TEXTS.tab_sales }} ({{ store.reports.sales.length }})
          </button>
          <button
            class="rounded-lg px-3 py-1.5 transition"
            :class="active_tab === 'purchases' ? 'bg-card text-accent shadow-xs' : 'text-muted hover:text-ink'"
            type="button"
            @click="active_tab = 'purchases'"
          >
            {{ TEXTS.tab_purchases }} ({{ filtered_purchases.length }})
          </button>
        </div>
      </div>

      <button
        class="inline-flex items-center gap-1.5 rounded-xl border px-3.5 py-2 text-xs font-semibold transition"
        :class="is_form_open
          ? 'border-line bg-paper text-ink hover:bg-slate-200/70'
          : 'border-indigo-200 bg-indigo-50 text-indigo-700 hover:bg-indigo-100'"
        type="button"
        @click="is_form_open = !is_form_open"
      >
        <span>{{ is_form_open ? TEXTS.toggle_form_close : `+ ${TEXTS.toggle_form_open}` }}</span>
      </button>
    </div>

    <div class="p-5">
      <p v-if="store.form_error" class="mb-4 rounded-xl border border-rose-200 bg-rose-50 px-3.5 py-2.5 text-sm font-medium text-danger">
        {{ store.form_error }}
      </p>

      <div v-if="is_form_open" class="mb-5 rounded-2xl border border-line bg-paper/75 p-4">
        <form v-if="active_tab === 'purchases'" class="grid gap-3 md:grid-cols-5" @submit.prevent="submitPurchase">
          <label class="text-xs font-medium text-muted">
            {{ TEXTS.product }}
            <select v-model="purchase_form.product_id" class="mt-1 w-full rounded-xl border border-line bg-card px-3 py-2 text-sm text-ink">
              <option v-for="product in store.products" :key="product.id" :value="product.id">{{ product.name }}</option>
            </select>
          </label>
          <label class="text-xs font-medium text-muted">
            {{ TEXTS.date }}
            <input v-model="purchase_form.purchase_date" class="mt-1 w-full rounded-xl border border-line bg-card px-3 py-2 text-sm text-ink" type="date">
          </label>
          <label class="text-xs font-medium text-muted">
            {{ TEXTS.qty }}
            <input v-model="purchase_form.qty" class="mt-1 w-full rounded-xl border border-line bg-card px-3 py-2 text-sm text-ink" type="number" min="1">
          </label>
          <label class="text-xs font-medium text-muted">
            {{ TEXTS.unit_cost }}
            <input v-model="purchase_form.unit_cost_rub" class="mt-1 w-full rounded-xl border border-line bg-card px-3 py-2 text-sm text-ink" type="number" min="0" step="0.01">
          </label>
          <label class="text-xs font-medium text-muted">
            {{ TEXTS.doc_no }}
            <input v-model="purchase_form.doc_no" class="mt-1 w-full rounded-xl border border-line bg-card px-3 py-2 text-sm text-ink" type="text" placeholder="ПН-126">
          </label>
          <div class="flex flex-wrap items-center justify-between gap-3 pt-1 md:col-span-5">
            <p class="tabular text-xs text-muted">
              Сумма партии:
              <strong class="text-ink">{{ formatMoney(Number(purchase_form.qty || 0) * toKopecks(purchase_form.unit_cost_rub || 0)) }}</strong>
            </p>
            <button class="rounded-xl bg-accent px-4 py-2 text-xs font-semibold text-white shadow-xs hover:bg-indigo-700" type="submit">
              {{ TEXTS.add_purchase }}
            </button>
          </div>
        </form>

        <form v-else class="space-y-3" @submit.prevent="submitSale">
          <div class="grid gap-3 md:grid-cols-5">
            <label class="text-xs font-medium text-muted md:col-span-2">
              {{ TEXTS.product }}
              <select v-model="sale_form.product_id" class="mt-1 w-full rounded-xl border border-line bg-card px-3 py-2 text-sm text-ink">
                <option v-for="product in store.products" :key="product.id" :value="product.id">{{ product.name }}</option>
              </select>
            </label>
            <label class="text-xs font-medium text-muted">
              {{ TEXTS.marketplace }}
              <select v-model="sale_form.marketplace" class="mt-1 w-full rounded-xl border border-line bg-card px-3 py-2 text-sm text-ink">
                <option v-for="marketplace in MARKETPLACES" :key="marketplace.id" :value="marketplace.id">{{ marketplace.label }}</option>
              </select>
            </label>
            <label class="text-xs font-medium text-muted">
              {{ TEXTS.date }}
              <input v-model="sale_form.sale_date" class="mt-1 w-full rounded-xl border border-line bg-card px-3 py-2 text-sm text-ink" type="date">
            </label>
            <div class="grid grid-cols-2 gap-2">
              <label class="text-xs font-medium text-muted">
                {{ TEXTS.qty }}
                <input v-model="sale_form.qty" class="mt-1 w-full rounded-xl border border-line bg-card px-2.5 py-2 text-sm text-ink" type="number" min="1">
              </label>
              <label class="text-xs font-medium text-muted">
                {{ TEXTS.price }}
                <input v-model="sale_form.unit_price_rub" class="mt-1 w-full rounded-xl border border-line bg-card px-2.5 py-2 text-sm text-ink" type="number" min="0" step="0.01">
              </label>
            </div>
          </div>

          <div class="grid gap-3 md:grid-cols-4">
            <label class="text-xs font-medium text-muted">
              {{ EXPENSE_KINDS.commission.label }}, ₽
              <input v-model="sale_form.commission_rub" class="mt-1 w-full rounded-xl border border-line bg-card px-3 py-2 text-sm text-ink" type="number" min="0" step="0.01">
            </label>
            <label class="text-xs font-medium text-muted">
              {{ EXPENSE_KINDS.logistics.label }}, ₽
              <input v-model="sale_form.logistics_rub" class="mt-1 w-full rounded-xl border border-line bg-card px-3 py-2 text-sm text-ink" type="number" min="0" step="0.01">
            </label>
            <label class="text-xs font-medium text-muted">
              {{ EXPENSE_KINDS.ads.label }}, ₽
              <input v-model="sale_form.ads_rub" class="mt-1 w-full rounded-xl border border-line bg-card px-3 py-2 text-sm text-ink" type="number" min="0" step="0.01">
            </label>
            <label class="text-xs font-medium text-muted">
              {{ EXPENSE_KINDS.other.label }}, ₽
              <input v-model="sale_form.other_rub" class="mt-1 w-full rounded-xl border border-line bg-card px-3 py-2 text-sm text-ink" type="number" min="0" step="0.01">
            </label>
          </div>

          <div class="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-line bg-card px-3.5 py-2.5">
            <div class="tabular flex flex-wrap items-center gap-4 text-xs text-muted">
              <span>{{ TEXTS.preview_title }}:</span>
              <span>Выручка <strong class="text-ink">{{ formatMoney(sale_preview.revenue_kop) }}</strong></span>
              <span>Расходы <strong class="text-amber-800">{{ formatMoney(sale_preview.expenses_kop) }}</strong></span>
              <span>До FIFO <strong class="text-emerald-700">{{ formatMoney(sale_preview.after_expenses_kop) }}</strong></span>
            </div>
            <button class="rounded-xl bg-accent px-4 py-2 text-xs font-semibold text-white shadow-xs hover:bg-indigo-700" type="submit">
              {{ TEXTS.add_sale }}
            </button>
          </div>
        </form>
      </div>

      <div class="overflow-x-auto">
        <table v-if="active_tab === 'purchases'" class="min-w-full text-left text-sm">
          <thead class="text-xs text-muted">
            <tr class="border-b border-line">
              <th class="py-2.5 font-semibold">{{ TEXTS.date }}</th>
              <th class="py-2.5 font-semibold">{{ TEXTS.product }}</th>
              <th class="py-2.5 text-right font-semibold">{{ TEXTS.qty }}</th>
              <th class="py-2.5 text-right font-semibold">{{ TEXTS.unit_cost }}</th>
              <th class="py-2.5 text-right font-semibold">{{ TEXTS.amount }}</th>
              <th class="py-2.5 text-right font-semibold">{{ TEXTS.doc_no }}</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="purchase in filtered_purchases" :key="purchase.id" class="border-t border-line/80">
              <td class="tabular py-3 text-muted">{{ purchase.purchase_date }}</td>
              <td class="py-3 font-medium text-ink">{{ productName(purchase.product_id) }}</td>
              <td class="tabular py-3 text-right">{{ purchase.qty }} шт</td>
              <td class="tabular py-3 text-right">{{ formatMoney(purchase.unit_cost_kop) }}</td>
              <td class="tabular py-3 text-right font-semibold">{{ formatMoney(purchase.qty * purchase.unit_cost_kop) }}</td>
              <td class="py-3 text-right">
                <span class="rounded-md bg-paper px-2 py-0.5 font-mono text-xs text-slate-700">
                  {{ purchase.doc_no || TEXTS.empty_value }}
                </span>
              </td>
            </tr>
          </tbody>
        </table>

        <table v-else class="min-w-full text-left text-sm">
          <thead class="text-xs text-muted">
            <tr class="border-b border-line">
              <th class="py-2.5 font-semibold">{{ TEXTS.date }}</th>
              <th class="py-2.5 font-semibold">{{ TEXTS.product }}</th>
              <th class="py-2.5 font-semibold">{{ TEXTS.marketplace }}</th>
              <th class="py-2.5 text-right font-semibold">{{ TEXTS.qty }}</th>
              <th class="py-2.5 text-right font-semibold">{{ TEXTS.revenue }}</th>
              <th class="py-2.5 text-right font-semibold">{{ TEXTS.cogs }}</th>
              <th class="py-2.5 text-right font-semibold">{{ TEXTS.profit }}</th>
              <th class="py-2.5 text-right font-semibold">{{ TEXTS.margin }}</th>
              <th class="py-2.5 text-right font-semibold" />
            </tr>
          </thead>
          <tbody>
            <tr
              v-for="sale in store.reports.sales"
              :key="sale.id"
              class="cursor-pointer border-t border-line/80 transition hover:bg-indigo-50/45"
              @click="store.selectSale(sale.id)"
            >
              <td class="tabular py-3 text-muted">{{ sale.sale_date }}</td>
              <td class="py-3 font-medium text-ink">{{ sale.product_name }}</td>
              <td class="py-3">
                <span class="inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-xs font-medium" :class="MARKETPLACES[sale.marketplace].badge_class">
                  <span class="h-1.5 w-1.5 rounded-full" :style="{ backgroundColor: MARKETPLACES[sale.marketplace].color }" />
                  {{ MARKETPLACES[sale.marketplace].label }}
                </span>
              </td>
              <td class="tabular py-3 text-right">{{ sale.qty }} шт</td>
              <td class="tabular py-3 text-right font-medium">{{ formatMoney(sale.revenue_kop) }}</td>
              <td class="tabular py-3 text-right text-muted">{{ formatMoney(sale.cogs_kop) }}</td>
              <td class="tabular py-3 text-right font-bold" :class="sale.profit_kop >= 0 ? 'text-emerald-700' : 'text-danger'">
                {{ formatMoney(sale.profit_kop) }}
              </td>
              <td class="tabular py-3 text-right font-semibold text-ink">
                {{ formatPercent(sale.margin) }}
              </td>
              <td class="py-3 text-right">
                <span class="rounded-lg bg-paper px-2.5 py-1 text-xs font-semibold text-accent">
                  {{ TEXTS.sale_inspect }}
                </span>
              </td>
            </tr>
            <tr v-if="!store.reports.sales.length">
              <td class="py-8 text-center text-muted" colspan="9">{{ TEXTS.empty_period }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </article>
</template>
