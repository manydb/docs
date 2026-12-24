-- barchart x: month, y: revenue, orders
SELECT date_trunc('month', placed_at)::date AS month, sum(total) AS revenue, count(*) * 100 AS orders
FROM orders WHERE status <> 'cancelled' GROUP BY 1 ORDER BY 1;
