"""Generate deterministic fictional data while preserving the PDF's seed values."""
import argparse
import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

DATA = Path(__file__).resolve().parent / 'data'
ORDER_FIELDS = ['order_id', 'customer_phone', 'customer_name', 'created_at', 'status',
                'courier', 'awb', 'pincode', 'items', 'total', 'shipped_at']
TICKET_FIELDS = ['ticket_id', 'customer_phone', 'created_at', 'channel', 'message', 'status']
SEED_ORDERS = [
    ['DB10231','9876500011','Asha R','2026-11-20T10:12:00','shipped','Delhivery','DL883201','560034','Cold Brew 6-pack x1','540',''],
    ['DB10232','9876500022','Rohit K','2026-11-21T14:40:00','delivered','BlueDart','BD772110','400050','Beans 250g x2','798',''],
    ['DB10233','9876500011','Asha R','2026-11-25T09:05:00','packed','','','560034','Instant Coffee x3','747',''],
    ['DB10234','9876500033','Meera S','2026-11-18T18:22:00','returned','Delhivery','DL883355','110017','Cold Brew 6-pack x1','540',''],
]
SEED_TICKETS = [
    ['T501','9876500011','2026-11-26T11:00:00','whatsapp','where is my order??','open'],
    ['T502','9876500033','2026-11-26T12:30:00','email','I never got my coffee, refund please','open'],
]

def generate(destination=DATA):
    destination = Path(destination)
    destination.mkdir(parents=True, exist_ok=True)
    targets = [destination / 'orders.csv', destination / 'tickets.csv']
    if any(p.exists() for p in targets):
        raise ValueError('CSV files already exist. Choose a new --output folder to regenerate.')
    rng = random.Random(42)
    orders = [row[:] for row in SEED_ORDERS]
    names = ['Ananya', 'Arjun', 'Diya', 'Kabir', 'Neha', 'Ravi', 'Sana', 'Vikram']
    cities = ['560034', '400050', '110017', '600028', '500081', '411001']
    products = [('Cold Brew 6-pack', 540), ('Beans 250g', 399), ('Instant Coffee', 249)]
    for i in range(996):
        customer = i % 240
        created = datetime(2026, 11, 1, 8) + timedelta(days=rng.randrange(28), minutes=rng.randrange(720))
        status = ['shipped', 'delivered', 'returned', 'packed'][i % 4]
        courier = ['Delhivery', 'BlueDart'][i % 2] if status != 'packed' else ''
        shipped = (created + timedelta(days=1)).isoformat() if courier else ''
        product, price = rng.choice(products)
        quantity = rng.randint(1, 3)
        orders.append([f'DB{20000+i}', f'900000{customer:04d}', f'{names[customer % 8]} Demo {customer:03d}',
                       created.isoformat(), status, courier, f'SYN{i:07d}' if courier else '',
                       cities[customer % 6], f'{product} x{quantity}', str(price*quantity), shipped])
    # Extra synthetic tickets exercise duplicates, every status and an unmatched customer.
    tickets = [row[:] for row in SEED_TICKETS] + [
        ['T503','9876500011','2026-11-27T10:00:00','email','Any update on my delivery?','open'],
        ['T504','9876500022','2026-11-27T10:30:00','email','Please check my delivery.','open'],
        ['T505','9000000000','2026-11-28T12:00:00','whatsapp','Where is my order?','open'],
        ['T506','9000009999','2026-11-28T13:00:00','email','I need help finding my order.','open'],
        ['T507','9876500011','2026-11-26T15:00:00','email','Thanks, resolved.','closed'],
    ]
    for path, fields, rows in zip(targets, [ORDER_FIELDS, TICKET_FIELDS], [orders, tickets]):
        with path.open('w', newline='', encoding='utf-8') as stream:
            writer = csv.writer(stream)
            writer.writerow(fields)
            writer.writerows(rows)
    return len(orders), len(tickets)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=DATA)
    args = parser.parse_args()
    try:
        counts = generate(args.output)
    except ValueError as error:
        parser.exit(2, str(error) + '\n')
    print(f'Generated {counts[0]} orders and {counts[1]} tickets in {args.output}')

if __name__ == '__main__':
    main()
