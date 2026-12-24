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

`GO 3`, which runs a batch three times in `sqlcmd` and Management Studio, is refused with a message: write `GO` without the number and run the batch again, or use a `WHILE` loop.

Statements without a `;` between them are sent as one text too. Every result of it is shown, each in a tab of its own, with the messages of `PRINT` and the number of changed rows under the first.

**Run the statement under the cursor** runs the whole batch the cursor is in. Safe mode treats such a batch as a write.

## Details and limits

- What a statement says with `PRINT` or `RAISERROR` up to severity 10, and the figures of `SET STATISTICS IO ON` in a pinned tab, are in its result's message, below the row count. The message of a batch that fails ends with what it said before the error. About 128 KB are kept for one statement, then the number of messages that are left out. When you run a file, they are not shown.
- There is no plan view (`EXPLAIN` does not exist; `SET SHOWPLAN` needs a session of its own).
- **Temporal tables**: the server fills the two period columns (`GENERATED ALWAYS AS ROW START` / `END`) and refuses a value for them, so a duplicated row, an import, a data diff, a SQL export and **INSERT Statement** leave them out. `HIDDEN` ones are in the structure, marked as that, and not in the grid, as with `SELECT *`. A CSV leaves them out unless you turn **Include INVISIBLE columns** on; a SQL file never has them and names them in its first line. The `CREATE TABLE` has the period and the history table. With **Drop table first**, the file turns `SYSTEM_VERSIONING` off before the drop; the history table stays, and the new table goes on with it. A schema diff writes the period of a new table but not its versioning, which it lists as not planned. Ledger tables have such columns too.
- The history table of a temporal table has *history* beside its name in the sidebar, and its DDL says which table it belongs to. The server refuses every change of its rows, so an edit there fails when you commit it.
- Changing a default drops its constraint and adds it again under the same name.
- SQL Server refuses to change the type of a column that a default, an index, a key, a `CHECK` or a statistic uses. The structure editor drops the ones that are in the way and puts them back with their options, foreign keys of other tables included. The preview shows every statement, and they run in one transaction. On a big table the indexes are built again, which takes time. A computed column, a disabled index or a partitioned index in the way has to be dropped first; the message names it.
- `CREATE`, `ALTER` and `DROP DATABASE` cannot run inside a transaction, so a batch holding one is applied statement by statement and the error says what stayed applied.
- `read_only = true` is checked by manydb and sets `ApplicationIntent=ReadOnly`; it does not make a login unable to write.
- A text with a character beyond ASCII is written `N'…'` in every statement manydb makes: the preview, the history, a filter's SQL, the query builder, parameters, **INSERT Statement** and the SQL export. Without the `N` SQL Server reads it in the code page of the database and stores `?` for what is not in it. In SQL you type yourself, write the `N`.
- `LIKE` filters escape `[` as well, which opens a character class in T-SQL.
