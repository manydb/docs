---
title: Pending changes
description: Edits, new rows and deletions are marks in the grid until you commit; how they are shown, kept and sent.
weight: 10
---

manydb never writes to the database while you type. An edited cell, a new row and a deleted row are *marks* held in the tab, and the database only changes when you commit ({{< key "C-d s" >}}).

{{< ui tui="editing-pending-marks" >}}An edited cell (amber, old value kept) and a deleted row (struck through) waiting to be committed.{{< /ui >}}

## How marks look

| Change | Terminal | Web |
|---|---|---|
| Edited cell | amber value, the original kept until commit | amber with an underline; the changeset tray lists old value struck through next to the new one |
| New row | green row number | green row number |
| Deleted row | struck through in coral | struck through in coral |

The terminal status line counts pending changes; the web shows the changeset tray with a **Send changes** button. Nothing is sent until you press it or {{< key "C-d s" >}}.

When the database refuses a change, the message says what became of the rest: nothing was saved (the changes go in one transaction, and all of them stay staged), or a part is saved, on engines that take nothing back: MongoDB, Elasticsearch, ClickHouse, Cassandra outside a batch, Cloudflare D1, BigQuery, Vertica, Redis when a command fails while it runs, and MySQL on a pinned connection. There the marks of the saved changes go, the rows load again, and the message says how many are saved: `2 of 4 changes saved, 2 still pending` in the terminal, `2 of 4 changes saved. The others are still to be sent.` in the browser. Correct the cell the error names and send again: only the changes that are not saved are sent.

A commit can wait for a lock that another session, or an open transaction in one of your query tabs, holds on the row. After two seconds manydb says so. {{< key "C-d M-x" >}} (`cancel_queries`) stops it in both interfaces; the browser also shows **Cancel** next to **Sending…**. When nothing was saved the message says so, and the changes stay staged. If the commit went through before the cancel arrived, it is reported as sent. Until the answer is there, both interfaces refuse whatever would drop the marks on their way: undo, discard, reload, sorting, filtering, changing the page, closing the tab, running the query again, an import into the table, disconnecting, reconnecting and switching the database. The browser says *A change is still being sent. Wait for it to finish, or cancel it.*, the terminal the same in its status line. Where a stopped batch can leave a part behind (engines without transactions, structure changes on MySQL and others that commit them one by one), you are asked first.

When the connection breaks or the time runs out after the commit was sent, nobody knows whether the server saved it. The message then says so, and the changes stay staged. The browser reads the table again and shows the staged changes next to what is there now; in the terminal, reload the table. Compare before you send them again: a new row that did arrive would be added twice.

## What survives

Marks belong to the rows that are loaded. Sorting, going to another page, changing the page size, filtering, hiding or showing columns and reloading load the rows again, so with marks pending they ask **Discard pending changes?** first (the terminal's reload asks **Reload and discard pending changes?**). When you agree, the marks are dropped; when you cancel, nothing changes. To keep the edits, commit them first. A structure change of the table, a [bulk update](../bulk-update-and-fake-data/) and an import into it load the rows again too: they ask the same just before they are sent. Before a truncate or a delete of the table the browser asks it as well; the terminal's form names the pending edits that go with it. What you edit while an import runs is kept. Switching the schema keeps them, and so does going to another tab. Closing the tab, disconnecting or switching the database asks first when marks are pending. Reconnecting keeps them; in the browser the ones in a query result or a table structure are lost, and the question before it says how many. When a reload does keep the marks, a change whose row is gone, or whose column is gone (renamed or deleted elsewhere), is dropped, and the message says so and names the column. One commit runs at a time per tab; while it is in flight the grid is read-only in the terminal, and in the browser what you change meanwhile stays staged.

## Tables without a primary key

A table such as `no_pk` has nothing to address a row by. The terminal still lets you update or delete after a confirmation and matches the row by all of its column values; the web refuses with "this table has no primary key".

## Hidden key columns

The rows can be changed only while every key column is shown. When one is hidden, an editing key in the terminal says so (`the key column id is hidden: show it (C-d M-f) to edit the rows`), and the browser makes the rows read only and names the column. A table without a key is matched on every column, so in the terminal none of its columns may be hidden: `no_pk has no key, so its rows are matched on every column: show the hidden ones (C-d M-f) to edit`.

## How a commit is built

Each marked row becomes one statement in the connection's dialect: `UPDATE … WHERE pk = …` for edits, `INSERT` for new rows, `DELETE` for removed rows. MongoDB and Redis get the equivalent update documents and command sequences. {{< key "C-d P" >}} shows the exact statements before anything is sent, and the commit goes through the connection's [safe mode](../../safety/safe-mode/) and `read_only` setting like any other write. After a successful commit the page reloads so you see what the server kept (triggers and defaults included); on an error the marks stay so you can fix and retry.

If someone else deleted a row or changed its key since you loaded the page, the commit fails with `no row matches the key: it was changed or deleted by someone else; reload the table` and is rolled back where the engine has transactions. Cassandra, DuckDB, Snowflake, BigQuery and some others do not check this; see [known limits](../../reference/known-limits/#editing-data) for the list and the exceptions.

Every committed statement is appended to the connection's query history with `src: "gui"`; a commit of more than 20 statements is one entry with the first of them ([details](../../sql-editor/history/#commits-and-original-values)). With `[general] log_original_values = true` the history also keeps the changed rows, and **Undo this commit…** in the history menu reverses the commit: see [Undo a commit](../../sql-editor/history/#undo-a-commit).
