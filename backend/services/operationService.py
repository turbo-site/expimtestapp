from db import getConnection
from services.stateService import loadDomain, nextId, persistFifo
from services.validationService import validatePurchase, validateSale


def addPurchase(payload):
    """
    Добавляет поступление, пересчитывает FIFO и возвращает домен.

    @param {dict} payload
    @returns {dict}
    """
    conn = getConnection()
    try:
        domain = loadDomain(conn)
        error_text = validatePurchase(payload, domain['products'])
        if error_text:
            raise ValueError(error_text)

        conn.execute(
            '''
            INSERT INTO purchases (id, product_id, purchase_date, qty, unit_cost_kop, doc_no)
            VALUES (?, ?, ?, ?, ?, ?)
            ''',
            (
                nextId(conn, 'purchases'),
                payload['product_id'],
                payload['purchase_date'],
                payload['qty'],
                payload['unit_cost_kop'],
                payload.get('doc_no') or '',
            ),
        )
        next_domain = loadDomain(conn)
        persistFifo(conn, next_domain)
        conn.commit()
        return next_domain
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def addSale(payload):
    """
    Добавляет продажу с расходами, пересчитывает FIFO и возвращает домен.

    @param {dict} payload
    @returns {dict}
    """
    conn = getConnection()
    try:
        domain = loadDomain(conn)
        error_text = validateSale(payload, domain['products'])
        if error_text:
            raise ValueError(error_text)

        sale_id = nextId(conn, 'sales')
        conn.execute(
            '''
            INSERT INTO sales (id, product_id, marketplace, sale_date, qty, unit_price_kop)
            VALUES (?, ?, ?, ?, ?, ?)
            ''',
            (
                sale_id,
                payload['product_id'],
                payload['marketplace'],
                payload['sale_date'],
                payload['qty'],
                payload['unit_price_kop'],
            ),
        )

        for expense in payload.get('expenses') or []:
            if not expense.get('amount_kop'):
                continue

            conn.execute(
                'INSERT INTO expenses (id, sale_id, kind, amount_kop) VALUES (?, ?, ?, ?)',
                (nextId(conn, 'expenses'), sale_id, expense['kind'], expense['amount_kop']),
            )

        next_domain = loadDomain(conn)
        persistFifo(conn, next_domain)
        conn.commit()
        return next_domain
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
