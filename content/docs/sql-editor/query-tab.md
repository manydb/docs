---
title: Query tab
description: Open a SQL editor tab, run the statement under the cursor, the selection or the whole file, cancel a run, set the row limit and keep one connection for a transaction.
weight: 10
---

A query tab is an editor with a results pane under it. You type one or more statements, run the one
under the cursor or all of them, and read the rows below. The tab keeps its text when you disconnect,
and it can hold on to one connection when you work in a transaction.

{{< ui web="editor-query-tab" >}}A query tab in the browser: the toolbar, the editor, and the results of the last run.{{< /ui >}}

## How to open it

| Terminal | Web |
| --- | --- |
| {{< key "C-d e" >}} (`new_query_tab`) | {{< key "C-d e" >}} |

The terminal names the tabs `SQL 1`, `SQL 2`…, the browser `Query 1`, `Query 2`…. A tab opened from a
`.sql` file has the name of the file, and shows `●` while it has changes that are not in the file (see
[SQL files](../sql-files/)).

## Run

| Do | Terminal | Web |
| --- | --- | --- |
| Run the statement under the cursor | {{< key "C-d Enter" >}} (`run_current`) | **Run**, {{< key "C-d Enter" >}}, or Ctrl+Enter (Cmd+Enter on a Mac) |
| Run every statement in the editor | {{< key "C-d M-Enter" >}} (`run_all`) | **Run all**, {{< key "C-d M-Enter" >}}, or Ctrl+Shift+Enter (Cmd+Shift+Enter) |

With text selected, both commands run the selection and nothing else, in both UIs. They say so before you press one: the bar under
the terminal's editor names what its keys would run now (`run statement at cursor`, `run all`, or
`run selection (3 statements)` for both), and the browser's **Run all** reads **Run selection**. Statements end at `;`. manydb splits them
the way the database does, so a `;` inside a string, a comment or a routine body does not cut a
statement in two.

On SQL Server and MariaDB, statements that belong together are sent as one: see
[SQL Server](../../engines/sqlserver/#scripts-and-batches) and [MariaDB](../../engines/mariadb/#blocks).

Several statements run one after another, each with its own [result tab](../results/). When one fails,
the rest still run, unless `return_on_error` is on. After a `USE`, or a `SET` of the role or the `search_path`, that
failed the rest is never run: it would work on the wrong tables. The same goes for the copy step of an [SQLite schema
diff](../../tools/schema-diff/#sqlite), after which the table is dropped. A run of more than 100 statements keeps one summary
(see [Result modes](../result-modes/)).

A tab runs one thing at a time: a second run says `a query is already running; cancel it first`. When
the result tabs hold edits you have not committed, a new run asks before it discards them.

`run_default = "all"` makes **Run all** the first button in both UIs. The keys stay the same.

### On production and read-only connections

Before anything is sent, the statements pass the connection's safety checks: a read-only connection
refuses statements that write, and a safe mode may ask you to confirm them. See
[Safe mode](../../safety/safe-mode/).

## Cancel

| | Terminal | Web |
| --- | --- | --- |
| Cancel this tab's run | {{< key "C-d ." >}} (`cancel_query`) | **Cancel** on the toolbar, or {{< key "C-d ." >}} |
| Cancel from any pane | {{< key "C-d M-x" >}} (`cancel_queries`) | {{< key "C-d M-x" >}} |

The statement that runs is cancelled and the ones after it are not started. What had already finished
keeps its results. The terminal says `query cancelled`, the browser `Cancelled after 1240 ms.`

manydb asks the server to stop the statement, and a write that was stopped is not saved. Two things can still
happen, and then both UIs say so as soon as the server has answered:

- The statement had finished before the cancel arrived. `The statement had finished before the cancel reached the
  server: what it changed is saved.` A `COMMIT` that had finished is named the same way: the transaction is saved.
- The server gave no answer, or was already saving. `The statement may have been saved all the same`: look at the
  table before you run it again. On ClickHouse this is so for every cancelled write: a mutation (`ALTER TABLE …
  UPDATE` or `DELETE`) goes on in the background, and an `INSERT` keeps the blocks it has written. On SQL Server it is so for
  every cancelled write outside a transaction, because the server gives the same answer whether it saved it or not.

### Slow queries

When a statement runs longer than `[general] query_timeout_secs` (300 seconds by default),
manydb does not stop it. It asks: `The server is taking too long (over 300s)`, with **Keep waiting** and
**Cancel the query**. {{< key "Esc" >}} in the terminal keeps waiting. The question closes by itself when
the statement finishes, and comes back after another period of the same length.

## Row limit

The limit is the number of rows a `SELECT` loads at first, not a change to your SQL.
[Load more](../results/#load-more) fetches the rest.

| Terminal | Web |
| --- | --- |
| {{< key "C-d L" >}} (`set_limit`): 100, 500, 1000, 5000, 10000, 50000, 100000, 500000 or **No limit** | the **Limit** box on the toolbar: the connection's limit, or 100, 1000 or 10000 when that is lower |

The terminal starts at 1000 and remembers what you choose for each connection. The browser never goes
above the connection's own row limit.

## One connection for a transaction

Statements normally run on any free connection of the pool. That is fine for a `SELECT`, but `BEGIN`,
`SET` and temporary tables belong to one connection. Three things keep a tab on one:

- **`BEGIN` does it for you.** The tab says `This tab now keeps one connection until COMMIT or ROLLBACK`
  and gives the connection back at the end of the transaction. `SET autocommit = 0` on MySQL counts as `BEGIN`.
- **Run the statements together.** On PostgreSQL, MySQL, MariaDB and SQL Server a run with `SET` or a temporary
  table followed by other statements uses one connection, and gives it back at the end. A `SET` you run
  on its own has no effect on the next run.
- **Pin the tab** when you want `SET` or a temporary table to last: the action `pin_connection` in
  [Open anything](../../workspace/open-anything/) in the terminal, the **Pin** button in the browser. Do it
  again to release the connection.

Edits you save in the results of such a tab run on its connection and join the open transaction, so `ROLLBACK` takes them
back. This also holds for a result you read before `BEGIN`. Edits in a table tab are not part of it: they are committed on
their own, and wait when the transaction has the row locked. On
SQLite and SQL Server a save that fails takes only itself back. Some SQL Server errors, such as a failed conversion,
end the whole transaction; the message then says that it is lost.

The terminal marks the tab `[pinned]`, and `[tx]` while a transaction is open. The browser shows
**Pinned** and the chip **transaction open**. Releasing a tab with an open transaction asks first:
`This tab has an open transaction. Release the connection and roll back?`

Pinning works on PostgreSQL, MySQL, SQLite, SQL Server, Oracle, Vertica and the databases that speak
the PostgreSQL or MySQL protocol. Elsewhere the terminal says that the driver
`cannot pin a connection to a tab`, and the browser has no button.

{{< callout type="warning" >}}
The web server releases a pinned connection that has been idle for 10 minutes. An open transaction on it
is rolled back.
{{< /callout >}}

When the server or the network ends a pinned connection, its transaction is gone too. The next statement fails and the
message says so: `the connection is lost, and the open transaction with it: it is rolled back`. Nothing after it in that
run is sent. A tab that `BEGIN` had pinned is released, so your next run uses a new connection; start again from `BEGIN`.
A tab you pinned yourself stays pinned and refuses every statement until you unpin it.

## Change the database or the schema from the editor

`USE other` moves the whole workspace to that database, as the [database picker](../../connections/sessions-and-databases/)
does. It closes the table tabs, because their rows are of the old database, and results that are still open can be read but
not edited any more. The terminal asks first when a tab has unsent changes; the browser asks before it closes the tabs, and
**Not yet** keeps them (requests from them are refused until you continue). `USE` waits up to two seconds for a statement or a job that is still running, and is refused
after that. In a pinned tab `USE` moves only the connection of that tab.

`SET search_path TO app` on its own holds for that run only, and the result says so. Pick the schema above the sidebar
instead, run the `SET` together with the statements that need it, or pin the tab.

After a `CREATE`, `ALTER`, `DROP` or `RENAME` the sidebar and the completion list are read again.

## Save the text

| Do | Terminal | Web |
| --- | --- | --- |
| Save as a [saved query](../saved-queries/) | {{< key "C-d a" >}} (`add_to_queries`) | **Save query**, or {{< key "C-d a" >}} |
| Save as a file | {{< key "C-d W" >}} (`save_sql_as`) | {{< key "C-d W" >}} |

After you save a query, or open a saved one, later edits in that tab are written to it as you type
(`auto_save_queries`).

`auto_save_tabs` decides which tabs come back the next time you connect: the `first` one, `all` of them,
or `none`. The browser also keeps table tabs with `all`, and opens them again only on the database they were of.

## Details and limits

- With nothing under the cursor, a run says `nothing to run`.
- MongoDB and Redis tabs take that database's own commands. The browser has a box on the toolbar to
  choose between the MongoDB shell syntax and a command document.
- In the browser, drag the line between the editor and the results to resize them, or focus it and press
  {{< key "Up" >}} or {{< key "Down" >}}. A double-click resets it.
- Reconnecting, or switching database, does not move a pinned tab in the terminal: it stays on the old
  connection until you release it.

## Settings

In `[editor]` (see the [settings reference](../../configuration/settings-reference/)): `run_default`,
`return_on_error`, `result_mode`, `auto_save_queries`, `auto_save_tabs`; in `[general]`: `query_timeout_secs`, `row_limit`.
