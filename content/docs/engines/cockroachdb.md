---
title: CockroachDB
description: What manydb supports on CockroachDB, from the PostgreSQL-wire connection to schema_locked tables, column changes through a table rebuild, SHOW CLUSTER QUERIES, and server-side BACKUP and RESTORE.
weight: 25
---

CockroachDB (`driver = "cockroachdb"`) connects with the [PostgreSQL](../postgresql/) driver and has every feature PostgreSQL has: the grid, edits, the structure, index, foreign key and trigger editors, views, materialized views, functions, procedures, sequences, types, schemas, users, the process list, explain, backup and restore. Where CockroachDB does something differently, manydb uses CockroachDB's own mechanism. This page lists those places. Everything else is on the PostgreSQL page.

## Connecting

The default port is 26257. URLs take `cockroachdb://` or `cockroach://` (and `postgresql://` with `driver = "cockroachdb"`):

```
cockroachdb://manydb@127.0.0.1:26257/manydb?sslmode=verify-full
```

TLS, client certificates, SSH tunnels, `password_cmd` and the keychain work as on PostgreSQL. CockroachDB Cloud needs `sslmode=verify-full`. The status line shows the server's own version (`CockroachDB v26.4.2`).

## Sidebar

`crdb_internal`, `information_schema`, `pg_catalog` and `pg_extension` are left out of the schema list unless [`[sidebar] load_system_schemas`](../../workspace/sidebar/#system-schemas) is on. The columns CockroachDB makes itself are left out of the structure too: the `rowid` of a table without a primary key, the `crdb_internal_…` columns of hash-sharded indexes and row-level TTL, and the `crdb_region` of a `REGIONAL BY ROW` table.

## NOT VISIBLE columns

A `NOT VISIBLE` column is in the structure, marked as that, and not in the grid, as with `SELECT *`. The DDL view keeps it `NOT VISIBLE`. An export, of one table or of several, leaves it out unless you turn **Include INVISIBLE columns** on; a SQL file without them names them in its first line. A duplicated row and a cloned table take the values along. The rows of a table that has one and no primary key cannot be edited in the grid.

In the structure editor, write or remove `NOT VISIBLE` in **Extra** to change it. A schema diff plans the change too (`ALTER COLUMN … SET VISIBLE`), except against PostgreSQL, which has no such columns.

## Counting

The row-count estimate comes from `SHOW STATISTICS`. A table that has never had statistics collected shows no estimate until you count it exactly.

## Structure changes

CockroachDB runs most schema changes as background jobs, and some of them cannot run inside a transaction. manydb works around this as follows. The preview shows every statement before you apply it.

- **`schema_locked` tables.** Since 25.1, CockroachDB locks new tables against schema changes by default. Before a change, manydb unlocks each table the change touches (including the tables that reference it through foreign keys). After the change, it locks them again. The unlock and lock statements run outside the transaction, because CockroachDB allows them only on their own. If the change fails, the tables are locked again, so a table is never left unlocked.
- **DDL stays in the transaction.** `autocommit_before_ddl` is switched off for the transaction (`SET LOCAL`), so a transaction with several changes commits or rolls back as one.
- **Type changes and reordering columns.** CockroachDB cannot change a column's type in a transaction when the change rewrites data, and it has no way to reorder columns. For these changes, manydb rebuilds the table in the transaction: it creates the new table, copies the rows with `CAST`, and swaps the names. It also brings back the primary key, check constraints, indexes, the owner, grants, comments (also on indexes and constraints), owned sequences, incoming foreign keys, and dependent views with their owner, grants and comment. An identity column gets a new sequence with the name, options, grants and owner of the old one, and goes on with its next number. The old table is renamed aside, not dropped and reused. A table that holds something the rebuild cannot carry over (`ON UPDATE`, a column collation, column families, row-level TTL and other settings, a zone configuration of the table or an index, partitions, row-level security) is refused, and the message names what would be lost: change the type with `ALTER TABLE … ALTER COLUMN … SET DATA TYPE` in the SQL editor instead.
- **New columns.** CockroachDB adds a new column at the end, and so does the structure editor, wherever the cursor is. Only a new column whose default takes numbers from a sequence makes manydb rebuild the table, because CockroachDB refuses to add one. The preview says so.
- **Serial columns.** A column is `serial` when its default takes its numbers from a sequence that belongs to that column. CockroachDB's own `serial` uses `unique_rowid()` unless `serial_normalization` says otherwise, so a schema diff writes such a column as `CREATE SEQUENCE`, a default, and `ALTER SEQUENCE … OWNED BY`.
- **What runs after the commit.** `CREATE TRIGGER`, `COMMENT ON VIEW`, the grants and owner of a materialized view and, when other tables reference the rebuilt table, dropping the old copy cannot run in a transaction on CockroachDB. The foreign keys of the rebuilt table are also validated then; whether the rows fit a new one is checked before the commit. These statements run right after the commit. In the preview they are marked `/* runs after the commit (CockroachDB cannot do it inside the transaction) */`. If one of them fails, the rest of the change is already committed, and the error names the failed statement.
- **What the rows can refuse comes first.** CockroachDB checks a `NOT NULL`, a new key, a new index and a new column against the rows only after the commit, when the values of a column dropped in the same transaction are gone. So when a change has such a step and also drops, renames or alters something else, manydb runs it in two parts. First, one by one, the renames of columns and everything the rows can refuse, then the drops of keys and indexes. A new key or index has the name `<name>_manydb_new` while its own is still taken. In the preview these statements are marked `/* runs by itself, before the rest: the server checks the rows only after a commit */`. Then, in one transaction, the rest: dropped columns, defaults and the new name of the table. If the server refuses a statement, manydb takes back those before it. The table and its rows stay as they were. One thing cannot be taken back: the first primary key of a table that had none. It runs last of these statements, so it stays only when the server refuses the transaction after it.
- **A schema diff over several tables.** The tables are changed one after another, each in a transaction of its own. If the server refuses the change of one, the tables before it stay changed, and the error says up to which statement. Compare again to see what is left.
- **Serialization retries.** A transaction that fails with a retryable error (SQLSTATE 40001) is retried up to three times.

**Truncate** with restart identity resets the sequences that belong to the table (those of its identity columns, and those a column owns) with `ALTER SEQUENCE … RESTART`, because CockroachDB has no `TRUNCATE … RESTART IDENTITY`. A sequence that no column of the table owns is not reset, as on PostgreSQL: other tables can draw from it. The preview names it. With *Cascade* the tables that refer to this one, and those that refer to them, are emptied too: the preview names each with its number of rows (from the table statistics, with `about`, when they say more than 100,000), and restart identity then resets their sequences as well. Tables with `schema_locked` are unlocked for it and locked again afterwards, also when the truncate fails; a table that was not locked stays that way. Several marked tables go into one `TRUNCATE`, which empties all of them or none. Marked tables that refer to each other need no *Cascade* for that. **Clone table** copies the structure with `LIKE`. An identity column stays one, with its kind and options, and every sequence that belongs to a column of the table gets a copy with the same options. With data they go on after the highest copied number, without data they begin at their start value. A sequence that no column owns stays shared. **Create database** has no template option.

## Tools

- **Process list** ({{< key "C-d ." >}}) uses `SHOW CLUSTER QUERIES` and lists the queries on every node. Your own session is not listed. Kill runs `CANCEL QUERY`.
- **Users** ({{< key "C-d u" >}}) lists roles with their table grants from `information_schema`. CockroachDB has no column-level grants.
- **Explain** ({{< key "C-d X" >}}) runs `EXPLAIN` and draws the plan tree, with the table and estimated row count of each node.
- **Backup and restore** ({{< key "C-d b" >}}, {{< key "C-d B" >}}) use the server's `BACKUP DATABASE … INTO` and `RESTORE`. The location is a URL the *server* can reach (`nodelocal://1/backups`, `s3://…`, `gs://…`, `azure://…`), so no file goes through manydb. A restore with a new database name runs `RESTORE … WITH new_db_name`. A restore over the current database first restores into a new database. It then renames the current one to `<db>_before_restore_<time>` and keeps it, so nothing is lost.

## Safe mode and MCP

The read-only check knows CockroachDB's `SELECT … FROM [statement]` and `TABLE [statement]` forms, and any statement inside a `WITH`. It treats such a statement as a write unless that statement is a read. MCP sessions run in `READ ONLY` transactions and refuse `crdb_internal` function calls.

## Limits

- The unlock and lock of `schema_locked` and the statements above that run by themselves or after the commit are not part of the transaction. The preview marks each one.
- `crdb_internal` tables need `allow_unsafe_internals`, so manydb does not use them, and opening one shows the server's error.
