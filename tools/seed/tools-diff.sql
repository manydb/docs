-- The two schemas and the import table of the pictures tools-schema-diff* and tools-data-diff*. They go into a copy of
-- the demo database, not into shop itself, because the terminal pictures of shop show every schema:
--   CREATE DATABASE shop_tools;  then load postgres-shop.sql and this file into it; DROP DATABASE shop_tools afterwards.
-- The config variant `tools` opens "Shop (Postgres)" on that database.
CREATE SCHEMA docs_tools_v1;
CREATE SCHEMA docs_tools_v2;
CREATE TABLE docs_tools_v1.customers (id integer PRIMARY KEY, email text NOT NULL, name text);
CREATE TABLE docs_tools_v1.orders (id integer PRIMARY KEY, customer_id integer REFERENCES docs_tools_v1.customers (id), total numeric(8,2));
CREATE TABLE docs_tools_v1.old_carts (id integer PRIMARY KEY, payload text);
CREATE TABLE docs_tools_v2.customers (id integer PRIMARY KEY, email text NOT NULL, name text, country char(2) NOT NULL DEFAULT 'GB');
CREATE UNIQUE INDEX customers_email_key ON docs_tools_v2.customers (email);
CREATE TABLE docs_tools_v2.orders (id integer PRIMARY KEY, customer_id integer REFERENCES docs_tools_v2.customers (id), total numeric(10,2) NOT NULL DEFAULT 0, placed_at timestamptz NOT NULL DEFAULT now());
CREATE TABLE docs_tools_v2.shipments (id integer PRIMARY KEY, order_id integer NOT NULL REFERENCES docs_tools_v2.orders (id), sent_at timestamptz);

INSERT INTO docs_tools_v1.customers VALUES (1, 'ann.lee1@example.com', 'Ann Lee'), (2, 'chen.okafor2@example.com', 'Chen Okafor'), (3, 'dana.petrov3@example.com', 'Dana Petrov'),
  (4, 'eli.novak4@example.com', 'Eli Novak'), (5, 'farah.silva5@example.com', 'Farah Silva'), (6, 'gus.berg6@example.com', 'Gus Berg'), (7, 'hana.khan7@example.com', 'Hana Khan'), (8, 'ivan.costa8@example.com', 'Ivan Costa');
CREATE TABLE docs_tools_v1.customers_import (LIKE docs_tools_v1.customers INCLUDING ALL);
INSERT INTO docs_tools_v1.customers_import SELECT * FROM docs_tools_v1.customers WHERE id <> 4;
UPDATE docs_tools_v1.customers_import SET name = name || ' Jr.' WHERE id IN (2, 7);
UPDATE docs_tools_v1.customers_import SET email = 'dana.p@example.com' WHERE id = 3;
INSERT INTO docs_tools_v1.customers_import VALUES (13, 'new.customer@example.com', 'Nia Okoye');
ANALYZE;
