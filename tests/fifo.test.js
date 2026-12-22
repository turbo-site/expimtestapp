import { describe, expect, it } from 'vitest'
import { seed_data } from '../src/data/seed'
import { InsufficientStockError, recalculateFifo, stockAsOf } from '../src/services/fifoService'
import { addSale } from '../src/services/operationService'

describe('FIFO', () => {
  it('списывает партии термокружки в порядке поступления и оставляет 3 шт. по 455 ₽', () => {
    const { consumptions, batches } = recalculateFifo(seed_data.purchases, seed_data.sales)
    const sale_one = consumptions.filter((layer) => layer.sale_id === 1)
    const sale_three = consumptions.filter((layer) => layer.sale_id === 3)
    const stock_mug = batches.filter((batch) => batch.product_id === 1 && batch.remaining_qty > 0)

    expect(sale_one).toEqual([
      expect.objectContaining({ purchase_id: 1, qty: 4, unit_cost_kop: 42000 }),
      expect.objectContaining({ purchase_id: 3, qty: 1, unit_cost_kop: 45500 }),
    ])
    expect(sale_three).toEqual([
      expect.objectContaining({ purchase_id: 3, qty: 2, unit_cost_kop: 45500 }),
    ])
    expect(stock_mug).toEqual([
      expect.objectContaining({ purchase_id: 3, remaining_qty: 3, unit_cost_kop: 45500 }),
    ])
  })

  it('не даёт продать больше остатка', () => {
    expect(() => addSale(seed_data, {
      product_id: 1,
      marketplace: 'ozon',
      sale_date: '2026-11-29',
      qty: 5,
      unit_price_kop: 99000,
      expenses: [],
    })).toThrow(InsufficientStockError)
  })

  it('считает остатки на дату без продаж после неё', () => {
    const { consumptions } = recalculateFifo(seed_data.purchases, seed_data.sales)
    const stock_rows = stockAsOf(seed_data.purchases, seed_data.sales, consumptions, '2026-11-25')
    const stock_value_kop = stock_rows.reduce((total_kop, row) => total_kop + row.remaining_qty * row.unit_cost_kop, 0)

    expect(stock_value_kop).toBe(510500)
  })
})
