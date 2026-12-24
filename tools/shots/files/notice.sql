DO $$
BEGIN
  RAISE NOTICE 'orders: %', (SELECT count(*) FROM orders);
  RAISE NOTICE 'payments: %', (SELECT count(*) FROM payments);
END $$;
