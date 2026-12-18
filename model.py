import random
import sqlite3
from pathlib import Path
import pandas as pd


def ledger(n=10000):
    rng = random.Random(73)
    for ref in range(n):
        gross = rng.randint(5000, 500000)
        fee = (gross * 2 + 50) // 100
        refund = gross // 3 if ref % 17 == 0 else 0
        yield ref, gross, refund, fee


def reconcile(orders, gateway, bank):
    with sqlite3.connect(':memory:') as db:
        db.executescript("""
          CREATE TABLE orders(ref INTEGER PRIMARY KEY, gross INTEGER NOT NULL,
          refund INTEGER NOT NULL, fee INTEGER NOT NULL,
          CHECK(gross>=refund+fee AND refund>=0 AND fee>=0)) STRICT;
          CREATE TABLE gateway(ref INTEGER PRIMARY KEY, net INTEGER NOT NULL) STRICT;
          CREATE TABLE bank(ref INTEGER NOT NULL, amount INTEGER NOT NULL) STRICT;
        """)
        db.executemany('INSERT INTO orders VALUES(?,?,?,?)', orders)
        db.executemany('INSERT INTO gateway VALUES(?,?)', gateway)
        db.executemany('INSERT INTO bank VALUES(?,?)', bank)
        result = pd.read_sql(Path('audit.sql').read_text(), db, dtype_backend='numpy_nullable')
    if result.variance.sum() != result.paid.sum() - result.expected.sum():
        raise ArithmeticError('Control total failed')
    return result


def run():
    orders = list(ledger())
    payouts, credits = [], [(10001, 25800)]
    for ref, gross, refund, fee in orders:
        net = gross - refund - fee + (125 if ref % 500 == 1 else 0)
        if ref % 500 != 2:
            payouts.append((ref, net))
        if ref % 500 != 3:
            credits.append((ref, net - (900 if ref % 500 == 4 else 0)))
        if ref % 500 == 5:
            credits.append((ref, net))
    result = reconcile(orders, payouts, credits)
    queue = result.query("status != 'Matched'").copy()
    queue['priority'] = queue.variance.abs()
    queue.sort_values('priority', ascending=False).to_csv('exceptions.csv', index=False)
    return result.groupby('status').agg(records=('ref','size'), net_paise=('variance','sum'),
                                         absolute_paise=('variance', lambda x: x.abs().sum()))
