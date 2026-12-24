-- The table of the import pictures (io-import-*), in the database shop_tools (see tools-diff.sql). Run it again before each
-- picture of a finished import: the ids of the file go in once.
DROP TABLE IF EXISTS docs_io_suppliers;
CREATE TABLE docs_io_suppliers (id integer PRIMARY KEY, name text NOT NULL, country char(2), rating numeric(2,1), contract_start date);
