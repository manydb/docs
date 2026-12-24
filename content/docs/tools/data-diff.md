---
title: Data diff
description: Compare the rows of two tables by key and get the INSERT, UPDATE and DELETE statements that make the first table hold the same rows as the second, previewed and sent through safe mode, in the terminal and in the browser.
weight: 70
---

Data diff compares two tables row by row, matched on a key, and plans the changes that make the first table (FROM)
hold exactly the rows of the second (TO): inserts for rows only in TO, updates for rows whose values differ, deletes
for rows only in FROM. Use it to sync a lookup table from a staging copy, or to see how an import differs from what
is there.

{{< ui tui="tools-data-diff" web="tools-data-diff" >}}Comparing `customers` with `customers_import` in the `docs_tools_v1` schema.{{< /ui >}}

## How to open it

Data diff has no default key binding.

| What | Terminal | Web |
| --- | --- | --- |
| Open it | {{< key "C-d p" >}} → **Data diff** | {{< key "C-d p" >}} → **Data diff** |
| Bind a key | `data_diff = "…"` under `[keys]` in `config.toml` ([key bindings](../../configuration/key-bindings/)) | the same binding applies |

InfluxDB and Athena change no rows from here: both UIs say `manydb cannot change rows on InfluxDB` there.

Both tables come from the schema shown in the sidebar; switch the sidebar's schema first to diff tables of another
schema. The terminal needs at least two tables there (`data diff needs two tables in the sidebar`).

## The form

| Terminal field | Web field | Meaning |
| --- | --- | --- |
| **FROM table** | **Change table** | the table that receives the changes |
| **TO table** | **to match** | the table whose rows FROM should end up with (the web list leaves out the FROM table) |
| **Key columns** | **Key columns** | comma separated; empty: FROM's primary key |

The terminal labels tables `schema.table`; picking the same table twice says `pick two different tables`.

## What is compared

- **Columns**: the columns both tables have, by name, in FROM's order. Columns only on one side are ignored. No
  column in common: `the tables have no column in common`. MongoDB, DynamoDB and Elasticsearch compare
  [whole documents](#documents) instead.
- **Key**: the key columns you typed, else FROM's primary key. When FROM has no primary key, or a key column is
  missing on either side, every common column becomes the key, so a changed value shows up as one delete plus one
  insert instead of an update.
- **Values** are compared as text, so `1` and `1.0` differ while a number and its string form are equal; NULL equals
  only NULL.
- **Duplicates**: two rows of one side with the same key (or two identical rows when every column is the key) would
  collapse into one, so the diff stops: `duplicate rows share a key, so they cannot be compared; choose a unique key`.

### Masked columns

On a connection with [masked columns](../../safety/audit-and-masking/) both sides read as `••••••`, so a masked value
cannot be compared or copied. The other columns are compared as usual, and the diff says what it left out, above the
statements or in place of them:

- `Not compared, because masked on this connection: email. The tables may differ there.` It is never reported as "the
  same". On MongoDB, DynamoDB and Elasticsearch the note names fields inside a document too (`address.email`), on Redis
  the fields of a hash.
- `Not in the plan: a difference in email, because masked values cannot be copied.` One side is NULL there, or another
  part of the same nested document differs. A NULL on the TO side is not masked, so it is copied.
- `Not in the plan: 2 rows that only customers_import has, because masked values cannot be copied.` Nothing is deleted
  then either: with another key, a row that FROM would lose may be one of the rows that could not be added.

A masked column cannot be a key: `column email is masked on this connection, so rows cannot be matched by it`. For a
table without a primary key, name key columns that are not masked. To compare everything, use a connection without the mask.

### Documents

On MongoDB, DynamoDB and Elasticsearch a field is part of its document, so whole documents are compared and copied:

- Every field that either side has counts, whether or not the grid shows a column for it. A field that only FROM has is
  removed (`$unset`, `REMOVE`), one that only TO has is added.
- Values are compared with their type: `1` and `"1"` differ, and so do a date and its text. The order of the fields
  in a document does not count; the order inside a nested MongoDB document does.
- How a value is written does not count: Elasticsearch keeps the text a client sent, but spaces, escaped characters and the
  order of the fields in an object mean nothing there, and `1e3` equals `1000.0` (`1` and `1.0` differ). A DynamoDB set has
  no order, and `1.50` is the number `1.5`. As a MongoDB key, `1` and `NumberLong(1)` are the same `_id`, as they are for the server.
- A copied value keeps its type and everything nested in it.
- A key field that you name has to be in every document: `a document has no field "email", so it cannot be compared`.
  The statements find a document by its primary key (`_id` on MongoDB and Elasticsearch), whatever key matched it.
- The primary key of a document never changes. With another key, such as `email`, a matched document of FROM keeps its own
  `_id`, and a different `_id` alone is no difference. A new document brings its `_id` along. When a document of FROM that
  goes away has that `_id`, it becomes the new document in place; when one that stays has it, the diff stops before
  anything is planned: `the document with email "new@x" cannot be added: its _id 1 belongs to the document with email "ann@x", which stays`.

### Cassandra

- Rows are matched by the whole primary key, the only way Cassandra finds a row. Other key columns are refused:
  `Cassandra finds a row only by its whole primary key (id, ts): leave the key columns empty`.
- A static column belongs to the partition, so a difference there is one statement, and a partition that goes away and has
  static values is deleted as a whole.
- Deletes run last. A plan with a delete is sent statement by statement, not as one logged batch.
- A counter cannot be set to a value. Tables with a counter column are compared, but when they differ there is no plan.
- A copied value has no TTL, also when the original has one.

The result is a list of changes on FROM:

| Change | When | Statement |
| --- | --- | --- |
| insert | the key is only in TO | `INSERT` with every common column of the TO row, or the whole document |
| update | the key is in both and a value differs | `UPDATE … SET` only the changed columns `WHERE` the key |
| delete | the key is only in FROM | `DELETE … WHERE` the key |

Deletes run first, so a new row can take over a unique value of a row that goes away. On MongoDB, DynamoDB and
Elasticsearch they run last: MongoDB and Elasticsearch take nothing back, so when the server refuses a new document, no
document is gone. A new document that needs a unique value of one that goes away is refused there; name the unique field as
the key column instead, and that document is updated in place.

Columns the server computes (generated columns, a SQL Server `rowversion`) are left out of the statements. An `INSERT`
keeps the value of an identity column that is always generated; an `UPDATE` cannot change one and leaves it out.

The statements come from the same planner as grid edits, so they are written for the engine (quoting, literals,
MongoDB and Redis included).

## The result

{{< ui tui="tools-data-diff-preview" web="tools-data-diff-preview" >}}One insert, three updates and one delete to make `customers` match `customers_import`.{{< /ui >}}

**Terminal.** A preview titled `Data diff: customers -> customers_import (5 statements)` lists the statements.
{{< key "Enter" >}} (or {{< key "a" >}}) applies, {{< key "Esc" >}} closes without sending. When the diff deletes rows,
documents or Redis elements, or has more than 100 statements, applying first asks you to type the number of statements
(`This deletes 1 row. This cannot be undone.`). The statements then go through
[safe mode](../../safety/) and run like a commit; the console and the history record them.

**Web.** **Plan changes** opens the usual **Send n statements?** dialog with **Send changes**, **Open in window** and
**Cancel**. **Send changes** asks you to type the number of statements in the same cases as the terminal, and then goes through the
safe-mode gate.

Once it is applied, both say what was done (`data diff: 2 inserted, 1 deleted`) and an open tab of FROM
[shows the new rows](../../browsing-data/data-grid/#when-something-else-writes-to-the-table). On an engine without transactions a
diff can stop half way: the message says how many of the changes are saved, and the open tab shows those. Compare again for the rest.

When the tables already hold the same rows: the terminal says `nothing to change: the two sides are the same`, the
web dialog `The tables hold the same rows.` When nothing can be applied but [masked columns](#masked-columns) were left
out, both say `No difference that can be applied.` and what was not compared.

The changes are not added to a grid's pending changes; to change them before sending, copy the statements from the
preview into the SQL editor.

{{< callout type="warning" >}}
Rows that are only in FROM are deleted. Check the key: a wrong key turns every row into a delete plus an insert.
{{< /callout >}}

## Limits

Each side is read whole, sorted by the key (on Cassandra in the order of the partition tokens). A table with more rows
than the connection's row limit (the row limit of the grid, set with {{< key "C-d L" >}} or `[general] row_limit`) stops
the diff:

- terminal: `orders has more than 300 rows (the row limit): raise it to diff`. A limit of 0 reads everything.
- web: `a table has more than 300 rows, the row limit: raise the limit or diff a smaller table`. A limit of 0 means
  100,000.

A table is never cut silently: unread rows would otherwise look missing and be planned as deletes.

The terminal runs the diff as a background job (`data diff: reading customers…`), listed in the jobs centre and
cancelled with {{< key "C-d ." >}}; it gives up after 10 minutes. The web plans it in one request.

Both tables are read on the current connection; to compare across connections, export one side and import it into a
scratch table first.
