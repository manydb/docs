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

## While a commit waits

A commit can wait for a lock on the row that another session, or an open transaction in one of your query tabs, holds. After two seconds manydb says so; the terminal's status line also names the tab that has a transaction open. SQL tabs stay usable, so you can run `COMMIT` or `ROLLBACK` there. In the table's tab the grid is read-only in the terminal; in the browser what you change meanwhile stays staged. One commit runs at a time per tab.

{{< key "C-d M-x" >}} (`cancel_queries`) cancels the commit in both UIs, and so does **Cancel** next to **Sending…** in the browser. It is rolled back, the message says that nothing was saved, and your edits stay staged. If the commit went through before the cancel arrived, it is reported as sent. Where a stopped batch can leave a part behind (engines without transactions, structure changes on MySQL and others that commit them one by one), you are asked first. In the browser a commit also ends by itself after five minutes.

Until the answer is there, both interfaces refuse whatever would drop the marks on their way: undo, discard, reload, sorting, filtering, changing the page, closing the tab, running the query again, an import into the table, disconnecting, reconnecting and switching the database. The browser says *A change is still being sent. Wait for it to finish, or cancel it.*, the terminal the same in its status line.
