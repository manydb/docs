---
title: Query builder
description: Pick tables, joins, columns, filters and sorting without writing SQL, see the SELECT they make while you work, run it, and open it in the editor.
weight: 25
---

The query builder writes a `SELECT` for you. You pick tables, columns, filters and sorting; the SQL shows
beside your choices and changes with each of them. Use it when you do not know the schema or the
engine's SQL by heart, or to get the joins right before you go on by hand.

## How to open it

| | Terminal | Web |
| --- | --- | --- |
| With a first table | sidebar menu of a table or view → **Build a query…** | right-click a table or view in the sidebar → **Build a query…** |
| Empty | {{< key "C-d Q" >}} (`query_builder`), or {{< key "C-d p" >}} → **Query builder** | the same, or **Builder** on the toolbar of a query tab |

It opens in a tab of its own. Only engines whose SQL has joins offer it: PostgreSQL, MySQL, MariaDB, SQLite,
DuckDB, ClickHouse, SQL Server, Oracle, Snowflake, BigQuery, Athena, and the engines that speak one of their dialects.

## What you can choose

**Tables.** Add a table searches the tables and views of the schema the sidebar shows. A second table is joined
by the first foreign key that connects it to a table above it, in either direction; keys of several columns
and a table joined to itself work too.

- The join kind is inner, left, right or full. MySQL and MariaDB have no full join, so it is not listed there.
- The join itself lists every foreign key that fits. **Choose columns** joins by columns you pick, one or more pairs.
- The alias is the name the rest of the query uses for the table. The second `customers` is called `customers_2` until you change it.
- A table that is joined to nothing makes a cross join: every one of its rows with every other row. The builder warns about it under the SQL.

**Columns.** With no column ticked the query shows every column. Each chosen column can have an alias and a
function: `count`, `count distinct`, `sum`, `avg`, `min` or `max`. `count` of **rows** counts the rows. As soon as one
column has a function, the others are what the rows are grouped by. In the terminal one list holds both choices for
a column, a filter or a sorting: its function, and **Another column…** to put another column in its place.

**Filters.** The operators are those of the [filter bar](../../browsing-data/filter-bar/). Filters in a group are joined by
**and** or by **or**, and so are the groups. A filter on a function (`count of rows > 5`) compares the groups, not the
rows: it goes into `HAVING`.

**Sorting.** One or more columns or functions, ascending or descending.

**Rows.** **Distinct** drops repeated rows. **Limit** puts a limit into the statement; without it your usual
[row limit](../query-tab/) applies.

## Run it, and go on in the editor

| | Terminal | Web |
| --- | --- | --- |
| Run | {{< key "C-d Enter" >}} | **Run**, {{< key "C-d Enter" >}}, or Ctrl/Cmd+Enter |
| Save it as a query | open it in the editor and save it there | {{< key "C-d a" >}} |
| Open the SQL in a query tab | {{< key "M-e" >}} | **Open in editor** |
| The whole SQL | {{< key "M-s" >}}, then {{< key "c" >}} copies it | beside the choices; **Copy SQL** copies it |

The rows show under the builder like those of a query tab. The statement runs as if you had typed it:
[read only, safe mode](../../safety/), [masked columns](../../safety/audit-and-masking/), the audit log, the history and the row limit all apply.

What you change in the editor does not go back to the builder.

## Keys in the terminal

The builder is a list of rows with the live SQL below it. Everything can be clicked as well.

| Key | What it does |
| --- | --- |
| {{< key "Up" >}} {{< key "Down" >}} | previous, next row |
| {{< key "Tab" >}} {{< key "S-Tab" >}} | next, previous control |
| {{< key "Enter" >}} or {{< key "Space" >}} | open the control's list on the choice that is set, or switch it |
| {{< key "M-n" >}} | add one of the same kind: a table, column, filter or sorting |
| {{< key "M-d" >}} | remove the row |
| {{< key "M-Up" >}} {{< key "M-Down" >}} | move a column or a sorting |

A name that is too long for its row is shortened in the middle. A pane narrower than some 45 columns can still cut the last control of a row.

In the browser every control is reached with {{< key "Tab" >}} and has a name for screen readers.

## Details and limits

- Values are quoted for the engine and the column's type, and taken as they are: `:name` in a value is text, not a [parameter](../parameters/).
- A grouped query can only be sorted by its columns or by a function, and a query with **Distinct** only by its columns. The builder says so in place of the SQL. On PostgreSQL a column of a type without an order (`json`, `xml`, `point` and the like) is [sorted by its text](../../browsing-data/sorting/), and not at all with **Distinct**.
- Subqueries, `UNION`, window functions and expressions are not built. Open the query in the editor and add them there.
- The list of tables is the schema you are looking at. Switch the schema in the sidebar to add a table of another one.
- **Reconnect** keeps a builder tab in both UIs, and so does reloading the page in the browser. After you disconnect or quit it is not opened again: open the SQL in the editor and save it.
