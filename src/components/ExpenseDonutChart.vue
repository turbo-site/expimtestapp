<script setup>
import { computed, ref } from 'vue'
import { EXPENSE_KINDS } from '../constants/expenses'
import { TEXTS } from '../constants/texts'
import { formatMoney, formatPercent } from '../services/moneyService'
import { useAnalyticsStore } from '../stores/analyticsStore'

const store = useAnalyticsStore()
const hovered_kind = ref('')

const radius = 64
const circumference = 2 * Math.PI * radius

const segments = computed(() => {
  const total_kop = store.reports.summary.expenses_kop
  const revenue_kop = store.reports.summary.revenue_kop
  let offset = 0

  return Object.values(EXPENSE_KINDS).map((kind) => {
    const amount_kop = store.reports.summary.expenses[kind.id] || 0
    const ratio = total_kop > 0 ? amount_kop / total_kop : 0
    const dash = ratio * circumference
    const segment = {
      ...kind,
      amount_kop,
      share_of_expenses: total_kop > 0 ? Math.round(ratio * 10000) / 100 : 0,
      share_of_revenue: revenue_kop > 0 ? Math.round((amount_kop / revenue_kop) * 10000) / 100 : null,
      dash,
      offset,
    }
    offset += dash
    return segment
  })
})

const active_segment = computed(() => segments.value.find((item) => item.id === hovered_kind.value) || null)
</script>

<template>
  <article class="surface-card flex flex-col p-5">
    <div class="flex items-start justify-between gap-3">
      <div>
        <h2 class="text-base font-semibold text-ink">{{ TEXTS.chart_expenses_donut }}</h2>
        <p class="mt-0.5 text-xs text-muted">Доли статей в расходах и выручке</p>
      </div>
      <span class="tabular rounded-full bg-amber-50 px-2.5 py-0.5 text-xs font-semibold text-amber-800">
        {{ formatPercent(store.reports.summary.expenses_share) }} выр.
      </span>
    </div>

    <div v-if="!store.reports.summary.expenses_kop" class="flex flex-1 items-center justify-center py-12 text-sm text-muted">
      {{ TEXTS.empty_period }}
    </div>

    <div v-else class="mt-4 flex flex-1 flex-col items-center gap-4 sm:flex-row lg:flex-col xl:flex-row">
      <div class="relative shrink-0">
        <svg class="h-40 w-40 -rotate-90" viewBox="0 0 168 168" role="img" aria-label="Кольцевая диаграмма расходов">
          <circle cx="84" cy="84" :r="radius" fill="none" stroke="#eceae2" stroke-width="20" />
          <circle
            v-for="seg in segments"
            :key="seg.id"
            cx="84"
            cy="84"
            :r="radius"
            fill="none"
            :stroke="seg.color"
            :stroke-width="hovered_kind === seg.id ? 24 : 20"
            :stroke-dasharray="`${seg.dash} ${circumference}`"
            :stroke-dashoffset="-seg.offset"
            class="cursor-pointer transition-all duration-150"
            :opacity="hovered_kind && hovered_kind !== seg.id ? 0.35 : 1"
            @mouseenter="hovered_kind = seg.id"
            @mouseleave="hovered_kind = ''"
          />
        </svg>

        <div class="pointer-events-none absolute inset-0 flex flex-col items-center justify-center text-center">
          <span class="text-[11px] font-medium text-muted">
            {{ active_segment ? active_segment.label : 'Итого расходы' }}
          </span>
          <span class="tabular mt-0.5 text-lg font-bold text-ink">
            {{ formatMoney(active_segment ? active_segment.amount_kop : store.reports.summary.expenses_kop) }}
          </span>
          <span class="tabular text-[11px] font-medium text-muted">
            {{ active_segment
              ? `${formatPercent(active_segment.share_of_expenses)} расх.`
              : `${formatPercent(store.reports.summary.expenses_share)} выр.` }}
          </span>
        </div>
      </div>

      <ul class="w-full min-w-0 flex-1 space-y-2 text-sm">
        <li
          v-for="seg in segments"
          :key="seg.id"
          class="flex cursor-pointer items-center justify-between gap-2 rounded-xl border px-2.5 py-2 transition"
          :class="hovered_kind === seg.id ? 'border-slate-300 bg-paper' : 'border-transparent hover:bg-paper/70'"
          @mouseenter="hovered_kind = seg.id"
          @mouseleave="hovered_kind = ''"
        >
          <div class="flex min-w-0 items-center gap-2">
            <span class="h-2.5 w-2.5 shrink-0 rounded-full" :style="{ backgroundColor: seg.color }" />
            <div class="min-w-0">
              <p class="truncate text-xs font-semibold text-ink">{{ seg.label }}</p>
              <p class="tabular whitespace-nowrap text-[11px] text-muted">{{ formatPercent(seg.share_of_expenses) }} расх.</p>
            </div>
          </div>
          <div class="shrink-0 text-right">
            <p class="tabular whitespace-nowrap text-xs font-semibold text-ink">{{ formatMoney(seg.amount_kop) }}</p>
            <p class="tabular whitespace-nowrap text-[11px] text-muted">{{ formatPercent(seg.share_of_revenue) }} выр.</p>
          </div>
        </li>
      </ul>
    </div>
  </article>
</template>
