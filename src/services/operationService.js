import { recalculateFifo } from './fifoService'
import { validatePurchase, validateSale } from './validationService'

/**
 * Возвращает следующий числовой идентификатор.
 *
 * @param {Array<object>} rows
 * @returns {number}
 */
export function nextId(rows) {
  return rows.reduce((max_id, row) => Math.max(max_id, row.id), 0) + 1
}

/**
 * Клонирует доменные коллекции прототипа.
 *
 * @param {object} state
 * @returns {object}
 */
export function cloneDomain(state) {
  return {
    products: state.products.map((row) => ({ ...row })),
    listings: state.listings.map((row) => ({ ...row })),
    purchases: state.purchases.map((row) => ({ ...row })),
    sales: state.sales.map((row) => ({ ...row })),
    expenses: state.expenses.map((row) => ({ ...row })),
  }
}

/**
 * Добавляет поступление и пересчитывает FIFO.
 *
 * @param {object} state
 * @param {object} payload
 * @returns {object}
 */
export function addPurchase(state, payload) {
  const error_text = validatePurchase(payload, state.products)

  if (error_text) {
    throw new Error(error_text)
  }

  const next_state = cloneDomain(state)
  next_state.purchases.push({
    id: nextId(next_state.purchases),
    product_id: payload.product_id,
    purchase_date: payload.purchase_date,
    qty: payload.qty,
    unit_cost_kop: payload.unit_cost_kop,
    doc_no: payload.doc_no || '',
  })
  recalculateFifo(next_state.purchases, next_state.sales)

  return next_state
}

/**
 * Добавляет продажу с расходами и пересчитывает FIFO.
 *
 * @param {object} state
 * @param {object} payload
 * @returns {object}
 */
export function addSale(state, payload) {
  const error_text = validateSale(payload, state.products)

  if (error_text) {
    throw new Error(error_text)
  }

  const next_state = cloneDomain(state)
  const sale = {
    id: nextId(next_state.sales),
    product_id: payload.product_id,
    marketplace: payload.marketplace,
    sale_date: payload.sale_date,
    qty: payload.qty,
    unit_price_kop: payload.unit_price_kop,
  }

  next_state.sales.push(sale)

  for (const expense of payload.expenses || []) {
    if (!expense.amount_kop) {
      continue
    }

    next_state.expenses.push({
      id: nextId(next_state.expenses),
      sale_id: sale.id,
      kind: expense.kind,
      amount_kop: expense.amount_kop,
    })
  }

  recalculateFifo(next_state.purchases, next_state.sales)

  return next_state
}
