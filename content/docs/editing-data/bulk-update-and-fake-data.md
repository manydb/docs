---
title: Bulk update and fake data
description: Change every row that matches the current filter in one statement, or fill a table with generated rows.
weight: 60
---

## Bulk update

{{< key "C-d M-b" >}} (`bulk_update`) in a grid opens the Bulk update dialog for the table in the tab: one `UPDATE table SET … WHERE …` for every row the filters applied in the [filter bar](../../browsing-data/filter-bar/) match, on every page. It needs at least one filter and refuses to run without one. It is also in the grid's row menu, and in the ⋯ menu of the web toolbar.

| | Terminal | Web |
|---|---|---|
| Columns and values | one **Set** line: `status=paid ;; note=NULL ;; total==total * 1.1`. `;;` separates columns, `NULL` is SQL NULL, and a second `=` starts an expression. | a row per column with a value field and a **NULL** box; **Add column** adds one. Values only, no expressions. |
| Rows it will touch | in the title, from the grid's count (`~` marks an estimate) | counted exactly in the dialog |

The statement is shown before anything is sent, and it goes through safe mode like any other write. With pending edits in the grid you are asked **Discard pending changes?** first, because the rows are loaded again after the update.

## Fake data

**Fake data**, in Open Anything ({{< key "C-d p" >}}), inserts generated rows into a table. Give the number of **Rows** (1 to 5,000) and a **Seed**: the same seed gives the same rows for the same table. The terminal also asks for the **Table**; the web uses the table of the tab and picks a random seed when you leave it empty. The values are made to fit each column's type; you cannot choose them per column.

The `INSERT` statements are shown first. For more than 100 of them you type their number to confirm. They go through the normal commit path, so safe mode and `read_only` apply and the rows land in the history.

Values fit the column: text keeps to the column's length, numbers to its precision, an `enum` or `set` column gets one of its own values, and network, bit, geometric, range and binary types get valid ones. Columns the server fills itself (generated, identity, `serial`, `AUTO_INCREMENT`) are left out. A column of a type the generator does not know, such as a PostgreSQL enum, keeps its default or becomes NULL; if it allows neither, the insert fails with the server's message.

A primary key and every unique index, over one column or several, get values that differ from each other and from those in the table, of which the first 50,000 rows are read. So the same seed gives other rows once its rows are in the table. When a unique column cannot hold that many values, nothing is sent and the message names it: `300 rows do not fit into users: column active has to be unique, and there are values for only 2 more`.

On MongoDB and DynamoDB the documents that are there are the pattern: each field gets a value of the type it has in them, key and index attributes included. Lists, nested documents, sets and fields with values of several types are left out, and so is a MongoDB `_id` that is an ObjectId, which is made on insert. An empty MongoDB collection shows no fields, so Fake data asks for a first document (`orders has no documents that show which fields to fill: insert one first`). A collection whose validation requires a list or a nested document refuses the insert. A unique index on such a field takes one document without it, so more than one row is refused, unless the index is sparse or partial.

{{< callout type="info" >}}
Bulk update is for engines with an SQL `UPDATE` over many rows. On Redis, MongoDB, DynamoDB and Elasticsearch, and on Athena and InfluxDB, whose rows are read only, the menus do not have it and its key only says so. Cassandra accepts the statement only when the filters name the full primary key.
{{< /callout >}}
