---
title: Editable results
description: A query result can be edited like a table when it selects from one table and includes the whole primary key.
weight: 50
---

A result tab is editable when the statement is a `SELECT` from one table and its select list is `*` or plain columns that include every primary-key column. An expression or a renamed column anywhere in the list (`upper(name)`, `name AS n`) makes the result read-only; so do a join, `WITH`, `GROUP BY`, `HAVING`, `DISTINCT`, a set operation, `FOR UPDATE` and a subquery in `FROM`. What stands in `WHERE`, `ORDER BY` and `LIMIT` does not matter: `SELECT id, name FROM customers WHERE id IN (1, 2)` is editable, with a function or a subquery there as well.

When a result is editable the same keys apply as in a table tab: edit a cell, {{< key "C-d i" >}} to add a row, {{< key "C-d Delete" >}} (`delete_rows`) to delete, {{< key "C-d M-Enter" >}} for Set Value, and {{< key "C-d s" >}} / {{< key "C-d P" >}} / {{< key "C-d Backspace" >}} to commit, preview and discard. The statements are built against the underlying table, not the query, so they are the same `UPDATE … WHERE pk = …` a table tab would send.

Delete, duplicate and Set Value act on every selected row, and undo ({{< key "C-d z" >}}) and redo ({{< key "C-d Z" >}}) step through the edits. In the web the buttons under the result tabs do the same and say how many rows they cover (`Delete 3 rows`).

A duplicated row is the whole row, also when the statement selects only some columns: the row is read again by its key first, and the message names the columns that came along. When the row has changed on the server since, or cannot be read, nothing is copied and the message says so. Columns that the server fills by itself are left to it, as in a [table tab](../editing-cells-and-rows/#rows).

In a tab with an open transaction or a pinned connection, the edits are sent on [that connection](../../sql-editor/query-tab/#one-connection-for-a-transaction) and are part of the transaction. After `SET search_path` or `SET ROLE` on PostgreSQL the server is asked which table the rows were read from, and the edits go to that one. On other engines a result cannot be edited there after `USE`, a change of the schema or a temporary table, because the name may then mean another table than the one the edit would reach; nor can the rows of a temporary table on any engine.

**Load more** keeps the result editable: the new rows come below the ones you see, and edits, marks and undo steps stay with their rows. After a commit the statement runs again for the fresh rows, and what you edit or have open meanwhile stays with its row, found by its primary key, also when the rows come back in another order. An edit of a row that is not in the result any more is dropped with a message. Re-running the query clears the marks, and a pinned result ({{< key "p" >}}) keeps its own edits while the next run opens beside it.
