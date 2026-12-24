-- name: By status
SELECT status, count(*) AS orders, round(avg(total), 2) AS avg_total FROM orders GROUP BY status ORDER BY orders DESC;

-- name: Latest orders
SELECT id, customer_id, status, total, placed_at FROM orders ORDER BY placed_at DESC LIMIT 8;

SELECT country, count(*) AS customers FROM customers GROUP BY country ORDER BY customers DESC;
