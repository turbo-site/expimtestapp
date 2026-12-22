-- Схема модуля управленческой аналитики.
-- Backend на Python поднимает эти таблицы в SQLite.

PRAGMA foreign_keys = ON;

CREATE TABLE products (
  id INTEGER PRIMARY KEY,
  sku TEXT NOT NULL UNIQUE,
  name TEXT NOT NULL
);

CREATE TABLE marketplace_listings (
  id INTEGER PRIMARY KEY,
  product_id INTEGER NOT NULL REFERENCES products(id),
  marketplace TEXT NOT NULL CHECK (marketplace IN ('ozon', 'wb')),
  external_sku TEXT NOT NULL,
  UNIQUE (marketplace, external_sku),
  UNIQUE (product_id, marketplace)
);

CREATE TABLE purchases (
  id INTEGER PRIMARY KEY,
  product_id INTEGER NOT NULL REFERENCES products(id),
  purchase_date TEXT NOT NULL,
  qty INTEGER NOT NULL CHECK (qty > 0),
  unit_cost_kop INTEGER NOT NULL CHECK (unit_cost_kop >= 0),
  doc_no TEXT,
  external_id TEXT UNIQUE
);

CREATE TABLE sales (
  id INTEGER PRIMARY KEY,
  product_id INTEGER NOT NULL REFERENCES products(id),
  marketplace TEXT NOT NULL CHECK (marketplace IN ('ozon', 'wb')),
  sale_date TEXT NOT NULL,
  qty INTEGER NOT NULL CHECK (qty > 0),
  unit_price_kop INTEGER NOT NULL CHECK (unit_price_kop >= 0),
  external_id TEXT,
  UNIQUE (marketplace, external_id)
);

CREATE TABLE returns (
  id INTEGER PRIMARY KEY,
  sale_id INTEGER NOT NULL REFERENCES sales(id),
  return_date TEXT NOT NULL,
  qty INTEGER NOT NULL CHECK (qty > 0),
  external_id TEXT UNIQUE
);

CREATE TABLE expenses (
  id INTEGER PRIMARY KEY,
  sale_id INTEGER NOT NULL REFERENCES sales(id),
  kind TEXT NOT NULL CHECK (kind IN ('commission', 'logistics', 'ads', 'other')),
  amount_kop INTEGER NOT NULL CHECK (amount_kop >= 0),
  external_id TEXT UNIQUE
);

CREATE TABLE fifo_consumptions (
  id INTEGER PRIMARY KEY,
  sale_id INTEGER NOT NULL REFERENCES sales(id),
  purchase_id INTEGER NOT NULL REFERENCES purchases(id),
  qty INTEGER NOT NULL CHECK (qty > 0),
  unit_cost_kop INTEGER NOT NULL CHECK (unit_cost_kop >= 0),
  UNIQUE (sale_id, purchase_id)
);

CREATE TABLE ledger_entries (
  id INTEGER PRIMARY KEY,
  entry_date TEXT NOT NULL,
  account TEXT NOT NULL CHECK (account IN ('revenue', 'cogs', 'expense', 'inventory', 'cash', 'profit')),
  amount_kop INTEGER NOT NULL,
  ref_type TEXT NOT NULL,
  ref_id INTEGER NOT NULL
);

CREATE TABLE raw_events (
  id INTEGER PRIMARY KEY,
  source TEXT NOT NULL,
  external_id TEXT NOT NULL,
  event_type TEXT NOT NULL,
  payload TEXT NOT NULL,
  payload_hash TEXT NOT NULL,
  received_at TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'new',
  UNIQUE (source, external_id, event_type)
);

CREATE TABLE raw_event_history (
  id INTEGER PRIMARY KEY,
  raw_event_id INTEGER NOT NULL REFERENCES raw_events(id),
  payload TEXT NOT NULL,
  payload_hash TEXT NOT NULL,
  received_at TEXT NOT NULL
);

CREATE TABLE sync_runs (
  id INTEGER PRIMARY KEY,
  source TEXT NOT NULL,
  started_at TEXT NOT NULL,
  finished_at TEXT,
  status TEXT NOT NULL,
  rows_received INTEGER NOT NULL DEFAULT 0,
  rows_applied INTEGER NOT NULL DEFAULT 0,
  error TEXT
);

CREATE INDEX idx_purchases_fifo ON purchases (product_id, purchase_date, id);
CREATE INDEX idx_sales_product_date ON sales (product_id, sale_date, id);
CREATE INDEX idx_sales_marketplace_date ON sales (marketplace, sale_date);
CREATE INDEX idx_expenses_sale ON expenses (sale_id);
CREATE INDEX idx_fifo_sale ON fifo_consumptions (sale_id);
CREATE INDEX idx_ledger_ref ON ledger_entries (ref_type, ref_id);
CREATE INDEX idx_raw_events_status ON raw_events (status, received_at);
