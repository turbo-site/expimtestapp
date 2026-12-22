<script setup>
import { computed, ref } from 'vue'
import { TEXTS } from '../constants/texts'
import { formatMoney, formatPercent } from '../services/moneyService'
import { useAnalyticsStore } from '../stores/analyticsStore'

const store = useAnalyticsStore()
const chart_mode = ref('waterfall')
const hovered_key = ref('')

const waterfall_steps = computed(() => {
  const summary = store.reports.summary
  const revenue = summary.revenue_kop
  const cogs = summary.cogs_kop
  const gross = summary.gross_profit_kop
  const commission = summary.expenses.commission || 0
  const logistics = summary.expenses.logistics || 0
  const ads_other = (summary.expenses.ads || 0) + (summary.expenses.other || 0)
  const net = summary.net_profit_kop

  return [
    { key: 'revenue', label: 'Выручка', start: 0, end: revenue, value_kop: revenue, color: '#4338ca', kind: 'total' },
    { key: 'cogs', label: 'FIFO COGS', start: revenue, end: gross, value_kop: -cogs, color: '#64748b', kind: 'deduct' },
    { key: 'gross', label: 'Валовая', start: 0, end: gross, value_kop: gross, color: '#0d9488', kind: 'subtotal' },
    { key: 'commission', label: 'Комиссия', start: gross, end: gross - commission, value_kop: -commission, color: '#6366f1', kind: 'deduct' },
    { key: 'logistics', label: 'Логистика', start: gross - commission, end: gross - commission - logistics, value_kop: -logistics, color: '#f59e0b', kind: 'deduct' },
    { key: 'ads', label: 'Рекл. / проч.', start: gross - commission - logistics, end: net, value_kop: -ads_other, color: '#e11d48', kind: 'deduct' },
    { key: 'net', label: 'Чистая', start: 0, end: net, value_kop: net, color: net >= 0 ? '#059669' : '#e11d48', kind: 'total' },
  ]
})

const waterfall_geometry = computed(() => {
  const steps = waterfall_steps.value
  const all_points = steps.flatMap((step) => [step.start, step.end, 0])
  const max_val = Math.max(...all_points, 1)
  const min_val = Math.min(...all_points, 0)
  const span = Math.max(max_val - min_val, 1)
  const top_pad = 28
  const bottom_pad = 36
  const chart_height = 176
  const chart_width = 640
  const col_width = chart_width / steps.length

  const toY = (val) => top_pad + ((max_val - val) / span) * chart_height

  const bars = steps.map((step, index) => {
    const y_top = toY(Math.max(step.start, step.end))
    const y_bottom = toY(Math.min(step.start, step.end))
    const height = Math.max(y_bottom - y_top, 4)
    const x = index * col_width + 14
    const width = col_width - 28
    return {
      ...step,
      x,
      width,
      y_top,
      y_bottom,
      height,
      center_x: x + width / 2,
      connector_y: toY(step.end),
    }
  })

  return {
    width: chart_width,
    height: top_pad + chart_height + bottom_pad,
    zero_y: toY(0),
    bars,
  }
})

const daily_geometry = computed(() => {
  const days = store.reports.by_day
  const max_val = Math.max(...days.map((day) => Math.max(day.revenue_kop, day.profit_kop, 0)), 1)
  const top_pad = 28
  const bottom_pad = 36
  const chart_height = 176
  const chart_width = 640
  const slot_width = days.length ? chart_width / days.length : chart_width

  const toY = (val) => top_pad + ((max_val - Math.max(val, 0)) / max_val) * chart_height
  const baseline_y = top_pad + chart_height

  const items = days.map((day, index) => {
    const group_width = Math.min(slot_width * 0.62, 92)
    const bar_width = (group_width - 8) / 2
    const group_x = index * slot_width + (slot_width - group_width) / 2
    const rev_y = toY(day.revenue_kop)
    const prof_y = toY(day.profit_kop)

    return {
      ...day,
      short_date: day.date.slice(5).split('-').reverse().join('.'),
      group_x,
      center_x: group_x + group_width / 2,
      bar_width,
      rev_x: group_x,
      rev_y,
      rev_h: Math.max(baseline_y - rev_y, 3),
      prof_x: group_x + bar_width + 8,
      prof_y,
      prof_h: Math.max(baseline_y - prof_y, 3),
    }
  })

  return {
    width: chart_width,
    height: top_pad + chart_height + bottom_pad,
    baseline_y,
    items,
  }
})

const active_step_info = computed(() => {
  if (chart_mode.value === 'waterfall') {
    const step = waterfall_steps.value.find((item) => item.key === hovered_key.value)
    if (!step) {
      return null
    }
    const share = store.reports.summary.revenue_kop
      ? Math.round((Math.abs(step.value_kop) / store.reports.summary.revenue_kop) * 10000) / 100
      : null
    return {
      title: step.label,
      value: `${step.value_kop < 0 ? '−' : ''}${formatMoney(Math.abs(step.value_kop))}`,
      meta: share !== null ? `${formatPercent(share)} от выручки` : '',
    }
  }

  const day = store.reports.by_day.find((item) => item.date === hovered_key.value)
  if (!day) {
    return null
  }
  return {
    title: day.date,
    value: `Выручка ${formatMoney(day.revenue_kop)} · Прибыль ${formatMoney(day.profit_kop)}`,
    meta: `${day.sales_count} заказ(а), ${day.units_sold} шт · маржа ${formatPercent(day.margin)}`,
  }
})
</script>

<template>
  <article class="surface-card flex flex-col p-5">
    <div class="flex items-start justify-between gap-3">
      <div class="min-w-0">
        <h2 class="text-base font-semibold text-ink">
          {{ chart_mode === 'waterfall' ? TEXTS.chart_waterfall_title : TEXTS.chart_daily_title }}
        </h2>
        <p class="mt-0.5 truncate text-xs text-muted">
          <template v-if="active_step_info">
            <span class="font-semibold text-ink">{{ active_step_info.title }}:</span>
            {{ active_step_info.value }}
            <span v-if="active_step_info.meta"> · {{ active_step_info.meta }}</span>
          </template>
          <template v-else>
            {{ chart_mode === 'waterfall'
              ? 'Вклад каждой статьи в чистую прибыль'
              : 'Выручка (индиго) и чистая прибыль (изумруд) по дням' }}
          </template>
        </p>
      </div>

      <div class="inline-flex shrink-0 rounded-xl border border-line bg-paper p-1 text-xs font-medium">
        <button
          class="rounded-lg px-3 py-1 transition"
          :class="chart_mode === 'waterfall' ? 'bg-card text-accent shadow-xs' : 'text-muted hover:text-ink'"
          type="button"
          @click="chart_mode = 'waterfall'; hovered_key = ''"
        >
          {{ TEXTS.chart_mode_waterfall }}
        </button>
        <button
          class="rounded-lg px-3 py-1 transition"
          :class="chart_mode === 'daily' ? 'bg-card text-accent shadow-xs' : 'text-muted hover:text-ink'"
          type="button"
          @click="chart_mode = 'daily'; hovered_key = ''"
        >
          {{ TEXTS.chart_mode_daily }}
        </button>
      </div>
    </div>

    <div v-if="!store.reports.summary.revenue_kop" class="flex flex-1 items-center justify-center py-12 text-sm text-muted">
      {{ TEXTS.empty_period }}
    </div>

    <div v-else-if="chart_mode === 'waterfall'" class="mt-4">
      <svg
        :viewBox="`0 0 ${waterfall_geometry.width} ${waterfall_geometry.height}`"
        class="h-auto w-full select-none"
        role="img"
        aria-label="Каскад прибыли"
      >
        <line
          :x1="8"
          :x2="waterfall_geometry.width - 8"
          :y1="waterfall_geometry.zero_y"
          :y2="waterfall_geometry.zero_y"
          stroke="#cbd5e1"
          stroke-dasharray="4 4"
        />

        <template v-for="(bar, idx) in waterfall_geometry.bars" :key="bar.key">
          <line
            v-if="idx < waterfall_geometry.bars.length - 1"
            :x1="bar.x + bar.width"
            :x2="waterfall_geometry.bars[idx + 1].x"
            :y1="bar.connector_y"
            :y2="bar.connector_y"
            stroke="#cbd5e1"
            stroke-width="1.2"
            stroke-dasharray="3 3"
          />

          <g
            class="cursor-pointer transition-opacity duration-150"
            :opacity="hovered_key && hovered_key !== bar.key ? 0.45 : 1"
            @mouseenter="hovered_key = bar.key"
            @mouseleave="hovered_key = ''"
          >
            <rect
              :x="bar.x"
              :y="bar.y_top"
              :width="bar.width"
              :height="bar.height"
              :fill="bar.color"
              rx="7"
            />
            <text
              :x="bar.center_x"
              :y="bar.y_top - 8"
              text-anchor="middle"
              class="tabular fill-slate-700 text-[11px] font-semibold"
            >
              {{ bar.value_kop < 0 ? '−' : '' }}{{ formatMoney(Math.abs(bar.value_kop)) }}
            </text>
            <text
              :x="bar.center_x"
              :y="waterfall_geometry.height - 10"
              text-anchor="middle"
              class="fill-slate-500 text-[11px] font-medium"
            >
              {{ bar.label }}
            </text>
          </g>
        </template>
      </svg>
    </div>

    <div v-else class="mt-4">
      <svg
        :viewBox="`0 0 ${daily_geometry.width} ${daily_geometry.height}`"
        class="h-auto w-full select-none"
        role="img"
        aria-label="Динамика выручки и прибыли по дням"
      >
        <line
          :x1="8"
          :x2="daily_geometry.width - 8"
          :y1="daily_geometry.baseline_y"
          :y2="daily_geometry.baseline_y"
          stroke="#cbd5e1"
        />

        <g
          v-for="item in daily_geometry.items"
          :key="item.date"
          class="cursor-pointer transition-opacity duration-150"
          :opacity="hovered_key && hovered_key !== item.date ? 0.45 : 1"
          @mouseenter="hovered_key = item.date"
          @mouseleave="hovered_key = ''"
        >
          <rect
            :x="item.rev_x"
            :y="item.rev_y"
            :width="item.bar_width"
            :height="item.rev_h"
            fill="#4338ca"
            rx="6"
          />
          <rect
            :x="item.prof_x"
            :y="item.prof_y"
            :width="item.bar_width"
            :height="item.prof_h"
            fill="#059669"
            rx="6"
          />
          <text
            :x="item.rev_x + item.bar_width / 2"
            :y="item.rev_y - 7"
            text-anchor="middle"
            class="tabular fill-indigo-700 text-[10px] font-semibold"
          >
            {{ formatMoney(item.revenue_kop) }}
          </text>
          <text
            :x="item.prof_x + item.bar_width / 2"
            :y="item.prof_y - 7"
            text-anchor="middle"
            class="tabular fill-emerald-700 text-[10px] font-semibold"
          >
            {{ formatMoney(item.profit_kop) }}
          </text>
          <text
            :x="item.center_x"
            :y="daily_geometry.height - 10"
            text-anchor="middle"
            class="fill-slate-600 text-[11px] font-medium"
          >
            {{ item.short_date }}
          </text>
        </g>
      </svg>

      <div class="mt-2 flex items-center justify-end gap-4 text-xs text-muted">
        <span class="inline-flex items-center gap-1.5">
          <span class="h-2.5 w-2.5 rounded-sm bg-indigo-700" /> Выручка
        </span>
        <span class="inline-flex items-center gap-1.5">
          <span class="h-2.5 w-2.5 rounded-sm bg-emerald-600" /> Чистая прибыль
        </span>
      </div>
    </div>
  </article>
</template>
