-- name: Orders by status
SELECT status, count(*) AS orders, round(avg(total), 2) AS avg_total
FROM orders
GROUP BY status
ORDER BY orders DESC;

-- name: Newest customers
SELECT full_name, country, signed_up
FROM customers
ORDER BY signed_up DESC
LIMIT 10;
