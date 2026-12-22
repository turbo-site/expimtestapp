import { EXPENSE_KIND_IDS } from '../constants/expenses'
import { MARKETPLACE_IDS } from '../constants/marketplaces'
import { calcMargin } from './moneyService'
import { saleCogs, stockAsOf } from './fifoService'

/**
 * Проверяет, попадает ли дата в период включительно.
 *
 * @param {string} value
 * @param {string} period_from
 * @param {string} period_to
 * @returns {boolean}
 */
export function inPeriod(value, period_from, period_to) {
  if (period_from && value < period_from) {
    return false
  }

  if (period_to && value > period_to) {
    return false
  }

  return true
}

/**
 * Суммирует расходы продажи.
 *
 * @param {Array<object>} expenses
 * @param {number} sale_id
 * @returns {number}
 */
export function saleExpenses(expenses, sale_id) {
  return expenses
    .filter((expense) => expense.sale_id === sale_id)
    .reduce((total_kop, expense) => total_kop + expense.amount_kop, 0)
}

/**
 * Собирает пустую структуру расходов по видам.
 *
 * @returns {Record<string, number>}
 */
function emptyExpenseMap() {
  return EXPENSE_KIND_IDS.reduce((map, kind) => {
    map[kind] = 0
    return map
  }, {})
}

/**
 * Агрегирует продажи по календарным дням в хронологическом порядке.
 *
 * @param {Array<object>} sale_rows
 * @returns {Array<object>}
 */
function buildDailySeries(sale_rows) {
  const days_map = new Map()

  for (const row of sale_rows) {
    const existing = days_map.get(row.sale_date) || {
      date: row.sale_date,
      sales_count: 0,
      units_sold: 0,
      revenue_kop: 0,
      cogs_kop: 0,
      expenses_kop: 0,
      profit_kop: 0,
    }

    existing.sales_count += 1
    existing.units_sold += row.qty
    existing.revenue_kop += row.revenue_kop
    existing.cogs_kop += row.cogs_kop
    existing.expenses_kop += row.expenses_kop
    existing.profit_kop += row.profit_kop
    days_map.set(row.sale_date, existing)
  }

  return Array.from(days_map.values())
    .sort((left, right) => left.date.localeCompare(right.date))
    .map((day) => ({
      ...day,
      margin: calcMargin(day.profit_kop, day.revenue_kop),
    }))
}

/**
 * Строит управленческие отчёты за период с учётом фильтров товара и площадки.
 *
 * @param {object} payload
 * @returns {object}
 */
export function buildReports(payload) {
  const {
    products,
    purchases,
    sales,
    expenses,
    consumptions,
    period_from,
    period_to,
    product_id,
    marketplace = '',
  } = payload

  const sales_in_period = sales.filter((sale) => {
    if (!inPeriod(sale.sale_date, period_from, period_to)) {
      return false
    }

    if (product_id && sale.product_id !== product_id) {
      return false
    }

    return !marketplace || sale.marketplace === marketplace
  })
  const sale_ids = new Set(sales_in_period.map((sale) => sale.id))
  const expenses_in_period = expenses.filter((expense) => sale_ids.has(expense.sale_id))
  const stock_rows = stockAsOf(purchases, sales, consumptions, period_to)
  const expense_map = emptyExpenseMap()

  for (const expense of expenses_in_period) {
    expense_map[expense.kind] += expense.amount_kop
  }

  const revenue_kop = sales_in_period.reduce((total_kop, sale) => total_kop + sale.qty * sale.unit_price_kop, 0)
  const cogs_kop = sales_in_period.reduce((total_kop, sale) => total_kop + saleCogs(consumptions, sale.id), 0)
  const expenses_kop = expenses_in_period.reduce((total_kop, expense) => total_kop + expense.amount_kop, 0)
  const gross_profit_kop = revenue_kop - cogs_kop
  const net_profit_kop = gross_profit_kop - expenses_kop
  const sales_count = sales_in_period.length
  const units_sold = sales_in_period.reduce((total_qty, sale) => total_qty + sale.qty, 0)
  const avg_check_kop = sales_count ? Math.round(revenue_kop / sales_count) : null
  const profit_per_unit_kop = units_sold ? Math.round(net_profit_kop / units_sold) : null
  const stock_value_kop = stock_rows.reduce(
    (total_kop, row) => total_kop + row.remaining_qty * row.unit_cost_kop,
    0,
  )
  const stock_units = stock_rows.reduce((total_qty, row) => total_qty + row.remaining_qty, 0)

  const by_product = products
    .filter((product) => !product_id || product.id === product_id)
    .map((product) => {
      const product_sales = sales_in_period.filter((sale) => sale.product_id === product.id)
      const product_sale_ids = new Set(product_sales.map((sale) => sale.id))
      const product_revenue_kop = product_sales.reduce((total_kop, sale) => total_kop + sale.qty * sale.unit_price_kop, 0)
      const product_cogs_kop = product_sales.reduce((total_kop, sale) => total_kop + saleCogs(consumptions, sale.id), 0)
      const product_expenses_kop = expenses
        .filter((expense) => product_sale_ids.has(expense.sale_id))
        .reduce((total_kop, expense) => total_kop + expense.amount_kop, 0)
      const product_profit_kop = product_revenue_kop - product_cogs_kop - product_expenses_kop
      const product_qty_sold = product_sales.reduce((total_qty, sale) => total_qty + sale.qty, 0)
      const product_stock = stock_rows.filter((row) => row.product_id === product.id)
      const stock_qty = product_stock.reduce((total_qty, row) => total_qty + row.remaining_qty, 0)
      const product_stock_value_kop = product_stock.reduce(
        (total_kop, row) => total_kop + row.remaining_qty * row.unit_cost_kop,
        0,
      )

      return {
        product_id: product.id,
        sku: product.sku,
        name: product.name,
        sales_count: product_sales.length,
        qty_sold: product_qty_sold,
        revenue_kop: product_revenue_kop,
        cogs_kop: product_cogs_kop,
        expenses_kop: product_expenses_kop,
        profit_kop: product_profit_kop,
        margin: calcMargin(product_profit_kop, product_revenue_kop),
        cogs_share: calcMargin(product_cogs_kop, product_revenue_kop),
        expenses_share: calcMargin(product_expenses_kop, product_revenue_kop),
        revenue_share: calcMargin(product_revenue_kop, revenue_kop),
        profit_share: net_profit_kop ? calcMargin(product_profit_kop, net_profit_kop) : null,
        profit_per_unit_kop: product_qty_sold ? Math.round(product_profit_kop / product_qty_sold) : null,
        stock_qty,
        stock_value_kop: product_stock_value_kop,
      }
    })
    .sort((left, right) => right.profit_kop - left.profit_kop)

  const by_marketplace = MARKETPLACE_IDS.map((marketplace_id) => {
    const marketplace_sales = sales_in_period.filter((sale) => sale.marketplace === marketplace_id)
    const marketplace_sale_ids = new Set(marketplace_sales.map((sale) => sale.id))
    const marketplace_expenses = emptyExpenseMap()
    const marketplace_revenue_kop = marketplace_sales.reduce(
      (total_kop, sale) => total_kop + sale.qty * sale.unit_price_kop,
      0,
    )
    const marketplace_cogs_kop = marketplace_sales.reduce(
      (total_kop, sale) => total_kop + saleCogs(consumptions, sale.id),
      0,
    )

    for (const expense of expenses.filter((item) => marketplace_sale_ids.has(item.sale_id))) {
      marketplace_expenses[expense.kind] += expense.amount_kop
    }

    const marketplace_expenses_kop = Object.values(marketplace_expenses).reduce((total_kop, value) => total_kop + value, 0)
    const marketplace_profit_kop = marketplace_revenue_kop - marketplace_cogs_kop - marketplace_expenses_kop
    const marketplace_sales_count = marketplace_sales.length

    return {
      marketplace: marketplace_id,
      sales_count: marketplace_sales_count,
      qty_sold: marketplace_sales.reduce((total_qty, sale) => total_qty + sale.qty, 0),
      revenue_kop: marketplace_revenue_kop,
      cogs_kop: marketplace_cogs_kop,
      expenses: marketplace_expenses,
      expenses_kop: marketplace_expenses_kop,
      profit_kop: marketplace_profit_kop,
      margin: calcMargin(marketplace_profit_kop, marketplace_revenue_kop),
      avg_check_kop: marketplace_sales_count ? Math.round(marketplace_revenue_kop / marketplace_sales_count) : null,
      drr: calcMargin(marketplace_expenses.ads, marketplace_revenue_kop),
      revenue_share: calcMargin(marketplace_revenue_kop, revenue_kop),
    }
  })

  const sale_rows = sales_in_period
    .map((sale) => {
      const product = products.find((item) => item.id === sale.product_id)
      const revenue_item_kop = sale.qty * sale.unit_price_kop
      const cogs_item_kop = saleCogs(consumptions, sale.id)
      const expenses_item_kop = saleExpenses(expenses, sale.id)
      const profit_item_kop = revenue_item_kop - cogs_item_kop - expenses_item_kop

      return {
        ...sale,
        product_name: product?.name || '—',
        sku: product?.sku || '—',
        revenue_kop: revenue_item_kop,
        cogs_kop: cogs_item_kop,
        expenses_kop: expenses_item_kop,
        profit_kop: profit_item_kop,
        margin: calcMargin(profit_item_kop, revenue_item_kop),
      }
    })
    .sort((left, right) => (left.sale_date === right.sale_date ? right.id - left.id : right.sale_date.localeCompare(left.sale_date)))

  return {
    summary: {
      revenue_kop,
      cogs_kop,
      expenses_kop,
      expenses: expense_map,
      gross_profit_kop,
      gross_margin: calcMargin(gross_profit_kop, revenue_kop),
      net_profit_kop,
      net_margin: calcMargin(net_profit_kop, revenue_kop),
      cogs_share: calcMargin(cogs_kop, revenue_kop),
      expenses_share: calcMargin(expenses_kop, revenue_kop),
      roi_on_cogs: cogs_kop ? calcMargin(net_profit_kop, cogs_kop) : null,
      stock_value_kop,
      stock_units,
      sales_count,
      units_sold,
      avg_check_kop,
      profit_per_unit_kop,
      drr: calcMargin(expense_map.ads, revenue_kop),
    },
    by_product,
    by_marketplace,
    by_day: buildDailySeries(sale_rows),
    sales: sale_rows,
    stock: stock_rows,
  }
}

/**
 * Собирает детализацию одной продажи.
 *
 * @param {object} payload
 * @returns {object|null}
 */
export function buildSaleDetails(payload) {
  const { sale_id, products, purchases, sales, expenses, consumptions } = payload
  const sale = sales.find((item) => item.id === sale_id)

  if (!sale) {
    return null
  }

  const product = products.find((item) => item.id === sale.product_id)
  const layers = consumptions
    .filter((layer) => layer.sale_id === sale.id)
    .map((layer) => {
      const purchase = purchases.find((item) => item.id === layer.purchase_id)

      return {
        ...layer,
        doc_no: purchase?.doc_no || `Партия ${layer.purchase_id}`,
        amount_kop: layer.qty * layer.unit_cost_kop,
      }
    })
  const sale_expense_rows = expenses.filter((expense) => expense.sale_id === sale.id)
  const revenue_kop = sale.qty * sale.unit_price_kop
  const cogs_kop = layers.reduce((total_kop, layer) => total_kop + layer.amount_kop, 0)
  const expenses_kop = sale_expense_rows.reduce((total_kop, expense) => total_kop + expense.amount_kop, 0)
  const profit_kop = revenue_kop - cogs_kop - expenses_kop

  return {
    sale,
    product,
    layers,
    expenses: sale_expense_rows,
    revenue_kop,
    cogs_kop,
    expenses_kop,
    gross_profit_kop: revenue_kop - cogs_kop,
    profit_kop,
    margin: calcMargin(profit_kop, revenue_kop),
  }
}
