import { defineStore } from 'pinia'
import { recalculateFifo } from '../services/fifoService'
import { buildReports, buildSaleDetails } from '../services/reportService'
import {
  createPurchase as createPurchaseRequest,
  createSale as createSaleRequest,
  fetchState,
  resetDemo as resetDemoRequest,
} from '../services/apiService'

export const useAnalyticsStore = defineStore('analytics', {
  state: () => ({
    products: [],
    listings: [],
    purchases: [],
    sales: [],
    expenses: [],
    period_from: '',
    period_to: '',
    selected_product_id: null,
    selected_marketplace: '',
    selected_sale_id: null,
    is_sidebar_collapsed: false,
    is_mobile_sidebar_open: false,
    form_error: '',
    is_loading: true,
    load_error: '',
  }),

  getters: {
    /**
     * Пересчитанные FIFO-слои и партии.
     *
     * @returns {{ consumptions: Array<object>, batches: Array<object> }}
     */
    fifo_result(state) {
      return recalculateFifo(state.purchases, state.sales)
    },

    /**
     * Отчёты с учётом периода, площадки и фильтра товара.
     *
     * @returns {object}
     */
    reports(state) {
      return buildReports({
        products: state.products,
        purchases: state.purchases,
        sales: state.sales,
        expenses: state.expenses,
        consumptions: this.fifo_result.consumptions,
        period_from: state.period_from,
        period_to: state.period_to,
        product_id: state.selected_product_id,
        marketplace: state.selected_marketplace,
      })
    },

    /**
     * Детализация выбранной продажи.
     *
     * @returns {object|null}
     */
    sale_details(state) {
      if (!state.selected_sale_id) {
        return null
      }

      return buildSaleDetails({
        sale_id: state.selected_sale_id,
        products: state.products,
        purchases: state.purchases,
        sales: state.sales,
        expenses: state.expenses,
        consumptions: this.fifo_result.consumptions,
      })
    },

    /**
     * Количество активных фильтров в боковой панели.
     *
     * @returns {number}
     */
    active_filters_count(state) {
      let count = 0
      if (state.period_from || state.period_to) {
        count += 1
      }
      if (state.selected_marketplace) {
        count += 1
      }
      if (state.selected_product_id) {
        count += 1
      }
      return count
    },

    /**
     * Карта внешних карточек маркетплейсов по идентификатору товара.
     *
     * @returns {Record<number, Array<object>>}
     */
    listings_by_product(state) {
      return state.listings.reduce((acc, listing) => {
        acc[listing.product_id] = acc[listing.product_id] || []
        acc[listing.product_id].push(listing)
        return acc
      }, {})
    },
  },

  actions: {
    /**
     * Кладёт доменные коллекции в store.
     *
     * @param {object} next_state
     * @returns {void}
     */
    applyDomain(next_state) {
      this.products = next_state.products
      this.listings = next_state.listings
      this.purchases = next_state.purchases
      this.sales = next_state.sales
      this.expenses = next_state.expenses
      this.form_error = ''
    },

    /**
     * Загружает состояние из SQLite через API.
     *
     * @returns {Promise<void>}
     */
    async loadDomain() {
      this.is_loading = true
      this.load_error = ''

      try {
        this.applyDomain(await fetchState())
      } catch (error) {
        this.load_error = error.message
      } finally {
        this.is_loading = false
      }
    },

    /**
     * Устанавливает фильтр периода.
     *
     * @param {string} period_from
     * @param {string} period_to
     * @returns {void}
     */
    setPeriod(period_from, period_to) {
      this.period_from = period_from
      this.period_to = period_to
    },

    /**
     * Включает или снимает фильтр по товару.
     *
     * @param {number|null} product_id
     * @returns {void}
     */
    selectProduct(product_id) {
      this.selected_product_id = this.selected_product_id === product_id ? null : product_id
    },

    /**
     * Включает или снимает фильтр по маркетплейсу.
     *
     * @param {string} marketplace
     * @returns {void}
     */
    selectMarketplace(marketplace) {
      this.selected_marketplace = this.selected_marketplace === marketplace ? '' : marketplace
    },

    /**
     * Сбрасывает все активные фильтры витрины.
     *
     * @returns {void}
     */
    clearAllFilters() {
      this.period_from = ''
      this.period_to = ''
      this.selected_product_id = null
      this.selected_marketplace = ''
    },

    /**
     * Переключает свёрнутое состояние боковой панели на десктопе.
     *
     * @returns {void}
     */
    toggleSidebar() {
      this.is_sidebar_collapsed = !this.is_sidebar_collapsed
    },

    /**
     * Открывает или закрывает мобильную боковую панель.
     *
     * @param {boolean} is_open
     * @returns {void}
     */
    setMobileSidebar(is_open) {
      this.is_mobile_sidebar_open = is_open
    },

    /**
     * Открывает детализацию продажи.
     *
     * @param {number|null} sale_id
     * @returns {void}
     */
    selectSale(sale_id) {
      this.selected_sale_id = sale_id
    },

    /**
     * Добавляет поступление через API.
     *
     * @param {object} payload
     * @returns {Promise<boolean>}
     */
    async createPurchase(payload) {
      try {
        this.applyDomain(await createPurchaseRequest(payload))
        return true
      } catch (error) {
        this.form_error = error.message
        return false
      }
    },

    /**
     * Добавляет продажу через API.
     *
     * @param {object} payload
     * @returns {Promise<boolean>}
     */
    async createSale(payload) {
      try {
        this.applyDomain(await createSaleRequest(payload))
        return true
      } catch (error) {
        this.form_error = error.message
        return false
      }
    },

    /**
     * Возвращает демо-данные задания.
     *
     * @returns {Promise<void>}
     */
    async resetDemo() {
      try {
        this.applyDomain(await resetDemoRequest())
        this.clearAllFilters()
        this.selected_sale_id = null
      } catch (error) {
        this.form_error = error.message
      }
    },
  },
})
