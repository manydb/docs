---
title: Commit, preview, discard
description: Review the statements a commit will run, send them, discard them, or undo and redo single edits.
weight: 40
---

| Action | Key | Name |
|---|---|---|
| Preview the SQL | {{< key "C-d P" >}} | `preview` |
| Commit | {{< key "C-d s" >}} | `commit` |
| Discard every pending change | {{< key "C-d Backspace" >}} | `discard` |
| Undo the last edit | {{< key "C-d z" >}} | `undo` |
| Redo | {{< key "C-d Z" >}} | `redo` |

**Preview** opens the statements in the connection's dialect, one per marked row, in the order they will run. For MongoDB it shows the update documents, for Redis the command sequence (wrapped in `MULTI` after the key types have been checked). Nothing is sent until you press {{< key "Enter" >}} in the terminal's preview or **Send changes** in the browser's.

**Commit** runs the statements. On a connection in `alert1`/`alert2` the same statements are shown again for confirmation; in `safe1`/`safe2` the database password is asked. A `read_only` connection refuses the commit before anything is sent. See [Safe mode](../../safety/safe-mode/). When the commit succeeds the marks are cleared and the page is reloaded; when a statement fails, the changes that were not saved keep their marks and the server's error is shown.

**Discard** drops every mark in the tab at once, after a confirmation when there is more than one. **Undo** steps back through edits one at a time; **Redo** brings back what you undid, until you make a new edit. Each result tab has its own steps.

{{< callout type="warning" >}}
On engines with transactions (PostgreSQL, MySQL, MariaDB, SQLite, SQL Server, Oracle, DuckDB and others) a commit of data changes runs in one transaction: when one statement fails, none of them is applied. On engines without transactions, for MySQL and MariaDB tables of a storage engine without them (MyISAM, MEMORY, Aria), and for structure changes on MySQL, MariaDB, Oracle and Snowflake (DDL there commits by itself), a commit that fails half-way can leave the earlier statements applied. When a commit of data changes ends that way, the message says how many changes were saved (`2 of 4 changes saved`), the page is reloaded, and only the others are still marked, so the next commit sends each change once. The [capability matrix](../../engines/capabilities/) and each engine's page say which applies.
{{< /callout >}}

## When someone else changed the row

A save looks whether the row still is what you edited. The statement carries the loaded value of each column you changed, on a line of its own in the preview:

```sql
UPDATE "public"."orders" SET "total" = '21' WHERE "id" = 2
  AND "total" = '20.00'
```

When another client has changed that value since the row was loaded, the statement finds no row and the commit is refused: `total of orders id=2 was changed by someone else after the row was loaded`. On an engine with transactions nothing of the commit is saved; on MongoDB the changes before it stay, and the message counts them. Your edits keep their marks, and you choose:

| Terminal | Browser | What it does |
|---|---|---|
| {{< key "r" >}} | **Reload, keep my changes** | Reads the page again and puts your edits on top. The message names the new value, the one you had loaded and yours. Commit again to replace the new value with yours. |
| {{< key "x" >}} | **Drop my change of this row** | Takes back your edit (or the delete mark) of that row and reads the page again. Other edits stay. |
| {{< key "Esc" >}} | **Cancel** | Leaves everything as it is. |

A change of a column you did not edit does not stand in the way: both changes are saved. A delete compares every column that was loaded, because it takes all of them along. A row that is gone is refused with `no row matches the key`.

`[table] check_changed` sets what is compared: `edited` (the default), `row` for every loaded column, or `off` to compare the key only, so that the last one to save wins. Both interfaces read it. Bulk update, data diff, import and undo have rules of their own and do not use it.

| Engine | How the row is compared |
|---|---|
| PostgreSQL, CockroachDB, MySQL, MariaDB, SQLite, libSQL, DuckDB, SQL Server, Oracle | In the `WHERE` of the statement, so nothing can come between the look and the write. |
| MongoDB, DynamoDB | In the filter or the condition of the statement. The stored value is read when the statement is prepared, because a cell does not show its type; a value that has changed by then is refused at once. |
| ClickHouse | A row is always matched on all of its values, so any change of it is refused, whatever the setting says. |
| Redis | What the edit touches is compared with what it held at the preview, whatever the setting says. |
| Elasticsearch | A document that changed between the preview and the commit is refused. An earlier change is not noticed. |
| Cassandra, Snowflake, BigQuery, Redshift, Greenplum, Vertica and the others | Not compared: the last one to save wins. |

Some values cannot be compared and are left out: masked columns, values over 32 KB, and types without an exact comparison (geometry on MySQL, `xml` on SQL Server, `BLOB`, `JSON` and `XMLTYPE` on Oracle). The preview ends such a statement with `-- not checked for a change by someone else:` and the names of the columns.

## While a commit waits

A commit can wait for a lock on the row that another session, or an open transaction in one of your query tabs, holds. After two seconds manydb says so; the terminal's status line also names the tab that has a transaction open. SQL tabs stay usable, so you can run `COMMIT` or `ROLLBACK` there. In the table's tab the grid is read-only in the terminal; in the browser what you change meanwhile stays staged. One commit runs at a time per tab.

{{< key "C-d M-x" >}} (`cancel_queries`) cancels the commit in both UIs, and so does **Cancel** next to **Sending…** in the browser. It is rolled back, the message says that nothing was saved, and your edits stay staged. If the commit went through before the cancel arrived, it is reported as sent. Where a stopped batch can leave a part behind (engines without transactions, structure changes on MySQL and others that commit them one by one), you are asked first. In the browser a commit also ends by itself after five minutes.

Until the answer is there, both interfaces refuse whatever would drop the marks on their way: undo, discard, reload, sorting, filtering, changing the page, closing the tab, running the query again, an import into the table, disconnecting, reconnecting and switching the database. The browser says *A change is still being sent. Wait for it to finish, or cancel it.*, the terminal the same in its status line.
