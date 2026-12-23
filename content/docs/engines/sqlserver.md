---
title: SQL Server
description: What manydb supports on Microsoft SQL Server and Azure SQL.
weight: 103
---

SQL Server (`driver = "mssql"`, URL scheme `sqlserver://` or `mssql://`, default port 1433) uses Microsoft's pure-Go driver.

```toml
[[connection]]
name = "erp"
driver = "mssql"
host = "sql.example.com"
user = "app"
password_cmd = "pass show erp"
database = "erp"
ssl_mode = "require"
options = { instance = "SQLEXPRESS" }   # a named instance, when there is one
```

`ssl_mode` maps to the driver's encryption: empty or `prefer` encrypts the login only, `disable` nothing, `require` everything without checking the certificate, `verify-ca` / `verify-full` everything with the certificate checked (`ssl_ca` names the CA file).

## What works

- Databases (switching reconnects), schemas, tables, views, procedures, functions and sequences; columns with identity and computed columns, indexes with their filter, triggers, foreign keys.
- Browsing with `OFFSET ... FETCH` paging (a table without a key pages in the order it is stored in, and with a sort or a filter by `%%physloc%%`), filters, row estimates from `sys.partitions`.
- Editing rows in one transaction; the structure editor (add, rename, drop and alter columns, defaults, primary key, indexes, foreign keys, rename table).
- Process list and `KILL`; create, rename and drop database; clone with `SELECT ... INTO`; a pinned connection for transactions.
- `USE db` in the editor switches the whole session and answers `Database changed`; in a pinned tab it moves only that tab's connection.
- A script with `GO` lines is split into batches, and a `CREATE PROCEDURE` body is kept whole up to the next `GO`.

## Scripts and batches

Statements end at `;` and at a `GO` line. These stay together and are sent as one batch, so that no part of them runs on its own:

- a `BEGIN … END` or `BEGIN TRY … END CATCH` block, with the `IF` or `WHILE` before it and the `ELSE` after it;
- a `DECLARE` and everything up to the last statement that uses one of its variables;
- everything from an `IF … RETURN` or `THROW` to the next `GO` line, because it can skip the rest. A script with a `GOTO` is one batch from `GO` to `GO`.

**Run the statement under the cursor** runs the whole batch the cursor is in. Safe mode treats such a batch as a write.

## Details and limits

- There is no plan view (`EXPLAIN` does not exist; `SET SHOWPLAN` needs a session of its own).
- Changing a default drops and re-creates its constraint (the name is looked up when the statement runs).
- `CREATE`, `ALTER` and `DROP DATABASE` cannot run inside a transaction, so a batch holding one is applied statement by statement and the error says what stayed applied.
- `read_only = true` is checked by manydb and sets `ApplicationIntent=ReadOnly`; it does not make a login unable to write.
- `LIKE` filters escape `[` as well, which opens a character class in T-SQL.
