export class InsufficientStockError extends Error {
  /**
   * @param {number} product_id
   * @param {string} sale_date
   * @param {number} missing_qty
   */
  constructor(product_id, sale_date, missing_qty) {
    super(`Недостаточно остатка на ${sale_date}: не хватает ${missing_qty} шт.`)
    this.name = 'InsufficientStockError'
    this.product_id = product_id
    this.sale_date = sale_date
    this.missing_qty = missing_qty
  }
}

/**
 * Сравнивает операции по дате и идентификатору.
 *
 * @param {string} date_field
 * @returns {(left: object, right: object) => number}
 */
function compareByDateId(date_field) {
  return (left, right) => {
    if (left[date_field] === right[date_field]) {
      return left.id - right.id
    }

    return left[date_field] < right[date_field] ? -1 : 1
  }
}

/**
 * Группирует записи по числовому ключу.
 *
 * @param {Array<object>} rows
 * @param {string} key
 * @returns {Record<number, Array<object>>}
 */
function groupBy(rows, key) {
  return rows.reduce((groups, row) => {
    const group_key = row[key]
    groups[group_key] = groups[group_key] || []
    groups[group_key].push(row)
    return groups
  }, {})
}

/**
 * Пересчитывает FIFO-списания и остатки партий по всем товарам.
 *
 * @param {Array<object>} purchases
 * @param {Array<object>} sales
 * @returns {{ consumptions: Array<object>, batches: Array<object> }}
 */
export function recalculateFifo(purchases, sales) {
  const purchases_by_product = groupBy(purchases, 'product_id')
  const sales_by_product = groupBy(sales, 'product_id')
  const product_ids = new Set([
    ...purchases.map((purchase) => purchase.product_id),
    ...sales.map((sale) => sale.product_id),
  ])
  const consumptions = []
  const batches = []

  for (const product_id of product_ids) {
    const product_purchases = [...(purchases_by_product[product_id] || [])].sort(compareByDateId('purchase_date'))
    const product_sales = [...(sales_by_product[product_id] || [])].sort(compareByDateId('sale_date'))
    const remaining = product_purchases.map((purchase) => ({
      purchase_id: purchase.id,
      product_id,
      purchase_date: purchase.purchase_date,
      qty: purchase.qty,
      remaining_qty: purchase.qty,
      unit_cost_kop: purchase.unit_cost_kop,
      doc_no: purchase.doc_no,
    }))

    for (const sale of product_sales) {
      let need = sale.qty

      for (const batch of remaining) {
        if (need === 0) {
          break
        }

        if (batch.purchase_date > sale.sale_date || batch.remaining_qty <= 0) {
          continue
        }

        const take = Math.min(batch.remaining_qty, need)
        consumptions.push({
          sale_id: sale.id,
          purchase_id: batch.purchase_id,
          product_id,
          qty: take,
          unit_cost_kop: batch.unit_cost_kop,
          purchase_date: batch.purchase_date,
        })
        batch.remaining_qty -= take
        need -= take
      }

      if (need > 0) {
        throw new InsufficientStockError(product_id, sale.sale_date, need)
      }
    }

    batches.push(...remaining)
  }

  return { consumptions, batches }
}

/**
 * Считает себестоимость продажи по FIFO-слоям.
 *
 * @param {Array<object>} consumptions
 * @param {number} sale_id
 * @returns {number}
 */
export function saleCogs(consumptions, sale_id) {
  return consumptions
    .filter((layer) => layer.sale_id === sale_id)
    .reduce((total_kop, layer) => total_kop + layer.qty * layer.unit_cost_kop, 0)
}

/**
 * Возвращает остатки партий на дату.
 *
 * @param {Array<object>} purchases
 * @param {Array<object>} sales
 * @param {Array<object>} consumptions
 * @param {string} as_of
 * @returns {Array<object>}
 */
export function stockAsOf(purchases, sales, consumptions, as_of) {
  const sale_ids = new Set(
    sales
      .filter((sale) => !as_of || sale.sale_date <= as_of)
      .map((sale) => sale.id),
  )
  const consumed_by_purchase = {}

  for (const layer of consumptions) {
    if (!sale_ids.has(layer.sale_id)) {
      continue
    }

    consumed_by_purchase[layer.purchase_id] = (consumed_by_purchase[layer.purchase_id] || 0) + layer.qty
  }

  return purchases
    .filter((purchase) => !as_of || purchase.purchase_date <= as_of)
    .map((purchase) => ({
      ...purchase,
      remaining_qty: purchase.qty - (consumed_by_purchase[purchase.id] || 0),
    }))
    .filter((purchase) => purchase.remaining_qty > 0)
}
