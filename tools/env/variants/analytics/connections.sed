# "Analytics (ClickHouse)" opens a database that holds only the demo tables, because the engine's tests leave theirs in `manydb`:
#   CREATE DATABASE analytics;  for customers, events and orders: CREATE TABLE analytics.X AS manydb.X; INSERT INTO analytics.X SELECT * FROM manydb.X;
#   CREATE VIEW analytics.paid_orders AS SELECT * FROM analytics.orders WHERE status = 'paid';     DROP DATABASE analytics afterwards.
/name = "Analytics (ClickHouse)"/,/^$/ s/database = "manydb"/database = "analytics"/
