class InsufficientStockError(ValueError):
    """
    Ошибка нехватки остатка при FIFO-списании.
    """

    def __init__(self, product_id, sale_date, missing_qty):
        """
        @param {int} product_id
        @param {str} sale_date
        @param {int} missing_qty
        """
        super().__init__(f'Недостаточно остатка на {sale_date}: не хватает {missing_qty} шт.')
        self.product_id = product_id
        self.sale_date = sale_date
        self.missing_qty = missing_qty


def compareByDateId(date_field):
    """
    Сравнивает операции по дате и идентификатору.

    @param {str} date_field
    @returns {callable}
    """
    def compare(row):
        return (row[date_field], row['id'])

    return compare


def groupBy(rows, key):
    """
    Группирует записи по ключу.

    @param {list[dict]} rows
    @param {str} key
    @returns {dict}
    """
    groups = {}
    for row in rows:
        groups.setdefault(row[key], []).append(row)
    return groups


def recalculateFifo(purchases, sales):
    """
    Пересчитывает FIFO-списания и остатки партий по всем товарам.

    @param {list[dict]} purchases
    @param {list[dict]} sales
    @returns {dict}
    """
    purchases_by_product = groupBy(purchases, 'product_id')
    sales_by_product = groupBy(sales, 'product_id')
    product_ids = {row['product_id'] for row in purchases} | {row['product_id'] for row in sales}
    consumptions = []
    batches = []

    for product_id in product_ids:
        product_purchases = sorted(purchases_by_product.get(product_id, []), key=compareByDateId('purchase_date'))
        product_sales = sorted(sales_by_product.get(product_id, []), key=compareByDateId('sale_date'))
        remaining = [
            {
                'purchase_id': purchase['id'],
                'product_id': product_id,
                'purchase_date': purchase['purchase_date'],
                'qty': purchase['qty'],
                'remaining_qty': purchase['qty'],
                'unit_cost_kop': purchase['unit_cost_kop'],
                'doc_no': purchase.get('doc_no'),
            }
            for purchase in product_purchases
        ]

        for sale in product_sales:
            need = sale['qty']

            for batch in remaining:
                if need == 0:
                    break

                if batch['purchase_date'] > sale['sale_date'] or batch['remaining_qty'] <= 0:
                    continue

                take = min(batch['remaining_qty'], need)
                consumptions.append({
                    'sale_id': sale['id'],
                    'purchase_id': batch['purchase_id'],
                    'product_id': product_id,
                    'qty': take,
                    'unit_cost_kop': batch['unit_cost_kop'],
                    'purchase_date': batch['purchase_date'],
                })
                batch['remaining_qty'] -= take
                need -= take

            if need > 0:
                raise InsufficientStockError(product_id, sale['sale_date'], need)

        batches.extend(remaining)

    return {'consumptions': consumptions, 'batches': batches}


def saleCogs(consumptions, sale_id):
    """
    Считает себестоимость продажи по FIFO-слоям.

    @param {list[dict]} consumptions
    @param {int} sale_id
    @returns {int}
    """
    return sum(
        layer['qty'] * layer['unit_cost_kop']
        for layer in consumptions
        if layer['sale_id'] == sale_id
    )


def stockAsOf(purchases, sales, consumptions, as_of):
    """
    Возвращает остатки партий на дату.

    @param {list[dict]} purchases
    @param {list[dict]} sales
    @param {list[dict]} consumptions
    @param {str} as_of
    @returns {list[dict]}
    """
    sale_ids = {
        sale['id']
        for sale in sales
        if not as_of or sale['sale_date'] <= as_of
    }
    consumed_by_purchase = {}

    for layer in consumptions:
        if layer['sale_id'] not in sale_ids:
            continue
        consumed_by_purchase[layer['purchase_id']] = consumed_by_purchase.get(layer['purchase_id'], 0) + layer['qty']

    stock_rows = []
    for purchase in purchases:
        if as_of and purchase['purchase_date'] > as_of:
            continue

        remaining_qty = purchase['qty'] - consumed_by_purchase.get(purchase['id'], 0)
        if remaining_qty > 0:
            stock_rows.append({**purchase, 'remaining_qty': remaining_qty})

    return stock_rows
