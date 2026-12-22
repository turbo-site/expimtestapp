/**
 * Переводит рубли из формы в целые копейки.
 *
 * @param {string|number} rubles
 * @returns {number}
 */
export function toKopecks(rubles) {
  return Math.round(Number(rubles) * 100)
}

/**
 * Форматирует сумму в копейках для интерфейса.
 *
 * @param {number|null} amount_kop
 * @param {string} empty_label
 * @returns {string}
 */
export function formatMoney(amount_kop, empty_label = '—') {
  if (amount_kop === null || amount_kop === undefined) {
    return empty_label
  }

  return new Intl.NumberFormat('ru-RU', {
    style: 'currency',
    currency: 'RUB',
    maximumFractionDigits: 0,
  }).format(amount_kop / 100)
}

/**
 * Форматирует целое количество для интерфейса.
 *
 * @param {number|null} value
 * @returns {string}
 */
export function formatCount(value) {
  if (value === null || value === undefined) {
    return '—'
  }

  return new Intl.NumberFormat('ru-RU').format(value)
}

/**
 * Форматирует маржинальность в процентах.
 *
 * @param {number|null} margin
 * @returns {string}
 */
export function formatPercent(margin) {
  if (margin === null || margin === undefined) {
    return '—'
  }

  return `${margin.toFixed(2).replace('.', ',')}%`
}

/**
 * Считает маржу от прибыли и выручки.
 *
 * @param {number} profit_kop
 * @param {number} revenue_kop
 * @returns {number|null}
 */
export function calcMargin(profit_kop, revenue_kop) {
  if (!revenue_kop) {
    return null
  }

  return Math.round((profit_kop / revenue_kop) * 10000) / 100
}
