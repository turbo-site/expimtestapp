from services.fifoService import saleCogs, stockAsOf
from services.moneyService import calcMargin
from services.validationService import EXPENSE_KIND_IDS, MARKETPLACE_IDS


def inPeriod(value, period_from, period_to):
    """
    Проверяет, попадает ли дата в период включительно.

    @param {str} value
    @param {str} period_from
    @param {str} period_to
    @returns {bool}
    """
    if period_from and value < period_from:
        return False

    if period_to and value > period_to:
        return False

    return True


def saleExpenses(expenses, sale_id):
    """
    Суммирует расходы продажи.

    @param {list[dict]} expenses
    @param {int} sale_id
    @returns {int}
    """
    return sum(expense['amount_kop'] for expense in expenses if expense['sale_id'] == sale_id)


def emptyExpenseMap():
    """
    Собирает пустую структуру расходов по видам.

    @returns {dict}
    """
    return {kind: 0 for kind in EXPENSE_KIND_IDS}


def buildDailySeries(sale_rows):
    """
    Агрегирует продажи по датам в хронологическом порядке.

    @param {list[dict]} sale_rows
    @returns {list[dict]}
    """
    days_map = {}

    for row in sale_rows:
        day = days_map.setdefault(row['sale_date'], {
            'date': row['sale_date'],
            'sales_count': 0,
            'units_sold': 0,
            'revenue_kop': 0,
            'cogs_kop': 0,
            'expenses_kop': 0,
            'profit_kop': 0,
        })
        day['sales_count'] += 1
        day['units_sold'] += row['qty']
        day['revenue_kop'] += row['revenue_kop']
        day['cogs_kop'] += row['cogs_kop']
        day['expenses_kop'] += row['expenses_kop']
        day['profit_kop'] += row['profit_kop']

    series = []
    for date_key in sorted(days_map.keys()):
        day = days_map[date_key]
        series.append({
            **day,
            'margin': calcMargin(day['profit_kop'], day['revenue_kop']),
        })

    return series


def buildReports(payload):
    """
    Строит управленческие отчёты за период с учётом фильтров товара и площадки.

    @param {dict} payload
    @returns {dict}
    """
    products = payload['products']
    purchases = payload['purchases']
    sales = payload['sales']
    expenses = payload['expenses']
    consumptions = payload['consumptions']
    period_from = payload.get('period_from') or ''
    period_to = payload.get('period_to') or ''
    product_id = payload.get('product_id')
    marketplace = payload.get('marketplace') or ''

    sales_in_period = [
        sale for sale in sales
        if inPeriod(sale['sale_date'], period_from, period_to)
        and (not product_id or sale['product_id'] == product_id)
        and (not marketplace or sale['marketplace'] == marketplace)
    ]
    sale_ids = {sale['id'] for sale in sales_in_period}
    expenses_in_period = [expense for expense in expenses if expense['sale_id'] in sale_ids]
    stock_rows = stockAsOf(purchases, sales, consumptions, period_to)
    expense_map = emptyExpenseMap()

    for expense in expenses_in_period:
        expense_map[expense['kind']] += expense['amount_kop']

    revenue_kop = sum(sale['qty'] * sale['unit_price_kop'] for sale in sales_in_period)
    cogs_kop = sum(saleCogs(consumptions, sale['id']) for sale in sales_in_period)
    expenses_kop = sum(expense['amount_kop'] for expense in expenses_in_period)
    gross_profit_kop = revenue_kop - cogs_kop
    net_profit_kop = gross_profit_kop - expenses_kop
    sales_count = len(sales_in_period)
    units_sold = sum(sale['qty'] for sale in sales_in_period)
    avg_check_kop = round(revenue_kop / sales_count) if sales_count else None
    profit_per_unit_kop = round(net_profit_kop / units_sold) if units_sold else None
    stock_value_kop = sum(row['remaining_qty'] * row['unit_cost_kop'] for row in stock_rows)
    stock_units = sum(row['remaining_qty'] for row in stock_rows)

    by_product = []
    for product in products:
        if product_id and product['id'] != product_id:
            continue

        product_sales = [sale for sale in sales_in_period if sale['product_id'] == product['id']]
        product_sale_ids = {sale['id'] for sale in product_sales}
        product_revenue_kop = sum(sale['qty'] * sale['unit_price_kop'] for sale in product_sales)
        product_cogs_kop = sum(saleCogs(consumptions, sale['id']) for sale in product_sales)
        product_expenses_kop = sum(
            expense['amount_kop'] for expense in expenses if expense['sale_id'] in product_sale_ids
        )
        product_profit_kop = product_revenue_kop - product_cogs_kop - product_expenses_kop
        product_qty_sold = sum(sale['qty'] for sale in product_sales)
        product_stock = [row for row in stock_rows if row['product_id'] == product['id']]

        by_product.append({
            'product_id': product['id'],
            'sku': product['sku'],
            'name': product['name'],
            'sales_count': len(product_sales),
            'qty_sold': product_qty_sold,
            'revenue_kop': product_revenue_kop,
            'cogs_kop': product_cogs_kop,
            'expenses_kop': product_expenses_kop,
            'profit_kop': product_profit_kop,
            'margin': calcMargin(product_profit_kop, product_revenue_kop),
            'cogs_share': calcMargin(product_cogs_kop, product_revenue_kop),
            'expenses_share': calcMargin(product_expenses_kop, product_revenue_kop),
            'revenue_share': calcMargin(product_revenue_kop, revenue_kop),
            'profit_share': calcMargin(product_profit_kop, net_profit_kop) if net_profit_kop else None,
            'profit_per_unit_kop': round(product_profit_kop / product_qty_sold) if product_qty_sold else None,
            'stock_qty': sum(row['remaining_qty'] for row in product_stock),
            'stock_value_kop': sum(row['remaining_qty'] * row['unit_cost_kop'] for row in product_stock),
        })

    by_product.sort(key=lambda row: row['profit_kop'], reverse=True)

    by_marketplace = []
    for marketplace_id in MARKETPLACE_IDS:
        marketplace_sales = [sale for sale in sales_in_period if sale['marketplace'] == marketplace_id]
        marketplace_sale_ids = {sale['id'] for sale in marketplace_sales}
        marketplace_expenses = emptyExpenseMap()
        marketplace_revenue_kop = sum(sale['qty'] * sale['unit_price_kop'] for sale in marketplace_sales)
        marketplace_cogs_kop = sum(saleCogs(consumptions, sale['id']) for sale in marketplace_sales)

        for expense in expenses:
            if expense['sale_id'] in marketplace_sale_ids:
                marketplace_expenses[expense['kind']] += expense['amount_kop']

        marketplace_expenses_kop = sum(marketplace_expenses.values())
        marketplace_profit_kop = marketplace_revenue_kop - marketplace_cogs_kop - marketplace_expenses_kop
        marketplace_sales_count = len(marketplace_sales)

        by_marketplace.append({
            'marketplace': marketplace_id,
            'sales_count': marketplace_sales_count,
            'qty_sold': sum(sale['qty'] for sale in marketplace_sales),
            'revenue_kop': marketplace_revenue_kop,
            'cogs_kop': marketplace_cogs_kop,
            'expenses': marketplace_expenses,
            'expenses_kop': marketplace_expenses_kop,
            'profit_kop': marketplace_profit_kop,
            'margin': calcMargin(marketplace_profit_kop, marketplace_revenue_kop),
            'avg_check_kop': round(marketplace_revenue_kop / marketplace_sales_count) if marketplace_sales_count else None,
            'drr': calcMargin(marketplace_expenses['ads'], marketplace_revenue_kop),
            'revenue_share': calcMargin(marketplace_revenue_kop, revenue_kop),
        })

    sale_rows = []
    for sale in sales_in_period:
        product = next((item for item in products if item['id'] == sale['product_id']), None)
        revenue_item_kop = sale['qty'] * sale['unit_price_kop']
        cogs_item_kop = saleCogs(consumptions, sale['id'])
        expenses_item_kop = saleExpenses(expenses, sale['id'])
        profit_item_kop = revenue_item_kop - cogs_item_kop - expenses_item_kop
        sale_rows.append({
            **sale,
            'product_name': product['name'] if product else '—',
            'sku': product['sku'] if product else '—',
            'revenue_kop': revenue_item_kop,
            'cogs_kop': cogs_item_kop,
            'expenses_kop': expenses_item_kop,
            'profit_kop': profit_item_kop,
            'margin': calcMargin(profit_item_kop, revenue_item_kop),
        })

    sale_rows.sort(key=lambda row: (row['sale_date'], row['id']), reverse=True)

    return {
        'summary': {
            'revenue_kop': revenue_kop,
            'cogs_kop': cogs_kop,
            'expenses_kop': expenses_kop,
            'expenses': expense_map,
            'gross_profit_kop': gross_profit_kop,
            'gross_margin': calcMargin(gross_profit_kop, revenue_kop),
            'net_profit_kop': net_profit_kop,
            'net_margin': calcMargin(net_profit_kop, revenue_kop),
            'cogs_share': calcMargin(cogs_kop, revenue_kop),
            'expenses_share': calcMargin(expenses_kop, revenue_kop),
            'roi_on_cogs': calcMargin(net_profit_kop, cogs_kop) if cogs_kop else None,
            'stock_value_kop': stock_value_kop,
            'stock_units': stock_units,
            'sales_count': sales_count,
            'units_sold': units_sold,
            'avg_check_kop': avg_check_kop,
            'profit_per_unit_kop': profit_per_unit_kop,
            'drr': calcMargin(expense_map['ads'], revenue_kop),
        },
        'by_product': by_product,
        'by_marketplace': by_marketplace,
        'by_day': buildDailySeries(sale_rows),
        'sales': sale_rows,
        'stock': stock_rows,
    }


def buildSaleDetails(payload):
    """
    Собирает детализацию одной продажи.

    @param {dict} payload
    @returns {dict|None}
    """
    sale_id = payload['sale_id']
    products = payload['products']
    purchases = payload['purchases']
    sales = payload['sales']
    expenses = payload['expenses']
    consumptions = payload['consumptions']
    sale = next((item for item in sales if item['id'] == sale_id), None)

    if not sale:
        return None

    product = next((item for item in products if item['id'] == sale['product_id']), None)
    layers = []
    for layer in consumptions:
        if layer['sale_id'] != sale['id']:
            continue

        purchase = next((item for item in purchases if item['id'] == layer['purchase_id']), None)
        layers.append({
            **layer,
            'doc_no': (purchase or {}).get('doc_no') or f"Партия {layer['purchase_id']}",
            'amount_kop': layer['qty'] * layer['unit_cost_kop'],
        })

    sale_expense_rows = [expense for expense in expenses if expense['sale_id'] == sale['id']]
    revenue_kop = sale['qty'] * sale['unit_price_kop']
    cogs_kop = sum(layer['amount_kop'] for layer in layers)
    expenses_kop = sum(expense['amount_kop'] for expense in sale_expense_rows)
    profit_kop = revenue_kop - cogs_kop - expenses_kop

    return {
        'sale': sale,
        'product': product,
        'layers': layers,
        'expenses': sale_expense_rows,
        'revenue_kop': revenue_kop,
        'cogs_kop': cogs_kop,
        'expenses_kop': expenses_kop,
        'gross_profit_kop': revenue_kop - cogs_kop,
        'profit_kop': profit_kop,
        'margin': calcMargin(profit_kop, revenue_kop),
    }
