WITH bank_totals AS (
 SELECT ref, COUNT(*) AS entries, SUM(amount) AS paid FROM bank GROUP BY ref
), ids AS (
 SELECT ref FROM orders UNION SELECT ref FROM gateway UNION SELECT ref FROM bank
), bridge AS (
 SELECT ref, gross - refund - fee AS expected, net, paid, entries
 FROM ids LEFT JOIN orders USING(ref) LEFT JOIN gateway USING(ref)
 LEFT JOIN bank_totals USING(ref)
)
SELECT *, COALESCE(paid,0)-COALESCE(expected,0) AS variance,
 CASE WHEN expected IS NULL THEN 'Unknown reference'
      WHEN net IS NULL THEN 'Missing gateway'
      WHEN entries IS NULL THEN 'Missing bank'
      WHEN entries>1 THEN 'Multiple credits'
      WHEN net<>expected THEN 'Gateway mismatch'
      WHEN paid<>net THEN 'Bank mismatch'
      ELSE 'Matched' END AS status
FROM bridge ORDER BY ref
