"""CSV import, indexed support queries, status replies and editable drafts."""
import csv
import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path

SCHEMA = '''
CREATE TABLE orders (
 order_id TEXT PRIMARY KEY, customer_phone TEXT NOT NULL, customer_name TEXT NOT NULL,
 created_at TEXT NOT NULL, status TEXT NOT NULL CHECK(status IN ('packed','shipped','delivered','returned')),
 courier TEXT NOT NULL, awb TEXT NOT NULL, pincode TEXT NOT NULL, items TEXT NOT NULL,
 total REAL NOT NULL CHECK(total >= 0), shipped_at TEXT NOT NULL
);
CREATE INDEX orders_customer_latest ON orders(customer_phone, created_at DESC, order_id DESC);
CREATE UNIQUE INDEX orders_awb ON orders(awb) WHERE awb <> '';
CREATE INDEX orders_shipping_age ON orders(status, shipped_at);
CREATE TABLE tickets (
 ticket_id TEXT PRIMARY KEY, customer_phone TEXT NOT NULL, created_at TEXT NOT NULL,
 channel TEXT NOT NULL, message TEXT NOT NULL, status TEXT NOT NULL CHECK(status IN ('open','closed'))
);
CREATE INDEX tickets_status_customer ON tickets(status, customer_phone);
CREATE TABLE drafts (
 ticket_id TEXT PRIMARY KEY REFERENCES tickets(ticket_id), body TEXT NOT NULL, updated_at TEXT NOT NULL
);
'''

def parse_time(value):
    dt = datetime.fromisoformat(value)
    if dt.tzinfo is not None:
        raise ValueError('Use timezone-free local timestamps (Asia/Kolkata).')
    return dt

def connect(path):
    path = Path(path)
    if not path.is_file():
        raise ValueError('Database missing. Run python -m part_c.cli init first.')
    conn = sqlite3.connect(str(path))
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA foreign_keys = ON')
    return conn

def initialize(path, source):
    path, source = Path(path), Path(source)
    # Validate inputs before reserving a new database; never overwrite support drafts.
    rows = {}
    for name in ['orders', 'tickets']:
        with (source / f'{name}.csv').open(encoding='utf-8-sig', newline='') as stream:
            rows[name] = list(csv.DictReader(stream))
        for row in rows[name]:
            created = parse_time(row['created_at'])
            if name == 'orders' and row['shipped_at']:
                if parse_time(row['shipped_at']) < created:
                    raise ValueError('Shipment timestamp cannot precede order creation.')
                if row['status'] == 'packed':
                    raise ValueError('A packed order cannot already have a shipment timestamp.')
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb'):
        pass
    conn = sqlite3.connect(str(path))
    try:
        conn.executescript(SCHEMA)
        from .generate_data import ORDER_FIELDS, TICKET_FIELDS
        with conn:
            for name, fields in [('orders', ORDER_FIELDS), ('tickets', TICKET_FIELDS)]:
                placeholders = ','.join('?' for _ in fields)
                conn.executemany(f'INSERT INTO {name} VALUES ({placeholders})',
                                 [[row[field] for field in fields] for row in rows[name]])
    except Exception:
        conn.close()
        path.unlink()  # Only the new file reserved above; existing databases never reach here.
        raise
    finally:
        conn.close()
    return len(rows['orders']), len(rows['tickets'])

def search(conn, value):
    value = value.strip()
    if not value:
        raise ValueError('Search value cannot be empty.')
    # Exact matches avoid ambiguous partial phone/order matches and use indexes.
    phones = {r[0] for r in conn.execute('SELECT customer_phone FROM orders WHERE customer_phone=?', (value,))}
    for field in ['order_id', 'awb']:
        phones.update(r[0] for r in conn.execute(
            f"SELECT customer_phone FROM orders WHERE {field}=? AND {field}<>''", (value,)))
    result = []
    for phone in sorted(phones):
        result.extend(dict(r) for r in conn.execute(
            'SELECT * FROM orders WHERE customer_phone=? ORDER BY created_at DESC, order_id DESC', (phone,)))
    return result

def suggestion(order):
    if order is None:
        return "I'm sorry, I couldn't find an order linked to this phone number. Please share your order number so our support team can check."
    label = f"order {order['order_id']}"
    status = order['status']
    if status == 'packed':
        return f"Your {label} is packed and awaiting shipment. Tracking details are not available yet. Our support team can check for an update."
    if status == 'shipped':
        tracking = f" with {order['courier']} (AWB: {order['awb']})" if order['courier'] and order['awb'] else ''
        return f"Your {label} has shipped{tracking}. We don't have a confirmed delivery date here. Our support team can check the latest courier update."
    if status == 'delivered':
        return f"Our records mark your {label} as delivered. If you haven't received it, please let our support team know so they can investigate."
    if status == 'returned':
        return f"Our records mark your {label} as returned. I'm sorry for the inconvenience. Our support team can review the next steps; a refund is not confirmed by this record."
    raise ValueError('Unsupported order status.')

def open_tickets(conn):
    result = []
    for ticket in conn.execute("SELECT * FROM tickets WHERE status='open' ORDER BY created_at DESC, ticket_id DESC"):
        item = dict(ticket)
        latest = conn.execute('SELECT * FROM orders WHERE customer_phone=? ORDER BY created_at DESC, order_id DESC LIMIT 1',
                              (item['customer_phone'],)).fetchone()
        item['latest_order'] = dict(latest) if latest else None
        item['suggested_reply'] = suggestion(item['latest_order'])
        draft = conn.execute('SELECT body FROM drafts WHERE ticket_id=?', (item['ticket_id'],)).fetchone()
        item['draft'] = draft['body'] if draft else None
        item['open_ticket_count'] = conn.execute("SELECT COUNT(*) FROM tickets WHERE status='open' AND customer_phone=?",
                                                 (item['customer_phone'],)).fetchone()[0]
        result.append(item)
    return result

def flags(conn, as_of):
    cutoff = (parse_time(as_of) - timedelta(days=7)).isoformat()
    # Strictly more than seven days, not greater-than-or-equal; created_at is never a proxy.
    delayed = [dict(r) for r in conn.execute("SELECT * FROM orders WHERE status='shipped' AND shipped_at<>'' AND shipped_at<? ORDER BY shipped_at", (cutoff,))]
    unknown = [dict(r) for r in conn.execute("SELECT * FROM orders WHERE status='shipped' AND shipped_at='' ORDER BY order_id")]
    multiple = [dict(r) for r in conn.execute("SELECT customer_phone, COUNT(*) AS open_tickets FROM tickets WHERE status='open' GROUP BY customer_phone HAVING COUNT(*)>1 ORDER BY customer_phone")]
    return {'delayed_shipments': delayed, 'unknown_shipment_dates': unknown, 'multiple_open_tickets': multiple}

def save_draft(conn, ticket_id, body):
    if not body.strip():
        raise ValueError('Draft cannot be empty.')
    ticket = conn.execute('SELECT status FROM tickets WHERE ticket_id=?', (ticket_id,)).fetchone()
    if not ticket or ticket['status'] != 'open':
        raise ValueError('Draft requires an existing open ticket.')
    with conn:
        conn.execute('INSERT INTO drafts VALUES (?, ?, ?) ON CONFLICT(ticket_id) DO UPDATE SET body=excluded.body, updated_at=excluded.updated_at',
                     (ticket_id, body.strip(), datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z')))
