const API_BASE = '/api'

/**
 * Выполняет JSON-запрос к API и возвращает тело ответа.
 *
 * @param {string} path
 * @param {RequestInit} options
 * @returns {Promise<object>}
 */
async function request(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: {
      'Content-Type': 'application/json',
      ...(options.headers || {}),
    },
    ...options,
  })
  const payload = await response.json().catch(() => ({}))

  if (!response.ok) {
    throw new Error(payload.detail || 'Не удалось выполнить запрос к серверу')
  }

  return payload
}

/**
 * Загружает доменные коллекции дашборда.
 *
 * @returns {Promise<object>}
 */
export function fetchState() {
  return request('/state')
}

/**
 * Создаёт поступление.
 *
 * @param {object} payload
 * @returns {Promise<object>}
 */
export function createPurchase(payload) {
  return request('/purchases', {
    method: 'POST',
    body: JSON.stringify(payload),
  })
}

/**
 * Создаёт продажу с расходами.
 *
 * @param {object} payload
 * @returns {Promise<object>}
 */
export function createSale(payload) {
  return request('/sales', {
    method: 'POST',
    body: JSON.stringify(payload),
  })
}

/**
 * Возвращает демо-данные задания.
 *
 * @returns {Promise<object>}
 */
export function resetDemo() {
  return request('/reset', { method: 'POST' })
}
