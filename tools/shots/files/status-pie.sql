-- name: Orders by status
-- piechart x: status, y: orders
SELECT status, count(*) AS orders FROM orders GROUP BY status ORDER BY orders DESC;
