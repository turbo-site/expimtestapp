from fastapi.testclient import TestClient

from app import app
from services.stateService import resetDemo


def testStateAndReportsApi():
    """
    Проверяет выдачу состояния и эталонного отчёта.

    @returns {None}
    """
    resetDemo()

    with TestClient(app) as client:
        state = client.get('/api/state').json()
        reports = client.get('/api/reports').json()

        assert len(state['products']) == 3
        assert len(state['sales']) == 4
        assert reports['summary']['revenue_kop'] == 1018000
        assert reports['summary']['net_profit_kop'] == 345400
        assert reports['summary']['stock_units'] == 16
        assert len(reports['by_day']) == 4

        ozon_reports = client.get('/api/reports', params={'marketplace': 'ozon'}).json()
        assert ozon_reports['summary']['revenue_kop'] == 642000
        assert ozon_reports['summary']['net_profit_kop'] == 221600


def testCreateSaleApiRejectsOverStock():
    """
    Проверяет отказ API при продаже сверх остатка.

    @returns {None}
    """
    resetDemo()

    with TestClient(app) as client:
        response = client.post('/api/sales', json={
            'product_id': 1,
            'marketplace': 'ozon',
            'sale_date': '2026-11-29',
            'qty': 5,
            'unit_price_kop': 99000,
            'expenses': [],
        })

        assert response.status_code == 409
        assert 'Недостаточно остатка' in response.json()['detail']
