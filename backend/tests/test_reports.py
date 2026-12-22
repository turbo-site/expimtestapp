from seedData import SEED_DATA
from services.fifoService import recalculateFifo
from services.operationService import addSale
from services.reportService import buildReports, buildSaleDetails
from services.stateService import loadDomain, resetDemo


def reportsFor(period_from='', period_to=''):
    """
    Собирает отчёт по seed и периоду.

    @param {str} period_from
    @param {str} period_to
    @returns {dict}
    """
    fifo_result = recalculateFifo(SEED_DATA['purchases'], SEED_DATA['sales'])
    return buildReports({
        'products': SEED_DATA['products'],
        'purchases': SEED_DATA['purchases'],
        'sales': SEED_DATA['sales'],
        'expenses': SEED_DATA['expenses'],
        'consumptions': fifo_result['consumptions'],
        'period_from': period_from,
        'period_to': period_to,
        'product_id': None,
    })


def testSeedReportsMatchEtalon():
    """
    Сверяет эталон демо-данных.

    @returns {None}
    """
    reports = reportsFor()

    assert reports['summary']['revenue_kop'] == 1018000
    assert reports['summary']['cogs_kop'] == 420500
    assert reports['summary']['expenses_kop'] == 252100
    assert reports['summary']['gross_profit_kop'] == 597500
    assert reports['summary']['net_profit_kop'] == 345400
    assert reports['summary']['net_margin'] == 33.93
    assert reports['summary']['stock_value_kop'] == 448500
    assert reports['summary']['sales_count'] == 4
    assert reports['summary']['units_sold'] == 12
    assert reports['summary']['avg_check_kop'] == 254500
    assert reports['summary']['drr'] == 5.01
    assert next(row['profit_kop'] for row in reports['by_marketplace'] if row['marketplace'] == 'ozon') == 221600
    assert next(row['profit_kop'] for row in reports['by_marketplace'] if row['marketplace'] == 'wb') == 123800


def testPeriodFilterKeepsFifo():
    """
    Проверяет фильтр 22.11–25.11.

    @returns {None}
    """
    reports = reportsFor('2026-11-22', '2026-11-25')

    assert reports['summary']['revenue_kop'] == 860000
    assert reports['summary']['cogs_kop'] == 358500
    assert reports['summary']['expenses_kop'] == 205400
    assert reports['summary']['net_profit_kop'] == 296100
    assert reports['summary']['net_margin'] == 34.43
    assert reports['summary']['stock_value_kop'] == 510500


def testSaleDetailsFifoLayers():
    """
    Проверяет слои FIFO первой продажи.

    @returns {None}
    """
    fifo_result = recalculateFifo(SEED_DATA['purchases'], SEED_DATA['sales'])
    details = buildSaleDetails({
        'sale_id': 1,
        'products': SEED_DATA['products'],
        'purchases': SEED_DATA['purchases'],
        'sales': SEED_DATA['sales'],
        'expenses': SEED_DATA['expenses'],
        'consumptions': fifo_result['consumptions'],
    })

    assert details['cogs_kop'] == 213500
    assert details['profit_kop'] == 164200
    assert details['margin'] == 33.17


def testAddSaleRecalculatesSummary():
    """
    Проверяет пересчёт после новой продажи.

    @returns {None}
    """
    resetDemo()
    addSale({
        'product_id': 3,
        'marketplace': 'wb',
        'sale_date': '2026-11-29',
        'qty': 1,
        'unit_price_kop': 79000,
        'expenses': [{'kind': 'commission', 'amount_kop': 12000}],
    })
    domain = loadDomain()
    fifo_result = recalculateFifo(domain['purchases'], domain['sales'])
    reports = buildReports({
        **domain,
        'consumptions': fifo_result['consumptions'],
        'period_from': '',
        'period_to': '',
        'product_id': None,
    })

    assert reports['summary']['revenue_kop'] == 1097000
    assert reports['summary']['stock_value_kop'] == 417500
