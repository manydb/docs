---
title: ClickHouse
description: What manydb supports on ClickHouse, from the native-protocol connection and TLS to mutations, the sorting key, USE, server-side BACKUP and the process list.
weight: 50
---

ClickHouse (`driver = "clickhouse"`) connects over the native protocol with clickhouse-go. You can browse and edit tables, views and materialized views, reorder and edit columns, rename databases, run SQL, kill queries and back up a database with the server's own `BACKUP`. ClickHouse has no transactions, foreign keys, triggers, stored functions or editable indexes, so those parts of the UI are hidden.

{{< ui tui="engines-clickhouse" web="engines-clickhouse" >}}`events` in the `analytics` database on ClickHouse 24.8. The key marks on `ts` and `kind` are the table's sorting key, which ClickHouse reports as its primary key.{{< /ui >}}

## Connecting

| Field | Default | Meaning on ClickHouse |
|---|---|---|
| `host` / `port` | `127.0.0.1` / `9000` | The **native** TCP port: 9000 plain, usually 9440 with TLS. The HTTP port 8123 does not work. |
| `user` / `password` | `default` / — | An empty user logs in as `default`. |
| `database` | the user's default database | Switch with {{< key "C-d k" >}} or `USE db` in the editor. |
| `ssl_mode`, `ssl_ca`, `ssl_cert`, `ssl_key` | plain TCP | See below. `ssl_cert` and `ssl_key` must be set together. |
| `bootstrap` | — | `SET name = value` lines become client settings sent with every query on every pooled connection. `USE database` picks the database. Any other statement runs once, on one connection, right after connecting. |
| `encoding`, `options`, `read_only` | — | `encoding` and `options` are not used. `read_only` is checked by manydb, not by the server; see the [capability matrix](../capabilities/#safety-and-transport). |

The pool keeps at most eight connections open (two idle). A URL may say `clickhouse://user:password@host:9000/db?secure=true`, where `secure=true` means `ssl_mode = require`.

{{< callout type="info" >}}
ClickHouse has no opportunistic TLS. `ssl_mode = prefer` (and an empty `ssl_mode`) connect in **plain text**. Use `require` to encrypt without checking the certificate, `verify-ca` to check the chain against `ssl_ca`, and `verify-full` or `verify-identity` to check the host name too.
{{< /callout >}}

## Sidebar

Tables, views (`engine = 'View'`) and materialized views (`MaterializedView`) of the current database, with `system.tables.total_rows` as the dimmed count. The `.inner` tables that back materialized views are hidden. There are no schemas: a schema is a database, and **Create schema** answers `clickhouse has no schemas: a schema is a database, use create / drop database`.

## Browsing, paging and counting

Rows come from `SELECT … LIMIT n OFFSET m`, with backtick quoting and `?` parameters. On `MergeTree` tables the pages follow the table's sorting key (`ORDER BY` of `CREATE TABLE`), so every row is on exactly one page while nobody writes to the table. When you sort by other columns, rows with equal values are ordered by `_part` and `_part_offset`. A table without a sorting key (`ORDER BY tuple()`), a view and a table of another engine (`Log`, `Memory`, `Merge`…) are read with `SETTINGS max_threads = 1` to keep one order; when you sort them, every other column that can be sorted decides between equal values, and a view with `GROUP BY` is always sorted by all its columns. Two cases have no fixed order: a `Distributed` table that is not sorted, and an account with `readonly = 1`, which may not send that setting. The footer then says `no fixed order`: a row may be on two pages and another on none, so sort by a column with different values. Pages can also overlap while rows are written or parts are merged.

[Load more](../../sql-editor/results/#load-more) under a query result reads on in the open result, so every row comes once although ClickHouse answers the same statement in another order each time. The footer count is `total_rows` from `system.tables`, shown as an estimate. Where `total_rows` is `NULL` (views, and engines that do not track it), the count is exact, and so is a filtered count, which runs `SELECT count()`.

ClickHouse can end a query that somebody killed as if it were complete, without its last rows. manydb compares the rows that arrived with the number the server counted, looks into `system.query_log` when they differ, and reports `the query was stopped on the server: only 80000 of its 100000 rows arrived, so the result is not complete`. For the count it sends the setting `limit` with a very large number. It cannot tell when the statement has a `LIMIT` in a subquery or an `OFFSET` without a `LIMIT`, when the account has `readonly = 1` (except for pages and statements that end in `LIMIT n`) or a `limit` setting of its own, or when the account may not run `SYSTEM FLUSH LOGS` or read `system.query_log`.

Contains, Has prefix and Has suffix use `LIKE` on the column cast with `toString()`, and are case-sensitive. An `Array`, `Map` or `Tuple` is searched as the JSON its cell shows, a `Decimal` with all its digits. The **Any column** filter leaves out the columns that the grid does not show, and `Map`, `Array`, `Tuple`, `Nested`, `JSON`, `Object` and aggregate-function columns: converting those to text for every row is slow enough to get the query killed. Filter on them by name instead.

Values keep their types. `Decimal` keeps its scale as text (`12.50`), `UUID` and `IPv4`/`IPv6` become text, `Float32` shows its shortest form (`0.1`, not `0.10000000149`), and `Array`, `Map` and `Tuple` show as JSON. A few nested types show the server's own text instead, such as `(1,(2,3))`, because the ClickHouse client cannot read them: a tuple without field names inside another tuple, arrays of arrays of tuples inside a tuple, a `Map` with 128-bit or 256-bit integers. `Dynamic` and `Variant` columns show it too. In the SQL editor a query that returns a type the client cannot read is refused, and the message says how to select the column: with `toString()`.

## How edits become statements

ClickHouse changes rows with *mutations*, not `UPDATE` and `DELETE`:

- Insert: ``INSERT INTO `events` (`ts`, `kind`, `n`) VALUES (?, ?, ?)``. A column left at DEFAULT is omitted, because `VALUES` has no `DEFAULT` keyword. A row with nothing filled in is refused: `ClickHouse cannot insert a row without values: fill at least one column`.
- Update: ``ALTER TABLE `events` UPDATE `n` = ? WHERE `ts` = ? AND `kind` = ? AND `n` = ?``, matched on every column of the row.
- Delete: ``ALTER TABLE `events` DELETE WHERE …``, matched the same way.

Every statement runs with `mutations_sync = 1`, so the grid shows the result as soon as the commit returns. Statements run one after another, and the first failure stops the commit. The ones before it stay applied, since ClickHouse has no transactions. New rows of one table that follow each other go in one `INSERT` (up to 10,000), because every `INSERT` writes a data part; when a value of one of them does not fit, none of them is stored and the message names the row.

Before anything is sent, manydb counts the rows each update and delete will match. When a row is not there any more with the values you see, nothing is sent and the commit says so. A mutation that fails on the server would stay there, be tried again and fail every later change of the table, so manydb ends it (`KILL MUTATION`). A mutation goes on when nobody waits for it any more: a save that is cancelled or runs into its timeout says that the change will still be applied.

ClickHouse stores a number that is too big for its column as another number (300 in a `UInt8` becomes 44) and moves a date to the nearest one the type has, without an error. manydb refuses such a value before anything is sent and names the column and its range: `column "u8": 300 is out of range for UInt8 (0 to 255)`. This covers cells, new rows, file imports and bulk updates. A value typed as an expression goes to the server as it is, and so does a decimal with more digits after the point than the column has: the server cuts them off.

`Array` and `Map` cells take JSON, the way the grid shows them, or ClickHouse's own spelling (`['a', 'b']`). A `Tuple` whose fields have names takes a JSON object with all of them.

{{< callout type="warning" >}}
A ClickHouse primary key is a sorting key, not a uniqueness constraint, so manydb matches a row on **every column value**. Two rows that are the same in every column cannot be told apart: an edit or delete changes both. The key marks, and the note in **Preview** ({{< key "C-d P" >}}), are there to remind you. Show every column before you edit: with one hidden, the row cannot be addressed and the edit is refused.
{{< /callout >}}

## Structure

The structure view reads `system.columns`. `Nullable(…)` types show as nullable, a `DEFAULT` expression as the default, and `MATERIALIZED`, `ALIAS` and `EPHEMERAL` expressions and column comments in Extra.

`SELECT *` leaves `MATERIALIZED`, `ALIAS` and `EPHEMERAL` columns out, and so does the grid. ClickHouse computes the first two and takes no value for them, so a duplicated row, an import and a SQL export do without them, and an edit finds its row by the other columns. A CSV, JSON, Excel or Parquet file has them when you turn **Include MATERIALIZED and ALIAS columns** on, for one table or several; without it the message at the end of the export names them. A SQL file never has their values and names them in its first line; its `CREATE TABLE` has their expressions. An `EPHEMERAL` column holds nothing to export.

The structure editor can add, drop, rename and move columns (`ADD COLUMN … AFTER`, `RENAME COLUMN`, `MODIFY COLUMN … FIRST`) and drop a default (`MODIFY COLUMN c REMOVE DEFAULT`). These are refused:

- changing the sorting key: `ClickHouse sorting key cannot be altered`;
- editing or creating data-skipping indexes: `ClickHouse indexes cannot be edited here`;
- foreign keys: `ClickHouse has no foreign keys`.

ClickHouse changes a column's type in the table's definition first and converts the data afterwards. When one value cannot be converted, such as a `NULL` in a column that becomes `Int32`, the table can no longer be read. Other values are replaced without an error: 5000000000 becomes 705032704 as an `Int32`, and a date moves to one that the new type has. So on `MergeTree` tables manydb first tries the conversion on every value of the column, and changes the type only when each value is the same afterwards. If not, nothing is sent, and the message says `nothing was changed` with ClickHouse's reason or with the number of rows and an example: `2 rows hold a value that Int32 cannot hold, such as 5000000000, which would become 705032704`.

This refuses numbers and dates outside the range of the new type, digits after the point or parts of a time that it has no room for (1.239 as `Decimal(18, 2)`, 10:00 as a `Date`), rows that hold an `Enum` member whose name is not in the new list, and text that would become `NULL` because it is no value of a `Nullable` type. To round, cut off or rename on purpose, run the `ALTER TABLE` in the SQL editor. The example is left out when the column is masked. When a change fails all the same, because such a value was written in between, manydb gives the column its old type back. An `ALTER TABLE` you type in the SQL editor is not checked.

A new table is created as `ENGINE = MergeTree ORDER BY (the key columns)`, or `ORDER BY tuple()` without a key. **DDL** is `SHOW CREATE TABLE`, which works for views and materialized views too.

| Operation | Statement |
|---|---|
| Create / drop database | ``CREATE DATABASE `d` `` / ``DROP DATABASE `d` `` |
| Rename database | ``RENAME DATABASE `d` TO `e` ``; only Atomic databases allow it, and the server says so otherwise |
| Truncate | `TRUNCATE TABLE t` (no cascade) |
| Clone | `CREATE TABLE copy AS t`, plus `INSERT INTO copy SELECT * FROM t` with data |
| Rename table | `RENAME TABLE a TO b` |
| Drop view or materialized view | `DROP VIEW v` |

## SQL editor

- `USE db` switches the session, not one pooled connection, and answers `Database changed`. Comments before `USE` are fine.
- A read-only statement (see below) returns rows. Anything else is executed and reports the rows written, from the server's progress packets (`5 rows affected`), or `Statement executed`.
- {{< key "C-d X" >}} runs `EXPLAIN <statement>` and shows the text plan indented as a tree.
- `SET name = value` in the editor applies to one pooled connection only. Put session settings in `bootstrap` instead.

## Safe mode

The tokenizer follows ClickHouse: a backslash escapes inside quotes and inside backticks, and `#` and `--` start comments. `SELECT`, `SHOW`, `DESCRIBE`, `EXISTS`, `EXPLAIN` and `WITH` without a write keyword are reads; `ALTER TABLE … UPDATE` and `… DELETE` are writes.

## Tools

- **Process list**: `system.processes` without your own query, longest first. Kill runs `KILL QUERY WHERE query_id = ? SYNC`.
- **Backup / restore**: server side, through `clickhouse-client`. Backup runs ``BACKUP DATABASE `d` TO Disk('backups', 'file')`` and restore runs ``RESTORE DATABASE `d` FROM Disk('backups', 'file')``. The file name is a name on the server's `backups` disk, not a local path, so the server config must define that disk. The password travels in `CLICKHOUSE_PASSWORD`, not on the command line.
- **Users**, triggers, foreign keys, functions and sequences are not available.

## Limits

- `bootstrap` statements other than `SET` and `USE` run once per session, not on every pooled connection, because the native client has no per-connection hook.
- Backup needs a server disk named `backups`; there is no client-side dump.
- Cancelling a write takes nothing back: a mutation (`ALTER TABLE … UPDATE` or `DELETE`, which is also how edited cells are saved) goes on in the background until `KILL MUTATION`, and an `INSERT` keeps the blocks it has written. The message says so.
