import csv
import tempfile
import unittest
from pathlib import Path
from part_c.generate_data import generate, SEED_ORDERS, SEED_TICKETS
from part_c import store


class SupportToolTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        generate(self.root)
        self.db = self.root / 'support.sqlite3'
        store.initialize(self.db, self.root)
        self.conn = store.connect(self.db)
        self.addCleanup(self.conn.close)

    def test_generation_preserves_pdf_rows_and_has_1000_unique_orders(self):
        with (self.root / 'orders.csv').open(newline='', encoding='utf-8') as stream:
            rows = list(csv.reader(stream))[1:]
        self.assertEqual(len(rows), 1000)
        self.assertEqual(len({r[0] for r in rows}), 1000)
        self.assertEqual(rows[:4], SEED_ORDERS)
        with (self.root / 'tickets.csv').open(newline='', encoding='utf-8') as stream:
            self.assertEqual(list(csv.reader(stream))[1:3], SEED_TICKETS)
        other = self.root / 'again'
        generate(other)
        self.assertEqual((other/'orders.csv').read_bytes(), (self.root/'orders.csv').read_bytes())

    def test_all_three_search_keys_return_full_customer_history_newest_first(self):
        for query in ['9876500011', 'DB10231', 'DL883201']:
            with self.subTest(query=query):
                self.assertEqual([r['order_id'] for r in store.search(self.conn, query)], ['DB10233', 'DB10231'])

    def test_empty_unknown_and_sql_search_inputs(self):
        self.assertEqual(store.search(self.conn, 'MISSING'), [])
        self.assertEqual(store.search(self.conn, "' OR 1=1 --"), [])
        with self.assertRaises(ValueError):
            store.search(self.conn, ' ')

    def test_latest_order_suggestions_exclude_closed_tickets(self):
        tickets = {r['ticket_id']: r for r in store.open_tickets(self.conn)}
        self.assertNotIn('T507', tickets)
        self.assertEqual(tickets['T501']['latest_order']['order_id'], 'DB10233')
        self.assertIn('packed', tickets['T501']['suggested_reply'])
        self.assertIn('returned', tickets['T502']['suggested_reply'])
        self.assertIn('not confirmed', tickets['T502']['suggested_reply'])
        self.assertIn('delivered', tickets['T504']['suggested_reply'])
        self.assertIn('AWB:', tickets['T505']['suggested_reply'])
        self.assertIsNone(tickets['T506']['latest_order'])
        self.assertIn('share your order number', tickets['T506']['suggested_reply'])

    def test_delay_uses_shipment_time_strict_boundary_and_current_status(self):
        self.conn.execute("UPDATE orders SET status='packed', shipped_at='' WHERE order_id LIKE 'DB2%'")
        for order_id, shipped_at, status in [
            ('DB20000','2026-11-25T11:59:59','shipped'),
            ('DB20001','2026-11-25T12:00:00','shipped'),
            ('DB20002','2026-11-20T12:00:00','delivered'),
            ('DB20003','2026-11-20T12:00:00','returned'),
            ('DB20004','2026-12-03T12:00:00','shipped')]:
            self.conn.execute('UPDATE orders SET status=?, shipped_at=? WHERE order_id=?', (status, shipped_at, order_id))
        result = store.flags(self.conn, '2026-12-02T12:00:00')
        self.assertEqual([r['order_id'] for r in result['delayed_shipments']], ['DB20000'])
        self.assertEqual([r['order_id'] for r in result['unknown_shipment_dates']], ['DB10231'])
        self.assertEqual(result['multiple_open_tickets'], [{'customer_phone':'9876500011', 'open_tickets':2}])

    def test_edits_persist_and_do_not_change_ticket_or_order_status(self):
        store.save_draft(self.conn, 'T501', 'My reviewed reply')
        store.save_draft(self.conn, 'T501', 'Updated reviewed reply')
        with store.connect(self.db) as other:
            ticket = next(t for t in store.open_tickets(other) if t['ticket_id']=='T501')
            self.assertEqual(ticket['draft'], 'Updated reviewed reply')
            self.assertEqual(ticket['status'], 'open')
            self.assertEqual(ticket['latest_order']['status'], 'packed')
        other.close()
        for ticket, body in [('T507','x'), ('UNKNOWN','x'), ('T501','  ')]:
            with self.assertRaises(ValueError):
                store.save_draft(self.conn, ticket, body)

    def test_reinitialization_never_overwrites_existing_drafts(self):
        store.save_draft(self.conn, 'T501', 'Keep me')
        with self.assertRaises(FileExistsError):
            store.initialize(self.db, self.root)
        self.assertEqual(self.conn.execute('SELECT body FROM drafts').fetchone()[0], 'Keep me')
        with self.assertRaises(ValueError):
            generate(self.root)

    def test_indexes_support_customer_and_tracking_lookups(self):
        queries = [
            ("SELECT * FROM orders WHERE customer_phone=? ORDER BY created_at DESC, order_id DESC", '9876500011', 'orders_customer_latest'),
            ("SELECT customer_phone FROM orders WHERE awb=? AND awb<>''", 'DL883201', 'orders_awb'),
        ]
        for query, value, index in queries:
            plan = ' '.join(str(tuple(row)) for row in self.conn.execute('EXPLAIN QUERY PLAN '+query, (value,)))
            self.assertIn(index, plan)


if __name__ == '__main__':
    unittest.main()
