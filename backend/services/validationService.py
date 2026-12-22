from datetime import datetime

MARKETPLACE_IDS = ('ozon', 'wb')
EXPENSE_KIND_IDS = ('commission', 'logistics', 'ads', 'other')


def isIsoDate(value):
    """
    Проверяет календарную дату в формате YYYY-MM-DD.

    @param {str} value
    @returns {bool}
    """
    if not isinstance(value, str):
        return False

    try:
        parsed = datetime.strptime(value, '%Y-%m-%d')
    except ValueError:
        return False

    return parsed.strftime('%Y-%m-%d') == value


def isPositiveInt(qty):
    """
    Проверяет положительное целое количество.

    @param {int} qty
    @returns {bool}
    """
    return isinstance(qty, int) and not isinstance(qty, bool) and qty > 0


def isNonNegativeInt(amount_kop):
    """
    Проверяет неотрицательную сумму в копейках.

    @param {int} amount_kop
    @returns {bool}
    """
    return isinstance(amount_kop, int) and not isinstance(amount_kop, bool) and amount_kop >= 0


def validatePurchase(payload, products):
    """
    Валидирует поступление и возвращает текст ошибки.

    @param {dict} payload
    @param {list[dict]} products
    @returns {str}
    """
    if not any(product['id'] == payload.get('product_id') for product in products):
        return 'Выберите товар'

    if not isIsoDate(payload.get('purchase_date')):
        return 'Укажите корректную дату поступления'

    if not isPositiveInt(payload.get('qty')):
        return 'Количество должно быть целым числом больше нуля'

    if not isNonNegativeInt(payload.get('unit_cost_kop')):
        return 'Закупочная цена должна быть целым числом копеек'

    return ''


def validateSale(payload, products):
    """
    Валидирует продажу и расходы, возвращает текст ошибки.

    @param {dict} payload
    @param {list[dict]} products
    @returns {str}
    """
    if not any(product['id'] == payload.get('product_id') for product in products):
        return 'Выберите товар'

    if payload.get('marketplace') not in MARKETPLACE_IDS:
        return 'Выберите площадку'

    if not isIsoDate(payload.get('sale_date')):
        return 'Укажите корректную дату продажи'

    if not isPositiveInt(payload.get('qty')):
        return 'Количество должно быть целым числом больше нуля'

    if not isNonNegativeInt(payload.get('unit_price_kop')):
        return 'Цена продажи должна быть целым числом копеек'

    for expense in payload.get('expenses') or []:
        if expense.get('kind') not in EXPENSE_KIND_IDS or not isNonNegativeInt(expense.get('amount_kop')):
            return 'Проверьте виды и суммы расходов'

    return ''
