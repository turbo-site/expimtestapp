from fastapi import APIRouter, Query

from services.fifoService import recalculateFifo
from services.reportService import buildReports, buildSaleDetails
from services.stateService import loadDomain, resetDemo

router = APIRouter()


@router.get('/health')
def health():
    """
    Проверяет, что API доступен.

    @returns {dict}
    """
    return {'status': 'ok'}


@router.get('/state')
def getState():
    """
    Возвращает доменные коллекции дашборда.

    @returns {dict}
    """
    return loadDomain()


@router.get('/reports')
def getReports(
    period_from: str = Query(''),
    period_to: str = Query(''),
    product_id: int | None = Query(None),
    marketplace: str = Query(''),
):
    """
    Возвращает управленческие отчёты за период.

    @param {str} period_from
    @param {str} period_to
    @param {int|None} product_id
    @param {str} marketplace
    @returns {dict}
    """
    domain = loadDomain()
    fifo_result = recalculateFifo(domain['purchases'], domain['sales'])
    return buildReports({
        **domain,
        'consumptions': fifo_result['consumptions'],
        'period_from': period_from,
        'period_to': period_to,
        'product_id': product_id,
        'marketplace': marketplace,
    })


@router.get('/sales/{sale_id}')
def getSaleDetails(sale_id: int):
    """
    Возвращает детализацию продажи.

    @param {int} sale_id
    @returns {dict}
    """
    domain = loadDomain()
    fifo_result = recalculateFifo(domain['purchases'], domain['sales'])
    details = buildSaleDetails({
        **domain,
        'sale_id': sale_id,
        'consumptions': fifo_result['consumptions'],
    })

    if not details:
        raise ValueError('Продажа не найдена')

    return details


@router.post('/reset')
def resetState():
    """
    Сбрасывает демо-данные задания.

    @returns {dict}
    """
    return resetDemo()
