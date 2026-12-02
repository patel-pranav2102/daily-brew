"""Run with python -m part_c.cli --help. No messages are sent externally."""
import argparse
import json
import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path
from . import store
from .generate_data import DATA

def display_order(order):
    print(f"{order['order_id']} | {order['created_at']} | {order['status']} | {order['customer_name']} | {order['customer_phone']}")
    print(f"  {order['items']} | INR {order['total']:.2f} | PIN {order['pincode']} | Courier: {order['courier'] or '-'} | AWB: {order['awb'] or '-'}")
    print(f"  Shipped at: {order['shipped_at'] or 'unknown / not recorded'}")

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--db', type=Path, default=DATA / 'support.sqlite3')
    parser.add_argument('--json', action='store_true', help='Machine-readable output for search, tickets and flags')
    sub = parser.add_subparsers(dest='command', required=True)
    init = sub.add_parser('init', help='Import CSVs into a new indexed SQLite database')
    init.add_argument('--data', type=Path, default=DATA)
    search = sub.add_parser('search', help="Exact phone, order ID or AWB; all customer's orders newest first")
    search.add_argument('query')
    sub.add_parser('tickets', help='Open tickets, latest orders, suggestions and saved drafts')
    flags = sub.add_parser('flags', help='Delayed shipments and customers with multiple open tickets')
    local_now = datetime.now(timezone(timedelta(hours=5, minutes=30))).replace(tzinfo=None)
    flags.add_argument('--as-of', default=local_now.isoformat(), help='Asia/Kolkata local timestamp; use 2026-12-02T12:00:00 for the demo')
    draft = sub.add_parser('draft', help='Edit/save a reply locally, then copy it into your support channel')
    draft.add_argument('ticket_id')
    draft.add_argument('--text', help='Replacement draft; omit to type a multiline replacement ending with .end')
    args = parser.parse_args(argv)
    conn = None
    try:
        if args.command == 'init':
            counts = store.initialize(args.db, args.data)
            print(f'Imported {counts[0]} orders and {counts[1]} tickets into {args.db}')
            return
        conn = store.connect(args.db)
        if args.command == 'search':
            result = store.search(conn, args.query)
            if not args.json:
                print(f'{len(result)} matching customer orders (newest first within customer)')
                for order in result:
                    display_order(order)
        elif args.command == 'tickets':
            result = store.open_tickets(conn)
            if not args.json:
                for ticket in result:
                    warning = ' [MULTIPLE OPEN TICKETS]' if ticket['open_ticket_count'] > 1 else ''
                    print(f"\n{ticket['ticket_id']} | {ticket['customer_phone']} | {ticket['channel']}{warning}")
                    print(f"Customer message: {ticket['message']}")
                    if ticket['latest_order']:
                        display_order(ticket['latest_order'])
                    else:
                        print('No linked order found.')
                    print('Suggested reply: ' + ticket['suggested_reply'])
                    if ticket['draft']:
                        print('Saved edited draft: ' + ticket['draft'])
                if not result:
                    print('No open tickets.')
        elif args.command == 'flags':
            result = store.flags(conn, args.as_of)
            if not args.json:
                print(f"As of {args.as_of} (Asia/Kolkata)")
                for label, rows in result.items():
                    print(f'\n[{label.upper()}] {len(rows)}')
                    for row in rows:
                        if 'order_id' in row:
                            display_order(row)
                        else:
                            print(f"{row['customer_phone']}: {row['open_tickets']} open tickets")
        else:
            tickets = {t['ticket_id']: t for t in store.open_tickets(conn)}
            if args.ticket_id not in tickets:
                raise ValueError('Ticket not found or already closed.')
            ticket = tickets[args.ticket_id]
            body = args.text
            if body is None:
                print('Current reply: ' + (ticket['draft'] or ticket['suggested_reply']))
                print('Type your replacement reply. Enter .end on its own line to save; Ctrl+C cancels.')
                lines = []
                while True:
                    line = input()
                    if line == '.end':
                        break
                    lines.append(line)
                body = '\n'.join(lines)
            store.save_draft(conn, args.ticket_id, body)
            print('Saved draft locally. Nothing was sent. Review and copy this reply into your support channel:\n' + body.strip())
            return
        if args.json:
            print(json.dumps(result, indent=2, ensure_ascii=False))
    except (ValueError, OSError, KeyError, sqlite3.Error) as error:
        parser.exit(2, f'Error: {error}\n')
    except (KeyboardInterrupt, EOFError):
        parser.exit(1, '\nCancelled; no draft saved.\n')
    finally:
        if conn is not None:
            conn.close()

if __name__ == '__main__':
    main()
