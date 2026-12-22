import pytest

from seedData import SEED_DATA
from services.fifoService import InsufficientStockError, recalculateFifo, stockAsOf
from services.operationService import addSale
from services.stateService import resetDemo


def testFifoMugLayers():
    """
    Проверяет порядок FIFO для термокружки.

    @returns {None}
    """
    fifo_result = recalculateFifo(SEED_DATA['purchases'], SEED_DATA['sales'])
    sale_one = [layer for layer in fifo_result['consumptions'] if layer['sale_id'] == 1]
    sale_three = [layer for layer in fifo_result['consumptions'] if layer['sale_id'] == 3]
    stock_mug = [
        batch for batch in fifo_result['batches']
        if batch['product_id'] == 1 and batch['remaining_qty'] > 0
    ]

    assert [(layer['purchase_id'], layer['qty'], layer['unit_cost_kop']) for layer in sale_one] == [
        (1, 4, 42000),
        (3, 1, 45500),
    ]
    assert [(layer['purchase_id'], layer['qty'], layer['unit_cost_kop']) for layer in sale_three] == [
        (3, 2, 45500),
    ]
    assert [(batch['purchase_id'], batch['remaining_qty'], batch['unit_cost_kop']) for batch in stock_mug] == [
        (3, 3, 45500),
    ]


def testStockAsOfKeepsLaterSalesOut():
    """
    Проверяет остатки на дату без продаж после неё.

    @returns {None}
    """
    fifo_result = recalculateFifo(SEED_DATA['purchases'], SEED_DATA['sales'])
    stock_rows = stockAsOf(SEED_DATA['purchases'], SEED_DATA['sales'], fifo_result['consumptions'], '2026-11-25')
    stock_value_kop = sum(row['remaining_qty'] * row['unit_cost_kop'] for row in stock_rows)

    assert stock_value_kop == 510500


def testSaleOverStockRejected():
    """
    Проверяет отказ продажи сверх остатка.

    @returns {None}
    """
    resetDemo()

    with pytest.raises(InsufficientStockError):
        addSale({
            'product_id': 1,
            'marketplace': 'ozon',
            'sale_date': '2026-11-29',
            'qty': 5,
            'unit_price_kop': 99000,
            'expenses': [],
        })
