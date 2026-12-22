<script setup>
import { onMounted, ref } from 'vue'
import ExpenseDonutChart from './components/ExpenseDonutChart.vue'
import KpiCards from './components/KpiCards.vue'
import MarketplaceCards from './components/MarketplaceCards.vue'
import OperationsPanel from './components/OperationsPanel.vue'
import ProductTable from './components/ProductTable.vue'
import ProfitWaterfallChart from './components/ProfitWaterfallChart.vue'
import SaleDrawer from './components/SaleDrawer.vue'
import SidebarPanel from './components/SidebarPanel.vue'
import StockPanel from './components/StockPanel.vue'
import UnitEconomicsChart from './components/UnitEconomicsChart.vue'
import WorkspaceBar from './components/WorkspaceBar.vue'
import { TEXTS } from './constants/texts'
import { useAnalyticsStore } from './stores/analyticsStore'

const store = useAnalyticsStore()
const operations_ref = ref(null)

onMounted(() => {
  store.loadDomain()
})

/**
 * Прокручивает экран к журналу операций и раскрывает форму добавления.
 *
 * @returns {void}
 */
function openQuickOperation() {
  operations_ref.value?.openForm()
  const target = document.getElementById('section-operations')
  if (target) {
    target.scrollIntoView({ behavior: 'smooth', block: 'start' })
  }
}
</script>

<template>
  <div class="flex min-h-screen bg-paper text-ink">
    <SidebarPanel />

    <div class="min-w-0 flex-1">
      <main class="mx-auto flex max-w-[1440px] flex-col gap-5 px-4 py-5 sm:px-6 lg:px-8">
        <WorkspaceBar @open-operation="openQuickOperation" />

        <p v-if="store.is_loading" class="surface-card p-6 text-sm text-muted">
          {{ TEXTS.loading }}
        </p>
        <p v-else-if="store.load_error" class="rounded-2xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm font-medium text-danger">
          {{ TEXTS.load_error }}: {{ store.load_error }}
        </p>

        <template v-else>
          <KpiCards />

          <section id="section-charts" class="grid scroll-mt-4 gap-5 lg:grid-cols-12">
            <ProfitWaterfallChart class="lg:col-span-7" />
            <ExpenseDonutChart class="lg:col-span-5" />
          </section>

          <section id="section-channels" class="grid scroll-mt-4 gap-5 lg:grid-cols-12">
            <MarketplaceCards class="lg:col-span-5" />
            <StockPanel class="lg:col-span-7" />
          </section>

          <section id="section-products" class="space-y-5 scroll-mt-4">
            <UnitEconomicsChart />
            <ProductTable />
          </section>

          <OperationsPanel ref="operations_ref" />
        </template>
      </main>
    </div>

    <SaleDrawer />
  </div>
</template>
