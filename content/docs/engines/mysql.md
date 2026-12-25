---
title: MySQL
description: What manydb supports on MySQL, from connection fields, TLS and charset to implicit DDL commits, generated columns, DELIMITER and pinned sessions.
weight: 30
---

MySQL (`driver = "mysql"`) uses go-sql-driver/mysql. It supports tables, views, functions, procedures and triggers, the structure editor with column reordering and foreign keys, users, the process list and JSON plans. The same session code serves [MariaDB](../mariadb/) and the [SingleStore profile](../profiles/#singlestore). It tells the flavour apart by the server's version string, so the status line says "MySQL 8.4.13" or "MariaDB 11.4.13".

{{< ui tui="engines-mysql" web="engines-mysql" >}}`orders` in the demo `shop` database on MySQL. The number next to each table is the server's row estimate (`TABLE_ROWS`).{{< /ui >}}

## Connecting

| Field | Default | Meaning on MySQL |
|---|---|---|
| `host` / `port` | `127.0.0.1` / `3306` | The server, over TCP. A Unix socket is not used. |
| `user` / `password` | — | The account. |
| `database` | none | The database to open. Without one the sidebar says `no database selected`: pick one with {{< key "C-d k" >}}. |
| `encoding` | the server's default | Sent as the connection's `charset`, for example `utf8mb4` or `latin1`. It must be a plain charset name. |
| `ssl_mode`, `ssl_ca`, `ssl_cert`, `ssl_key` | plain text | See [TLS](#tls). |
| `iam_auth` | off | An AWS RDS IAM token is signed for every new connection and sent as a clear-text password over TLS. |
| `bootstrap` | — | Runs on every new physical connection. |
| `read_only` | off | Adds `SET SESSION TRANSACTION READ ONLY` to every connection, so the server refuses writes. The driver also refuses non-read-only statements with `connection is read_only`; `USE` is allowed. |
| `options` | — | Not used by this driver. |

Dates are read in UTC. A zero date comes back as the text `0000-00-00` (or `0000-00-00 00:00:00`) rather than an error. The URL form is `mysql://user:password@host:3306/db`. A pool keeps up to eight connections and closes idle ones after five minutes.

### TLS

| `ssl_mode` | Behaviour |
|---|---|
| empty, `disable` | Plain text. |
| `prefer` | TLS when the server offers it, without certificate checks. Falls back to plain text. |
| `require` | TLS, certificate not checked. |
| `verify-ca` | TLS, the chain is checked against `ssl_ca`, the host name is not. |
| `verify-full`, `verify-identity` | TLS with chain and host name checked. |

A pasted URL may use MySQL's own spellings: `ssl-mode=REQUIRED` (`DISABLED`, `PREFERRED`, `VERIFY_CA`, `VERIFY_IDENTITY`) or `tls=true`, `tls=skip-verify`, `tls=preferred`. With `iam_auth` an empty `ssl_mode` becomes `require`, and `disable` or `prefer` are refused.

## Sidebar

Tables (with the `TABLE_ROWS` estimate), views, functions and procedures of the current database. MySQL has no schemas, so the database is the namespace. Opening another database reopens the connection pool, because `USE` would change only one pooled connection.

## Browsing, paging and counting

Rows come from `SELECT … LIMIT n OFFSET m`, ordered by the primary key when you have not chosen a sort. The footer count is `information_schema.tables.TABLE_ROWS`, which InnoDB only estimates. A view, or a table whose estimate is `0`, is counted exactly, and so is any filtered count. {{< key "C-d #" >}} or **Count exactly** runs `SELECT COUNT(*)`.

Contains and the prefix and suffix tests use `LIKE`, so case sensitivity follows the column's collation. The **Any column** filter casts columns with `CAST(… AS CHAR)` and leaves out blob, binary and spatial columns.

## How edits become statements

Identifiers are quoted with backticks and values are bound as `?` parameters. They are interpolated on the client with the connection's charset, so each statement is one round trip. In **Preview**, backslashes in string literals are shown doubled, because MySQL reads a backslash as an escape.

- Insert: ``INSERT INTO `orders` (`status`, …) VALUES (?, …)``, or `INSERT INTO t () VALUES ()` when you filled nothing in.
- Update / delete: ``UPDATE … SET … WHERE `id` = ?`` and `DELETE FROM … WHERE …`, matched by the primary key or, without one, by every original value.

A commit of data changes runs in one transaction.

{{< callout type="warning" >}}
MySQL commits DDL implicitly: a transaction cannot undo `CREATE`, `ALTER`, `DROP`, `RENAME` or `TRUNCATE`. A batch containing any of them runs one statement at a time without a transaction and stops at the first error. The error says what stays applied: `statement 3 (ALTER TABLE …): … (2 of 5 statements were already applied and stay applied: MySQL cannot roll back DDL)`. Check the table before you run the structure change again.
{{< /callout >}}

## Structure

The structure editor plans one `ALTER TABLE` with every change, plus a second one when a foreign key is changed and keeps its name: neither server takes a key away and adds one of the same name in one statement, so the first adds it as `<name>_manydb_new`, and the second gives it its own name. A key the server refuses is refused by the first, which then changes nothing. A key of a table to itself is dropped in a statement of its own when other parts of the table change too, and put back if the server refuses the rest. The index the server made for a key goes along when you move the key to other columns. A rename is `CHANGE COLUMN`. A changed column is `MODIFY COLUMN`, and a moved one (drag it, or use the arrows) gets `FIRST` or ``AFTER `previous` ``. The primary key is dropped and added whole.

- **Generated columns** show their full clause in Extra, `GENERATED ALWAYS AS (expr) VIRTUAL` or `STORED`, instead of the bare `STORED GENERATED` that `information_schema` reports. Clone with data copies every other column, because `INSERT` cannot set a generated one.
- **Expression defaults** (`DEFAULT (uuid())`, `CURRENT_TIMESTAMP`) keep their SQL. A binary column's literal default is read from `SHOW CREATE TABLE`, so it survives a `MODIFY`.
- **Collation** is listed only where a column differs from its table's, so a `MODIFY` that does not mention it keeps the table default.

**DDL** ({{< key "C-d M-d" >}}) is `SHOW CREATE TABLE`, `VIEW`, `FUNCTION` or `PROCEDURE` (and `SEQUENCE` on MariaDB). A missing definition (usually a missing privilege) says `server returned no definition for function "f" (missing privilege?)`.

| Operation | Statement or answer |
|---|---|
| Create database (encoding, collation) | ``CREATE DATABASE `d` CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci`` |
| Drop database | ``DROP DATABASE `d` `` |
| Rename database | refused: `MySQL cannot rename a database: create a new one and move the tables with RENAME TABLE` |
| Create / drop schema | refused: a schema is a database |
| Truncate | `TRUNCATE TABLE t`; with cascade: `MySQL has no TRUNCATE ... CASCADE: empty the child tables first` |
| Rename table or view | `RENAME TABLE a TO b` |
| Clone | `CREATE TABLE copy LIKE t`, then `INSERT INTO copy (cols) SELECT cols FROM t`, between two `SET` lines when the table has an [`AUTO_INCREMENT` column](#a-0-in-an-auto_increment-column). An empty table that was made with `AUTO_INCREMENT = 100` gives its copy the same start; the copy of one with rows goes on after the highest copied number, or begins at 1 without them |

### A 0 in an AUTO_INCREMENT column

MySQL and MariaDB take a `0` for an `AUTO_INCREMENT` column as "the next number", so a plain `INSERT` cannot copy a row whose number is 0. Where manydb copies a row that exists, it sets `NO_AUTO_VALUE_ON_ZERO` around the statement, as `mysqldump` does, and puts the session's own `sql_mode` back afterwards, also when the statement fails:

```sql
SET @manydb_sql_mode = @@SESSION.sql_mode, SESSION sql_mode = CONCAT(@@SESSION.sql_mode, ',NO_AUTO_VALUE_ON_ZERO');
INSERT INTO `t` (`id`, `name`) VALUES (0, 'none');
SET SESSION sql_mode = @manydb_sql_mode, @manydb_sql_mode = NULL;
```

The preview shows these lines. They stand around a clone with data, around the row in a [data diff](../../tools/data-diff/) and in the undo of a commit that deleted it, and at the top and the end of a SQL export. An [import](../../import-export/import/#how-values-fit-the-column) runs them around a row of the file with a 0 there. A new row still gets the next number for a 0, a duplicated one too.

The same lines stand around an `ALTER TABLE` that gives a column `AUTO_INCREMENT`, in the structure editor, a [schema diff](../../tools/schema-diff/#mysql-and-mariadb) and its migration files: without them the server would give the row with a 0 the next number, and rows of other tables that point to 0 would point to nothing. A column that has `AUTO_INCREMENT` already keeps its 0 whatever you change, so such a plan has no `SET` lines. When you run a plan from an editor tab, run all of it at once: the lines count for one connection only.

Rows with `NULL` in the column get a number. MariaDB can do that only without the mode. If the column has rows with `NULL` and rows with 0, the change is refused there (`column "id" does not become AUTO_INCREMENT: it has rows with NULL and rows with 0 …`): give the rows with `NULL` a number first.

### AUTO_INCREMENT and foreign keys

MySQL refuses to give a column `AUTO_INCREMENT`, or to take it away, while a foreign key uses the column on either side (errors 1832 and 1833). The structure editor and the [schema diff](../../tools/schema-diff/#mysql-and-mariadb) then make this change in an `ALTER TABLE` of its own, with the key checks of the session off around it:

```sql
SET @manydb_key_checks = @@SESSION.foreign_key_checks, SESSION foreign_key_checks = 0;
ALTER TABLE `t`
  MODIFY COLUMN `id` int NOT NULL auto_increment;
SET SESSION foreign_key_checks = @manydb_key_checks, @manydb_key_checks = NULL;
```

The foreign key is not dropped, and it holds as before. Nothing else is in that `ALTER TABLE`; other changes of the table follow in the next one, with the checks on. If the server refuses that one, manydb takes the first change back.

MariaDB takes the change as it is. A new name for the column needs a statement of its own on both servers, so `AUTO_INCREMENT` goes first and the name second. MySQL needs an index that begins with the column before the change: without one it is refused with `no index begins with the column yet`.

## SQL editor

- `USE db` switches the whole session (it reopens the pool on that database) and answers `Database changed`. Comments before `USE` are fine.
- A `CREATE PROCEDURE`, `FUNCTION`, `TRIGGER` or `EVENT` with a `BEGIN … END` body runs as one statement, `;` inside the body included. Scripts may also change the statement terminator with `DELIMITER $$` lines, in the editor and in imported files. The `DELIMITER` lines themselves are not sent.
- Editing a function or procedure opens its definition in an editor tab, wrapped in `DELIMITER $$`, in the terminal and in the browser. **Run all** creates the new body under the temporary name `<name>__manydb_new`, so a body the server rejects changes nothing, then drops the old routine, creates the same body under the original name and drops the temporary one.
- Editing a trigger opens a script that drops the trigger and creates it again. MySQL cannot take the drop back: if the server rejects the new body, the trigger is gone until a corrected version runs.
- After a statement that leaves something on its connection (`SET`, `START TRANSACTION`, `LOCK TABLES`, `CALL`, a user variable) that connection is closed instead of being reused, so `SET foreign_key_checks = 0` never reaches a later grid save. Run it together with the statements that need it, or pin the tab.
- A number typed into a `BIT` cell is stored as that number. `0x1F`, `b'101'`, `true` and `false` work too.
- **Pin connection to this tab** keeps one connection for the tab, so `START TRANSACTION`, `SET @x` and temporary tables carry over. If that connection is lost, the statement that finds out fails with `… (the connection is lost, and the open transaction with it: it is rolled back)`, and the tab does not go on outside your transaction: see [One connection for a transaction](../../sql-editor/query-tab/#one-connection-for-a-transaction). While a tab is pinned, a structure change is refused (`structure changes are DDL, which MySQL commits implicitly together with your open transaction: release the pin first`). Grid commits on the pin run inside your transaction without a `BEGIN` of their own.
- {{< key "C-d X" >}} runs `EXPLAIN FORMAT=JSON` and shows the plan as a tree, with [index suggestions](../../sql-editor/explain/#index-suggestions) below it.

## Safe mode

The read-only test follows MySQL's lexer. Backslash escapes are honoured, `#` and `-- ` start comments, and `/*! … */` is executable code, not a comment. So `SELECT 1 /*! ; DROP TABLE t */` is a write. A comment with a version (`/*!80000 … */`) counts as code and as a comment: the statement is a read only when both are. `SELECT`, `SHOW`, `DESCRIBE`, `EXPLAIN` and `WITH` without a write keyword are reads. A `SELECT` that calls `NEXTVAL()`, `SETVAL()` or `NEXT VALUE FOR` counts as a write, because it moves a MariaDB sequence.

## Tools

- **Process list**: `SHOW FULL PROCESSLIST`. Kill sends `KILL QUERY <id>`, which stops the statement and keeps the connection, or `KILL CONNECTION <id>` for a connection that is asleep, which ends it and rolls its open transaction back. The question says [which of the two](../../tools/process-list/#killing). Refused on `read_only`.
- **Users**: accounts with host, global privileges, database and table grants (parsed from `SHOW GRANTS`), and the limits `MAX_QUERIES_PER_HOUR`, `MAX_UPDATES_PER_HOUR`, `MAX_CONNECTIONS_PER_HOUR` and `MAX_USER_CONNECTIONS`.
- **Backup / restore**: `mysqldump` and `mysql`.
- **Import**: on-conflict `update` and `replace` both become `INSERT … ON DUPLICATE KEY UPDATE` over the mapped columns. MySQL's `REPLACE` would delete the row first, wiping unmapped columns and firing cascades. The rows of a file go into one transaction. A new table is created before the transaction opens, because MySQL commits `CREATE TABLE`: after a failure the error ends with `(rolled back; the new table stays, MySQL commits CREATE TABLE)`.

## Limits

- An `INVISIBLE` column is in the structure, marked as that, and not in the grid, as with `SELECT *`. An export leaves it out unless you turn **Include INVISIBLE columns** on; a SQL file without them names them in its first line. A duplicated row takes its value along. The rows of a table that has one and no primary key cannot be edited in the grid.
- **Users** reads `SHOW GRANTS` once per account and skips roles.
- A cancel opens a second connection and sends `KILL <id>`, because the server does not notice a closed connection while it works. It first checks that this connection still runs the statement. Inside a `CALL`, a trigger or a function the server names the statement there and not yours. It is then ended only on a connection that no proxy shares: the id in the server's first packet is the one `CONNECTION_ID()` gives, the account is yours, and it has not run longer than you have waited. When a proxy or load balancer hands out another server, or no connection is free, the statement goes on until it ends; the process list shows it.
- A truncated result on a pinned connection is drained to the end rather than cancelled, since cancelling would end the transaction.
