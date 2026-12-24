SELECT o.id, c.full_name, o.total
FROM orders o JOIN customers c ON c.id = o.customer_id
WHERE o.total > 100
ORDER BY o.total DESC;
