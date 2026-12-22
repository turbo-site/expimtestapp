import { describe, expect, it } from 'vitest'
import { seed_data } from '../src/data/seed'
import { recalculateFifo } from '../src/services/fifoService'
import { addSale } from '../src/services/operationService'
import { buildReports, buildSaleDetails } from '../src/services/reportService'

/**
 * Собирает отчёт по seed, периоду и площадке.
 *
 * @param {string} period_from
 * @param {string} period_to
 * @param {string} marketplace
 * @returns {object}
 */
function reportsFor(period_from = '', period_to = '', marketplace = '') {
  const { consumptions } = recalculateFifo(seed_data.purchases, seed_data.sales)

  return buildReports({
    products: seed_data.products,
    purchases: seed_data.purchases,
    sales: seed_data.sales,
    expenses: seed_data.expenses,
    consumptions,
    period_from,
    period_to,
    product_id: null,
    marketplace,
  })
}

describe('Отчёты', () => {
  it('совпадает с эталоном демо-данных', () => {
    const reports = reportsFor()

    expect(reports.summary.revenue_kop).toBe(1018000)
    expect(reports.summary.cogs_kop).toBe(420500)
    expect(reports.summary.expenses_kop).toBe(252100)
    expect(reports.summary.gross_profit_kop).toBe(597500)
    expect(reports.summary.net_profit_kop).toBe(345400)
    expect(reports.summary.net_margin).toBe(33.93)
    expect(reports.summary.stock_value_kop).toBe(448500)
    expect(reports.summary.sales_count).toBe(4)
    expect(reports.summary.units_sold).toBe(12)
    expect(reports.summary.avg_check_kop).toBe(254500)
    expect(reports.summary.drr).toBe(5.01)
    expect(reports.by_marketplace.find((row) => row.marketplace === 'ozon').profit_kop).toBe(221600)
    expect(reports.by_marketplace.find((row) => row.marketplace === 'wb').profit_kop).toBe(123800)
  })

  it('фильтр 22.11–25.11 исключает продажу 28.11, но сохраняет FIFO', () => {
    const reports = reportsFor('2026-11-22', '2026-11-25')

    expect(reports.summary.revenue_kop).toBe(860000)
    expect(reports.summary.cogs_kop).toBe(358500)
    expect(reports.summary.expenses_kop).toBe(205400)
    expect(reports.summary.net_profit_kop).toBe(296100)
    expect(reports.summary.net_margin).toBe(34.43)
    expect(reports.summary.stock_value_kop).toBe(510500)
  })

  it('детализация первой продажи показывает слои FIFO 4 × 420 + 1 × 455', () => {
    const { consumptions } = recalculateFifo(seed_data.purchases, seed_data.sales)
    const details = buildSaleDetails({
      sale_id: 1,
      products: seed_data.products,
      purchases: seed_data.purchases,
      sales: seed_data.sales,
      expenses: seed_data.expenses,
      consumptions,
    })

    expect(details.cogs_kop).toBe(213500)
    expect(details.profit_kop).toBe(164200)
    expect(details.margin).toBe(33.17)
  })

  it('добавление продажи пересчитывает сводку и остатки', () => {
    const next_state = addSale(seed_data, {
      product_id: 3,
      marketplace: 'wb',
      sale_date: '2026-11-29',
      qty: 1,
      unit_price_kop: 79000,
      expenses: [{ kind: 'commission', amount_kop: 12000 }],
    })
    const { consumptions } = recalculateFifo(next_state.purchases, next_state.sales)
    const reports = buildReports({
      products: next_state.products,
      purchases: next_state.purchases,
      sales: next_state.sales,
      expenses: next_state.expenses,
      consumptions,
      period_from: '',
      period_to: '',
      product_id: null,
    })

    expect(reports.summary.revenue_kop).toBe(1097000)
    expect(reports.summary.stock_value_kop).toBe(417500)
  })

  it('фильтр площадки и дневная динамика считают показатели корректно', () => {
    const all_reports = reportsFor()
    const wb_reports = reportsFor('', '', 'wb')

    expect(all_reports.summary.stock_units).toBe(16)
    expect(all_reports.by_day.map((day) => day.date)).toEqual([
      '2026-11-22',
      '2026-11-24',
      '2026-11-25',
      '2026-11-28',
    ])
    expect(wb_reports.summary.revenue_kop).toBe(376000)
    expect(wb_reports.summary.net_profit_kop).toBe(123800)
    expect(wb_reports.summary.net_margin).toBe(32.93)
    expect(wb_reports.by_day).toHaveLength(2)
  })
})
