import { EXPENSE_KIND_IDS } from '../constants/expenses'
import { MARKETPLACE_IDS } from '../constants/marketplaces'

/**
 * Проверяет календарную дату в формате YYYY-MM-DD.
 *
 * @param {string} value
 * @returns {boolean}
 */
export function isIsoDate(value) {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(value || '')) {
    return false
  }

  const date = new Date(`${value}T00:00:00Z`)
  return !Number.isNaN(date.getTime()) && date.toISOString().slice(0, 10) === value
}

/**
 * Проверяет положительное целое количество.
 *
 * @param {number} qty
 * @returns {boolean}
 */
export function isPositiveInt(qty) {
  return Number.isInteger(qty) && qty > 0
}

/**
 * Проверяет неотрицательную сумму в копейках.
 *
 * @param {number} amount_kop
 * @returns {boolean}
 */
export function isNonNegativeInt(amount_kop) {
  return Number.isInteger(amount_kop) && amount_kop >= 0
}

/**
 * Валидирует поступление и возвращает текст ошибки.
 *
 * @param {object} payload
 * @param {Array<object>} products
 * @returns {string}
 */
export function validatePurchase(payload, products) {
  if (!products.some((product) => product.id === payload.product_id)) {
    return 'Выберите товар'
  }

  if (!isIsoDate(payload.purchase_date)) {
    return 'Укажите корректную дату поступления'
  }

  if (!isPositiveInt(payload.qty)) {
    return 'Количество должно быть целым числом больше нуля'
  }

  if (!isNonNegativeInt(payload.unit_cost_kop)) {
    return 'Закупочная цена должна быть целым числом копеек'
  }

  return ''
}

/**
 * Валидирует продажу и расходы, возвращает текст ошибки.
 *
 * @param {object} payload
 * @param {Array<object>} products
 * @returns {string}
 */
export function validateSale(payload, products) {
  if (!products.some((product) => product.id === payload.product_id)) {
    return 'Выберите товар'
  }

  if (!MARKETPLACE_IDS.includes(payload.marketplace)) {
    return 'Выберите площадку'
  }

  if (!isIsoDate(payload.sale_date)) {
    return 'Укажите корректную дату продажи'
  }

  if (!isPositiveInt(payload.qty)) {
    return 'Количество должно быть целым числом больше нуля'
  }

  if (!isNonNegativeInt(payload.unit_price_kop)) {
    return 'Цена продажи должна быть целым числом копеек'
  }

  for (const expense of payload.expenses || []) {
    if (!EXPENSE_KIND_IDS.includes(expense.kind) || !isNonNegativeInt(expense.amount_kop)) {
      return 'Проверьте виды и суммы расходов'
    }
  }

  return ''
}
