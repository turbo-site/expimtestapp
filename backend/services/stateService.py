from db import fetchAll, getConnection, initDb
from seedData import SEED_DATA
from services.fifoService import recalculateFifo


def loadDomain(conn=None):
    """
    Читает доменные коллекции из SQLite.

    @param {sqlite3.Connection|None} conn
    @returns {dict}
    """
    owns_conn = conn is None
    conn = conn or getConnection()

    try:
        return {
            'products': fetchAll(conn, 'SELECT id, sku, name FROM products ORDER BY id'),
            'listings': fetchAll(
                conn,
                'SELECT id, product_id, marketplace, external_sku FROM marketplace_listings ORDER BY id',
            ),
            'purchases': fetchAll(
                conn,
                'SELECT id, product_id, purchase_date, qty, unit_cost_kop, doc_no FROM purchases ORDER BY id',
            ),
            'sales': fetchAll(
                conn,
                'SELECT id, product_id, marketplace, sale_date, qty, unit_price_kop FROM sales ORDER BY id',
            ),
            'expenses': fetchAll(conn, 'SELECT id, sale_id, kind, amount_kop FROM expenses ORDER BY id'),
        }
    finally:
        if owns_conn:
            conn.close()


def persistFifo(conn, domain):
    """
    Пересчитывает FIFO и записывает слои списания.

    @param {sqlite3.Connection} conn
    @param {dict} domain
    @returns {dict}
    """
    fifo_result = recalculateFifo(domain['purchases'], domain['sales'])
    conn.execute('DELETE FROM fifo_consumptions')

    for layer in fifo_result['consumptions']:
        conn.execute(
            '''
            INSERT INTO fifo_consumptions (sale_id, purchase_id, qty, unit_cost_kop)
            VALUES (?, ?, ?, ?)
            ''',
            (layer['sale_id'], layer['purchase_id'], layer['qty'], layer['unit_cost_kop']),
        )

    return fifo_result


def clearDomain(conn):
    """
    Удаляет доменные данные, сохраняя схему.

    @param {sqlite3.Connection} conn
    @returns {None}
    """
    for table in (
        'fifo_consumptions',
        'expenses',
        'returns',
        'sales',
        'purchases',
        'marketplace_listings',
        'products',
        'ledger_entries',
    ):
        conn.execute(f'DELETE FROM {table}')


def insertSeed(conn):
    """
    Записывает демо-данные задания.

    @param {sqlite3.Connection} conn
    @returns {None}
    """
    for product in SEED_DATA['products']:
        conn.execute(
            'INSERT INTO products (id, sku, name) VALUES (?, ?, ?)',
            (product['id'], product['sku'], product['name']),
        )

    for listing in SEED_DATA['listings']:
        conn.execute(
            '''
            INSERT INTO marketplace_listings (id, product_id, marketplace, external_sku)
            VALUES (?, ?, ?, ?)
            ''',
            (listing['id'], listing['product_id'], listing['marketplace'], listing['external_sku']),
        )

    for purchase in SEED_DATA['purchases']:
        conn.execute(
            '''
            INSERT INTO purchases (id, product_id, purchase_date, qty, unit_cost_kop, doc_no)
            VALUES (?, ?, ?, ?, ?, ?)
            ''',
            (
                purchase['id'],
                purchase['product_id'],
                purchase['purchase_date'],
                purchase['qty'],
                purchase['unit_cost_kop'],
                purchase['doc_no'],
            ),
        )

    for sale in SEED_DATA['sales']:
        conn.execute(
            '''
            INSERT INTO sales (id, product_id, marketplace, sale_date, qty, unit_price_kop)
            VALUES (?, ?, ?, ?, ?, ?)
            ''',
            (
                sale['id'],
                sale['product_id'],
                sale['marketplace'],
                sale['sale_date'],
                sale['qty'],
                sale['unit_price_kop'],
            ),
        )

    for expense in SEED_DATA['expenses']:
        conn.execute(
            'INSERT INTO expenses (id, sale_id, kind, amount_kop) VALUES (?, ?, ?, ?)',
            (expense['id'], expense['sale_id'], expense['kind'], expense['amount_kop']),
        )


def seedIfEmpty():
    """
    Инициализирует схему и заполняет демо-данные при пустой БД.

    @returns {None}
    """
    initDb()
    conn = getConnection()
    try:
        product_count = conn.execute('SELECT COUNT(*) AS qty FROM products').fetchone()['qty']
        if product_count == 0:
            insertSeed(conn)
            persistFifo(conn, loadDomain(conn))
            conn.commit()
    finally:
        conn.close()


def resetDemo():
    """
    Возвращает SQLite к демо-данным задания.

    @returns {dict}
    """
    initDb()
    conn = getConnection()
    try:
        clearDomain(conn)
        insertSeed(conn)
        persistFifo(conn, loadDomain(conn))
        conn.commit()
        return loadDomain(conn)
    finally:
        conn.close()


def nextId(conn, table):
    """
    Возвращает следующий числовой идентификатор таблицы.

    @param {sqlite3.Connection} conn
    @param {str} table
    @returns {int}
    """
    row = conn.execute(f'SELECT COALESCE(MAX(id), 0) AS max_id FROM {table}').fetchone()
    return row['max_id'] + 1
