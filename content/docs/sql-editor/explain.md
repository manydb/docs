---
title: Explain
description: Show the query plan of the statement under the cursor as a tree, with the planner's cost and row estimates, on PostgreSQL, MySQL, ClickHouse and more, and get index suggestions on PostgreSQL and MySQL.
weight: 90
---

Explain asks the server how it would run a statement, without running it, and shows the plan as an
indented tree: each step, the table or index it reads, and the planner's cost and row estimate. Use it
to see whether a query scans a whole table or uses an index before you run it on real data.

{{< ui tui="results-explain" web="results-explain" >}}The plan of the "Top customers" query on PostgreSQL: a sort over a hash aggregate over a hash join.{{< /ui >}}

## How to open it

| Terminal | Web |
| --- | --- |
| {{< key "C-d X" >}} (`explain`) in the editor | the **Explain** button on the query toolbar, or {{< key "C-d X" >}} |

It explains the selection when there is one, else the statement under the cursor.

When the statement has [query parameters](../parameters/), Explain asks for their values as a run does, with those of
the last run filled in, and explains the statement with them. With `query_params` off it sends the statement as it is
first, and asks only when the server refuses it.

## What the tree shows

Each line is one step of the plan, indented under the step that consumes its rows, with `└` before
nested steps. On the right:

| Column | Meaning |
| --- | --- |
| `cost` | the planner's estimated total cost of the step (PostgreSQL: `Total Cost`; MySQL: `query_cost`, `prefix_cost` or `read_cost`; MariaDB 11 and later: `cost`, in milliseconds) |
| `rows` | the planner's row estimate (PostgreSQL: `Plan Rows`; MySQL: `rows_produced_per_join` or `rows_examined_per_scan`; MariaDB: `rows`) |

These are estimates from table statistics, not measurements: Explain never runs `EXPLAIN ANALYZE`.

The browser dialog also shows the exact statement it sent, for example
`EXPLAIN (FORMAT JSON, VERBOSE, ANALYZE false) SELECT …` (comments that lead the statement, such as `-- name:`,
are sent too), says `Planning…` while it waits, and `The plan is empty.` when there are no steps. Close
it with **Close** or {{< key "Esc" >}}. The terminal shows the tree in an **Explain** box that scrolls
with {{< key "Up" >}} {{< key "Down" >}} {{< key "PgUp" >}} {{< key "PgDn" >}} and closes with
{{< key "Esc" >}} or {{< key "q" >}}. With no statement under the cursor the terminal says
`nothing to explain`.

## Index suggestions

On PostgreSQL and MySQL the plan is followed by **Index suggestions**: up to three indexes the statement may be missing,
each with the reason and the `CREATE INDEX` statement. manydb never runs it.

| | Terminal | Web |
| --- | --- | --- |
| Copy | {{< key "c" >}} copies all of them | **Copy** under each one |
| Open as text in a new query tab | {{< key "o" >}} | **Open in editor** |

A suggestion needs a table of 10,000 rows or more that the plan reads in full, and one of these:

- **A selective filter.** The planner expects the conditions to keep a small part of the table (5% on PostgreSQL). Columns
  compared with `=` come first, then `IN`, then one range. A column that hardly narrows the result is left out.
- **A join** that needs a few rows of the table: the index is on the join column.
- **`ORDER BY` with a small `LIMIT`**: the index returns the rows in order, after the columns compared with `=`.

Nothing is suggested when an index the table has already starts with those columns. When there is nothing to suggest it says
`no clearly missing index in this plan.` After you create an index, explain again: the plan shows whether the server uses it,
and sometimes the next table to look at.

{{< callout type="warning" >}}
A suggestion **may** help; it rests on the planner's estimates. Every index takes disk space and makes `INSERT`, `UPDATE` and
`DELETE` on its table slower. On PostgreSQL `CREATE INDEX` blocks writes while it runs; `CREATE INDEX CONCURRENTLY` does not.
MySQL has no statistics for a column without an index or a histogram and guesses that `=` keeps 10% of the rows, so check that
the column has many different values.
{{< /callout >}}

To judge a condition manydb asks the server for the plan of a few small statements (`EXPLAIN … SELECT 1 FROM the table WHERE
the condition`) and reads the table's columns and indexes. It waits 10 seconds at most; the plan is shown either way.

Not covered: conditions with `OR`, `LIKE`, functions or casts on the column, JSON columns, `TEXT` columns on MySQL, single
partitions, and MariaDB and the other engines.

## Engines

| Engine | Statement sent | Tree |
| --- | --- | --- |
| PostgreSQL, Greenplum | `EXPLAIN (FORMAT JSON, VERBOSE, ANALYZE false) …` | node type, `using <index>`, `on <table>`, cost and rows |
| CockroachDB | `EXPLAIN …` | the plan tree: node, table and estimated row count |
| MySQL, MariaDB | `EXPLAIN FORMAT=JSON …` | one line per JSON object: `table orders (ALL)` with the access type, or the block name (`query_block`, `nested_loop`, `ordering_operation`…), cost and rows (MariaDB before 11 sends no cost) |
| ClickHouse | `EXPLAIN …` | the plain-text plan, one step per line |
| Redshift, Vertica, SingleStore | `EXPLAIN …` | the plain-text plan, one step per line |
| SQLite | `EXPLAIN QUERY PLAN …` | the plan tree, one step per row |
| DuckDB | `EXPLAIN (FORMAT JSON) …` | the plan tree |
| libSQL, Turso, Cloudflare D1 | `EXPLAIN QUERY PLAN …` | the plan tree, one step per row |
| Athena, InfluxDB | `EXPLAIN …` | the plain-text plan |
| Snowflake | `EXPLAIN USING TEXT …` | the plain-text plan |
| SQL Server, Oracle, BigQuery, Cassandra, DynamoDB, Redis, MongoDB, Elasticsearch | none | not available |

For a plain-text plan each line becomes a step and its leading spaces (two per level) give the depth;
there are no separate `cost` and `rows` columns, the numbers stay in the line's own text.

{{< ui tui="results-explain-mysql" web="results-explain-mysql" >}}The same kind of query on "Shop (MySQL)": one line per JSON block, tables with their access type.{{< /ui >}}

{{< callout type="info" >}}
On an engine without EXPLAIN the terminal says `explain is not available for redis` and the browser
`EXPLAIN is not supported by cassandra`. The browser shows the **Explain** button on every SQL editor except
Elasticsearch's, so on Cassandra and DynamoDB it is there but answers with that message.
{{< /callout >}}

## Details and limits

- Explain takes the statement itself: text that starts with `ANALYZE`, `EXPLAIN` or options in brackets is refused
  (`explain takes one plain statement, without ANALYZE or options in front…`), since the server would run it.
- Explain plans one statement. Both UIs refuse a selection holding several with
  `explain needs exactly one statement`; with nothing under the cursor the browser says `no statement at the
  cursor`, the terminal `nothing to explain`.
- It only plans, so safe mode never asks, even for an `UPDATE` or `DELETE`.
- An error from the server (a typo, a missing table) is shown instead of the tree; a plan the parser
  cannot read says `explain: not a PostgreSQL JSON plan` (or MySQL), and an empty answer
  `explain: empty plan`.
- The terminal runs the EXPLAIN on the tab's own connection when the tab is pinned (so temporary tables
  are visible) and writes it to the [history](../history/); the browser plans on the shared pool and does
  not log it.
- Explain never runs the statement, for the index suggestions neither: there is no `EXPLAIN ANALYZE`, also not for a `SELECT`.
