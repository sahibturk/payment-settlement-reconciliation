# Payment reconciliation | Orders to bank

**Would a bank total catch a missing gateway entry?** Twenty synthetic references reconcile to the correct cash amount despite missing gateway records. An amount-only check would clear them.

![Results](results.svg)

The [SQL bridge](audit.sql) unions references across all three feeds, groups bank rows before joining and records one primary exception per reference. The fixture contains 10,000 orders plus one unrecognized credit. Of 10,001 references, 9,900 match and 101 enter the [review queue](exceptions.csv). Amounts are integer paise. Expected settlement equals gross less refunds and fees. Variance equals bank credits less expected settlement.

**Operator workflow.** Start with the highest absolute difference. Match receipts to payout statements and check multiple credits for valid splits. Re-run after adjustments. Multiple flags follow SQL precedence. Do not add absolute variance to revenue or trigger automatic reversals. This fixture assumes one currency and one settlement period. Production needs payout batches, time windows and chargebacks.

## Reproduce

Use Python 3.12 in a clean virtual environment. Run from the repository root.

```sh
python -m pip install -r requirements.txt
python -m unittest -v
python report.py
```

Fixtures are generated locally from fixed random seeds. [Full results](scores.csv) and the chart are regenerated on each run. Run on a clean checkout to preserve previous results.
