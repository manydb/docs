---
title: Known limits
description: Every documented limit and shortcut in manydb, grouped by area, with what you notice and how to work around it.
weight: 60
---

manydb marks each place where it takes a simpler route than the full solution with a `shortcut:` comment in the code. This page collects all of them that you can notice, plus the limits that come from the engines themselves, grouped by area. Each entry says what you see and, where there is one, the workaround. Engine-specific gaps (what a driver cannot do at all) are in [Engines](../../engines/).

## Keys and terminal input

| Limit | What you notice | Workaround |
|---|---|---|
| `C-[`, `C-i` and `C-d` cannot be bound | A terminal sends `C-[` as Esc and `C-i` as Tab, and `C-d` is the prefix. The table views therefore use {{< key "C-d (" >}}, {{< key "C-d )" >}}, {{< key "C-d M-i" >}} and {{< key "C-d M-d" >}} instead of TablePlus's Cmd+[, Cmd+], Cmd+i, Cmd+d. | Rebind them under `[keys]` if you prefer other keys. |
| Ctrl+h/j/k/l move between panes | These four work without the prefix (`focus_left` … `focus_right`), so they take the editor's Ctrl+h and Ctrl+k. | Rebind the focus actions, for example `focus_left = "M-h"`: overriding an action drops all its default keys. See [Troubleshooting](../troubleshooting/#ctrlhjkl-do-nothing-inside-tmux). |
| Mouse in dialogs | In the terminal a click reaches the items, fields and buttons of a dialog, and of the keys named in its frame only {{< key "Esc" >}} and, in a form or a checklist, {{< key "Enter" >}}. The ER diagram and the text views have no cursor to move: the wheel scrolls them. See [Mouse in the terminal](../../workspace/layout/#mouse-in-the-terminal). | Use the keys; every mouse action has one. |
| Paste without bracketed paste | A terminal that does not mark a paste sends it as keys: in the editor nothing is lost, but a line break ends a cell edit or answers a dialog. | Use a terminal with bracketed paste (nearly all have it), or paste into the larger cell editor. |
| One cursor in the terminal editor | `select_next_occurrence` ({{< key "C-d D" >}}) moves the selection to the next match instead of adding a second caret, as the web does. | Use find and replace ({{< key "C-d M-f" >}}) for several occurrences. |
| Vim keys: `:wq` on a new buffer | `:wq` on a never-saved buffer opens Save As and leaves the tab open. | Run `:q` after saving. |
| Shell completion | Bash inserts a connection name that contains a space without quotes. | Quote it by hand: `manydb "Shop (Postgres)"`. |

## SQL editor

| Limit | What you notice | Workaround |
|---|---|---|
| Statements run on a pooled connection | Without a pinned connection, each statement can run on a different server connection, so `SET` and temporary tables do not carry over to the next run (`BEGIN` keeps a connection until `COMMIT`). | Run them together with the statements that need them, or "Pin connection to this tab" in {{< key "C-d p" >}} (`pin_connection`). |
| SQLite: `ATTACH` and `PRAGMA` stay on their connection | The next run usually sees an attached database or a changed `PRAGMA`, because it usually gets the same connection. So do other tabs: after `PRAGMA foreign_keys = OFF` a save can store a row without its parent. While that connection is busy, or after five idle minutes, a statement runs on another one, and an attached table is `no such table`. | Pin the tab for work that needs them, and undo them at the end (`PRAGMA foreign_keys = ON`, `DETACH`). |
| A pinned connection stays on its server | After a reconnect or a database switch, a pinned tab keeps using the old server connection and database. | Unpin the tab and pin again. |
| Right-to-left text in the terminal | manydb sends Arabic and Hebrew in the order it is stored and leaves turning it to the terminal. A terminal that turns it can draw the cursor on another letter of the same word. | Edit such text in the web. |
| A line taller than the pane | With wrap on, the terminal editor scrolls by whole lines: a single line taller than the pane keeps its end off screen. | Turn wrap off ({{< key "C-d M-g" >}}) to reach it. |
| Replace with several lines | In the terminal, a replacement that contains line breaks is inserted on one line (breaks become spaces). | Use the web, or paste the multi-line text. |
| Folds follow the statement text | Two identical statements in one script fold together. | None needed for most scripts. |
| Web folds from a gutter click | A fold made by clicking the gutter is saved with the next edit or fold command, not at once; closing the tab right after the click loses it. | Fold with {{< key "C-d M-z" >}}, which saves at once. |
| Overwrite check for saved queries | The terminal asks "Overwrite saved query *name*?" when a query of that name exists in the folder, but checks by listing the folder first, so a query another process saves in between is overwritten without asking. | |
| Saved queries changed by another program | The terminal reads the list of saved queries again at most every two seconds while you type, so completion can offer a query that was just changed or removed elsewhere. | Type on, or open the Queries tab of the sidebar. |
| manydb's own folder on a slow disk | The terminal writes its small files (state, history, settings, the list of connections) while it handles a key. When that folder is on a slow network drive, keys wait for it. | Keep the config, data and state folders on a local disk. |
| Shared folders are not merged | A pull only moves forward and a push only adds commits; when both sides changed, manydb stops. | Run the `git` command it names, then go on in manydb. |
| Shared files are removed or renamed with git | There is no menu entry for it, and after a change by hand a pull or push stops until you commit or discard it. | Use `git rm` / `git mv` and commit, or your synced drive. |
| A push knows only this machine's publishing | A file published by manydb on another machine, or before `shared.json` was lost, counts as changed by hand. | Commit it with git, or publish it again. |
| Split down | `auto_save_tabs` does not save the text of the second editor: it is gone on the next connect. A page reload in the browser keeps it. | Save the second editor's text to a saved query or file. |
| Rectangular selection (web) | Columns count characters, so tabs and wide characters shift the rectangle. | Avoid block selection over tabs. |
| Index suggestions | Explain only proposes plain indexes for tables that are read in full, on PostgreSQL and MySQL. Expression, partial, `LIKE` and covering indexes are never proposed, nor one for a single partition or on MariaDB. | Read the plan and write the index yourself. |
| MySQL routine bodies without `BEGIN` | A `CREATE PROCEDURE`, `FUNCTION`, `TRIGGER` or `EVENT` whose body is a bare `IF` or loop, with no `BEGIN … END` around it, is cut at its first `;`. | Wrap the body in `BEGIN … END`, or use `DELIMITER`. |
| The formatter knows tokens, not grammar | Beautify handles clauses, CASE blocks, ON CONFLICT and FOR UPDATE; more complex constructs come out flat. | Format those by hand. |
| MongoDB shell scripts | `toArray()` / `forEach()` on a cursor stop after 50,000 documents. | Add a `limit()`. |
| Opening a file from the connection list | The terminal shows it in a read-only viewer, because the welcome screen has no tabs. | Connect, then open the file ({{< key "C-d O" >}}) to edit or run it. |
| AI assistant | ACP custom agents and Copilot / Codex sign-in are not available. | |
| Reconnecting in the browser | Unsent changes in table tabs are kept. The ones in a query result and in a table structure are lost, because they belong to what the old session had read; the question before it says how many. | Send them first. |
| Reconnecting after an edit | The check for another server compares the connection's own settings. A changed alias in `~/.ssh/config`, a changed DNS name or a file replaced at the same path is not noticed. | Disconnect first, then connect again. |
| Query builder | It writes one `SELECT` without subqueries, `UNION`, window functions or expressions; its table list is the schema in the sidebar; changes made in the editor do not go back; its tabs are not opened again on the next connect. | Open the query in the editor and go on there. |

## Results and paging

| Limit | What you notice | Workaround |
|---|---|---|
| Load more can run the statement again | On engines that keep no results open, on a pinned connection, and after an open result was closed (a minute idle, more than four on one connection, or a change you sent), Load more ({{< key "C-d M-m" >}}) runs the statement again, so a slow query is slow again and rows that changed in between can differ. Only read-only statements are re-run ("load more only re-runs read-only statements"). See [Load more](../../sql-editor/results/#load-more) for the engines. | Add a `LIMIT` / `WHERE` that returns what you need. |
| A cut result stays open for a minute | It holds a connection, a snapshot and a shared table lock on the server, so another program's `DROP` or `ALTER TABLE` waits up to a minute. Changes sent by this manydb close it first, as long as both connections name the same host and port. | Close the tab, or run something else in it. |
| MySQL: tables that are not InnoDB | manydb checks once per connection and database whether such tables exist; one created later is not noticed until you reconnect. | |
| Table pages without a fixed order | Where nothing puts the pages of a table in order, the footer says `no fixed order`: a row may be on two pages and another on none. That is a view of more than one page, unless you sort it by a column whose values on the page all differ, and a table without a primary key in these cases: on MySQL and MariaDB when it is sorted by a column without an index and has a `TEXT`, `BLOB`, `JSON` or long `VARCHAR` column, or a filter you typed as SQL; on Redshift, Greenplum, Vertica, SingleStore, Snowflake and BigQuery; and foreign, external, column-store and memory-optimized tables. On ClickHouse it is a `Distributed` table that is not sorted, and for an account with `readonly = 1` every table without a sorting key or not of the `MergeTree` family. | Sort by a column with different values, or export the table: an export has every row once. |
| Sorting a big table without a primary key | On SQL Server and Oracle an index on the sorted column no longer speeds up the pages, because the place of each row settles the order of equal values: about a second for a table of 1,000,000 rows. On PostgreSQL an index still helps, but a sort by a column with few different values has to put the many equal rows in order first: about 0.1 seconds for the first page of 1,000,000 rows with ten different values. | Add a primary key. |
| Rows that others write move the pages | A page is found by counting rows. When somebody adds or deletes rows before the page you are on, or an update moves a row of a PostgreSQL table without a primary key, the next page starts that many rows later or earlier. | Reload, or export the table: on [most engines](../../import-export/export/#details-and-limits) the file is the table as it was at one moment. |
| An open result on ClickHouse | It counts against the server's limits like any running statement: `max_concurrent_queries_for_user`, memory, and `max_execution_time` where one is set. A limit that is reached ends the result with the server's error; the rows on screen stay. | Run something else in the tab, or close it, to end the result. |
| Web: exporting a cut result can write other rows | The export of a query result that cannot be edited runs the statement again. Without an `ORDER BY` the first rows of the second run need not be the ones on screen; none is in the file twice. The terminal writes the rows it holds. | Add an `ORDER BY`, or load the whole result. |
| A grown editable result can show old rows | When Load more has to run the statement again, an editable result keeps the rows it shows, with their edits, and adds the new ones below, whatever their place in the statement's order. | Run the statement again. |
| Web: a limited number of editable results is kept | The server keeps the original values of the editable results your tabs show: up to 50 per connection, table tabs included, and up to 256 MB, where results under 1 MB always stay. The oldest go first. When you send changes made on one that is gone, the web reads its rows again, keeps your changes and asks you to send them once more. When such a query result has to run again for Load more, its pending edits are lost and the web says so. | Send the edits first. |
| Web: a limited number of previews is kept | The server keeps a previewed change until it is sent, its dialog is closed, or a newer preview of the same rows takes its place: up to 20 per connection and up to 64 MB, where previews under 1 MB are not dropped for their size and the newest always stays. Sending one that is gone changes nothing and says "this preview is no longer kept". | Preview the change again. |
| One expression makes a result read-only | An expression or a renamed column in the select list (`upper(name)`, `name AS n`) makes the whole result read-only, also when the primary key is there. The rules are in [Editable results](../../editing-data/editable-results/). | Leave it out, or open the table instead ({{< key "C-d (" >}}). |
| Web results stream in batches | The server fetches a statement's rows, then sends them in batches. | |
| Geometry types that stay hex | Point, LineString, Polygon, the Multi* types and GeometryCollection show as [text](../../browsing-data/data-grid/#geometry-cells) (WKB and EWKB, Z and M). Curve and surface types (CircularString, TIN, …) and the `geometry` and `geography` columns of SQL Server, which have a format of their own, stay as hex in both UIs. In the browser a text of more than 64 KB shows its start only, and such a geometry is edited as hex. | Select `ST_AsText(column)` in a query, on SQL Server `column.ToString()`. |
| Terminal charts | A line chart is drawn as bars in the terminal; the web draws a line. Pie charts on a metrics board are shown as bars. | |
| Header menu in results | Filter, hide and show columns belong to table tabs (greyed out in the web, a note in the terminal); the terminal sorts results by one column. | Add a `WHERE` or select fewer columns in the query. |

## Editing data

| Limit | What you notice | Workaround |
|---|---|---|
| Undoing a commit | It needs `[general] log_original_values = true` at the time of the commit. Refused for tables without a primary key, inserted rows whose key the server generated, masked columns the commit changed (or any masked column of a deleted row), commits over 500 rows or 512 KB, commits sent inside a transaction you opened, and engines without transactions or SQL tables (ClickHouse, Cassandra, MongoDB, Redis, DynamoDB, BigQuery, Vertica, Cloudflare D1, Athena, Elasticsearch, InfluxDB). A deleted row with an always-generated identity key is refused on Oracle too. | Write the reverse by hand; the history has the statements. |
| Rows for undo are read next to the commit | The rows are read just before and just after the commit, not in its transaction, so a write by someone else in that moment can be logged as part of yours. | Check the preview of the undo. |
| Set value with a file into a text column (web) | A file that is not valid UTF-8 is stored as `\x<hex>` text. A binary column gets its bytes. | Use a binary column. |
| Advanced expressions are token-checked | An expression in Set value is checked token by token, not parsed. | |
| Web cell editor | Tab always moves to the next cell, so a literal tab cannot be typed. | Paste the tab character. |
| A save whose row is gone | The save fails (`no row matches the key`), and what an engine with transactions did for it is rolled back; on ClickHouse, Redis and BigQuery nothing is sent; on MongoDB, Elasticsearch and Cloudflare D1 other changes of the same save can stay. manydb does not look on Cassandra, Snowflake, Redshift, Greenplum and Vertica, and there the save is reported as done; on Cassandra the edit makes a new row that has only the key and the changed values. DynamoDB refuses an edit of an item that is gone; a delete of one is reported as done when `[table] check_changed` is `off`. A table with a `BEFORE` or `INSTEAD OF` trigger or a rewrite rule, SQL Server with `SET NOCOUNT ON`, and a second delete in the same save are not checked, because no changed row can be normal there. | Reload the table to see what is there. |
| A save compares loaded values | With `[table] check_changed` a save is refused when someone else changed the same column (see [When someone else changed the row](../../editing-data/commit-preview-discard/#when-someone-else-changed-the-row)). Left out, and named in the preview: masked columns, values over 32 KB, and types without an exact comparison. A trigger that changes other rows of the table while the save runs counts as someone else: a delete of two rows, where the first one makes a trigger number the others anew, is refused. On SQL Server with `SET NOCOUNT ON` or an `INSTEAD OF` trigger a stale edit is not written, but is reported as saved. | Save such rows one at a time, or set `check_changed = "off"`. |
| Temporary tables made by a function | On a pinned connection, manydb sees a temporary table or a changed search path only when your own statement makes it. When a function or procedure does, a result of a temporary table can look editable although the edit goes to the real table of the same name. | Check the preview, or name the schema in the query. |
| MySQL batches on a pinned connection | A pinned MySQL connection runs a batch without its own transaction (a `BEGIN` would commit yours), so a failure midway leaves the earlier statements applied or in your open transaction. A pinned MySQL query is drained, not cancelled, when stopped. | |
| A MySQL or MariaDB write cancelled as it is saved | Before and after its `KILL` manydb looks whether the server is committing. A commit that begins and ends between the two looks is reported as cancelled only. | Look at the table before you run the write again. |
| A MySQL `CALL` that commits | A `COMMIT` or DDL inside a procedure is not seen, so the tab may still show an open transaction after it. | Run `COMMIT` or `ROLLBACK`. |
| MySQL DDL commits implicitly | A failed multi-statement structure change can be partly applied; each statement's result is reported. | Review the preview before committing. |
| Cassandra | Two inserts of the same key in one save tie on the timestamp. | |
| Redis with more than 10,000 keys | The sidebar lists 10,000 keys and says so; its filter, Open Anything and the completion search all of them, for at most 10 seconds and 1,000 matches. | Type more of the name, or the whole name. |
| Redis streams | After an `XDEL` in the middle of a stream on Redis 6, row marks can shift. Filtering or sorting loads at most 100,000 elements of one key, and hash / set pages cannot start deeper than that. | Reload from the first page. |
| MongoDB sort with equal values | When an index starts with the sort field, the sort carries no tie-breaker, so that the index serves it (7 ms instead of 410 ms for the first page of 750,000 matches). The index keeps documents with equal values in one order. If the server picks another index for a selective filter, it sorts in memory, and documents with equal values can then move between pages: one may show twice and another not at all. | Add a second sort column with different values, such as `_id`. |

## Structure and definitions

| Limit | What you notice | Workaround |
|---|---|---|
| Data types list | The type picker offers a fixed list per engine, not the types defined in your database. | Type the type name. |
| CREATE templates (web) | "New view / materialized view / function" opens one template per engine family; you finish the body. | |
| Vertica | Tables, columns, DDL and databases [are not listed](../../engines/profiles/#vertica), and `SET` in one statement leaks to the next. | Use the SQL editor, and pin the tab for settings. |
| PostgreSQL users | Sequence and schema privileges are not listed (tables, views and foreign tables only); a schema name with a dot confuses column grants. | Grant those with SQL. |
| MySQL users | Privileges come from `SHOW GRANTS`, one query per account; roles are skipped. | |
| Sidebar groups | A group with no items is not kept, so a group is created from marked items. | Mark items first (`space`). |
| What a dropped column takes along | The preview names indexes and constraints on PostgreSQL and indexes on MySQL and MariaDB. It does not name MySQL check constraints, nor anything on CockroachDB and the other engines. | Compare the DDL view before and after. |
| `CHECK` of a column on old MariaDB | Before 10.5.10 the server does not say which checks belong to a column, so changing the column there drops its `CHECK`. | Add it again with SQL. |
| ER diagram | Columns and keys are read table by table, so several hundred tables take a while on a far server. On the web canvas a key is added with the mouse only. In the terminal, "copy column" is a filtered list of `table.column` rather than a cursor in the drawing; a box wider than the screen scrolls sideways. | |

## Import, export and backup

| Limit | What you notice | Workaround |
|---|---|---|
| SQL export from DynamoDB | An item with binary data or with a very long statement [stops the export](../../import-export/export/#sql-inserts). | Export JSON. |
| Files that a file runs | Restore does not read them (`source`, `\i`): see [Files that choose their own database](../../import-export/backup-restore/#files-that-choose-their-own-database). | Run the file with the database's own tool. |
| Transactions in a SQL dump | DuckDB refuses a file with its own `BEGIN` (`cannot start a transaction within a transaction`). Oracle and Snowflake commit each batch of 500 statements, so a `ROLLBACK` in the file undoes only its own batch. The same holds on MySQL after `SET autocommit = 0` without a `START TRANSACTION`. | Take the `BEGIN` and `COMMIT` out of the file for DuckDB, or run it with the database's own tool. |
| CSV quote character | Only an ASCII quote character is supported; `[csv] line_break` is ignored when importing. | |
| Export in pages | Snowflake and Athena read a table in pages, and so does ClickHouse for an account with a limit on time or result size that it may not change. Without a key of one integer column, rows that others add or delete meanwhile can be in the file twice or not at all, and so can rows that differ only in a column the engine cannot sort by (`json`, `xml`, `text`, LOBs). | Export while nobody writes, or a copy of the table. |
| Export and locks | An export that reads a table in one go keeps `ALTER TABLE`, `DROP TABLE` and `TRUNCATE` waiting until it ends (not on ClickHouse; on MongoDB, dropping the collection ends the export with an error), and on PostgreSQL `VACUUM` cannot remove rows that were deleted meanwhile. On MySQL and MariaDB a table that is not InnoDB is locked for writers, as with `mysqldump`; so is an SQLite file that is not in WAL mode while a view or a `WITHOUT ROWID` table is exported. SQL Server without `READ_COMMITTED_SNAPSHOT` lets writers in, and a row that an update moves meanwhile can be in the file twice or not at all. | Export at a quiet time, or cancel the export. |
| SQL export from Oracle | The values of an identity column that is always generated are in the file, and Oracle refuses them on import. | Make the column `GENERATED BY DEFAULT` first. |
| SQL import preview | The preview splits statements as PostgreSQL; the real dialect applies when the import runs. | |
| MongoDB restore of a compressed archive | The other engines see by themselves that a file is gzip; `mongorestore` is told what the **Gzip** tick says. | Tick **Gzip** for an archive written with it. |
| Backups through a tunnel | Except on CockroachDB, backup and restore are refused for a connection with an SSH tunnel or a SOCKS proxy: the database's tools connect on their own and would miss it. | Run them on a machine that reaches the database directly. |
| MariaDB backup with TLS | MariaDB's tools cannot check a certificate without the host name, so `verify-ca` checks both. With `require` they go on without encryption if the server has TLS turned off. | Use `verify-full` to be sure. |
| MongoDB backup with TLS | MongoDB's tools cannot check a certificate without the host name, so `verify-ca` checks both, and a server whose certificate has another name is refused. | Use a certificate with the server's name, or `require` to check nothing. |
| ClickHouse backups | Backup and restore run server-side to a disk named `backups` in the server's configuration; File is a name on that disk, not a local path. | Configure the `backups` disk on the server. |
| Stopping the server during an import (Windows) | The uploaded file stays in the temp folder as `manydb-import-…`; elsewhere it is removed however the server ends. | Delete it. |
| Web backups | A file pattern without an extension gets `.sql` (or `.sql.gz`) whatever the format; a failed restore into a new database leaves that database in place and says so. | Drop the database yourself if you do not want it. |
| Cancelling on Windows | Only the direct child process is stopped, not the processes it started. | |
| Migration file numbers | The next number is read from the folder when you save. If another program adds a file with the same number and another name in that instant, both stay. No file is replaced. | Rename one pair. |
| Data diff | Each side is read whole, so a table with more rows than the connection's row limit [stops the diff](../../tools/data-diff/#limits). | Raise the row limit ({{< key "C-d L" >}} or `[general] row_limit`). |
| Board export | The file of an exporter panel holds [up to 100,000 rows](../../tools/metrics-boards/#importer-and-exporter-panels), whatever the connection's row limit is. When the query returns more, the message and the name of the file say so. | Export the query from an editor tab, or the whole table. |

## Search and tools

| Limit | What you notice | Workaround |
|---|---|---|
| MongoDB: values deep inside a document | Search in database and the text filters look [12 levels deep](../../engines/mongodb/#filters). | Filter on the field with a query of your own. |
| Schema diff: changes that are left out | A change without a safe statement is not in the plan, but [named with its reason](../../tools/schema-diff/#what-cannot-be-planned). | Make it by hand. |
| System schemas are recognised by name | Search skips `pg_catalog` and `information_schema`, and on PostgreSQL and CockroachDB the tables of `information_schema`, `crdb_internal` and every `pg_*` schema open read-only, also for a superuser ([more](../../workspace/sidebar/#system-schemas)). | Change them with a statement in the SQL editor. |
| Assistant chat search | Searching chats reads every chat file of the connection. | |
| Saved-query rename | Renaming is a copy and a delete; a crash between the two leaves both files. Saved queries track no creation time, so "Sort by created" uses the modified time. | Delete the leftover file. |

## Connections and engines

| Limit | What you notice | Workaround |
|---|---|---|
| ClickHouse: a query that somebody killed | manydb reports that rows are missing, but it [cannot always tell](../../engines/clickhouse/#browsing-paging-and-counting). | |
| Elasticsearch: long texts | Filters miss some texts longer than `ignore_above`; which ones [depends on the server](../../engines/elasticsearch/#details-and-limits). | Give the field a larger `ignore_above`. |
| `ssl_mode = prefer` without TLS | ClickHouse, Redis, MongoDB and DynamoDB have no opportunistic TLS: `prefer` connects in plain text there. On Cassandra, `prefer` means TLS without certificate checks. | Use `require` or `verify-full` when the server must be encrypted. |
| PostgreSQL bootstrap on a reused connection | After a statement changes session state (`SET`, `SET ROLE`, temporary tables), the pooled connection is reset and the `bootstrap` statements are replayed before it is used again. If a replayed statement fails, that connection is closed without a message and the next statement gets a fresh one. | Check a bootstrap that fails only some of the time in the console of a new session. |
| Turso, Cloudflare D1 and Athena | Tested against a recorded protocol, not a live account. The same holds for InfluxDB 2.x and OpenSearch. | Check a statement in Preview before you send it, and report what differs. |
| libSQL and Turso transactions | `BEGIN` in the editor is refused, because the server drops an idle connection after a few seconds. Commits from the grid are atomic. | Send the statements together from the grid, or use the `turso` shell. |
| Large integers on Cloudflare D1 | D1 rounds integers beyond 9007199254740991. manydb reads them again as text; where it cannot, the cell ends in `(rounded by D1)`. | `CAST(col AS TEXT)` in the query. |
| Athena costs | Browsing is a billed query, an export runs one per 100,000 rows, and a table is not counted by itself. Pages have no order of their own, because sorting everything would be billed as well. | Filter on a partition key; sort by a unique column before paging; use `UNLOAD` for large exports. |
| Elasticsearch lists in a cell | A text that is itself a JSON list, such as `[1,2]`, is stored as a list when it is typed into a cell. Aliases and data streams are read only, and with masked columns aggregations and queries inside a raw `/_sql` or `/_query` request are not shown. | Write it with a raw request or a JSON import; edit the index behind the alias. |
| InfluxQL counts | With more than one field, points are counted by reading them, up to 100,000. Past that you get a message, not a number. | `SELECT COUNT(field)` for one field. |
| InfluxQL sorting and retention | Only `time` can be sorted, and measurements come from the default retention policy. | Name the policy in the editor: `"one_year"."weather"`. |
| Bootstrap statements | ClickHouse turns `SET k = v` bootstrap statements into client settings, takes the database from `USE db` and runs any other statement once, on one connection. Cassandra runs bootstrap once on connect (`USE ks`, `CONSISTENCY level`). No engine reports how long a bootstrap statement took: the console lists it without a duration. | Keep bootstrap to `SET` / `USE`. |
| A URL's `ssh_key` | A pasted URL's `ssh_key` is kept as given. | Check the path after importing a URL. |
| The MCP server sees startup connections | Connections added after `manydb --frontend` started are not visible to its MCP server. | Restart the server. |

## Web UI

| Limit | What you notice | Workaround |
|---|---|---|
| Browser storage | The access token (`sessionStorage`), the last workspaces, sidebar item colours, ER diagram positions and colours and the metrics board layout live in this browser (`localStorage`). Another browser or port starts without them; private mode keeps the token only until reload. | With `--secure`, reopen the printed `#token=` address. |
| The lock screen | The passcode locks the whole web server, not one tab: locking or reloading one tab locks every other tab too, and entering the passcode in one opens the API for all of them. | Enter the passcode in the tab you use. |
| `USE` hidden in a routine | `USE` is noticed when it is a statement of its own. One that runs inside a procedure, an `EXEC` or dynamic SQL, such as `PREPARE s FROM 'USE other'; EXECUTE s;` on MariaDB, may change one pooled connection only: the workspace and your next runs stay on the old database. MySQL refuses these forms. | Write `USE` as its own statement, or pin the tab. |
| Login lockout | Five wrong passwords within ten minutes lock logins from that address for 60 seconds. Behind a reverse proxy all visitors share the address of the proxy, so there it is everyone. | Wait a minute. |
| Settings | Settings that name a path on the server cannot be changed from the browser. Of the others the server reads a few only when it starts; the dialog [names them](../../configuration/config-file/#in-the-browser) after a save. | Edit `config.toml`, and restart the server. |
| Theme colours | The web uses a small copy of each palette's colours, not the terminal's full tables. | |
| Column widths | The web assumes an 8-pixel terminal cell when it saves column widths, so widths round-trip with the terminal approximately. | |
| SSH log | "Enable SSH log" cannot switch the log on from a page. | Start the server with `--ssh-log FILE`. |
| "Add to metrics board…" | Greyed out in the web result menu. | Show the result as a chart and press **Add to Metrics Board**, or add a panel on the board and paste the query. |
| Console "Errors only" | Matches lines the server marked as failed, or whose text says error, failed or exception. | |
| Job progress | The jobs drawer samples a running job every 150 ms, so very short steps can be skipped in its output. | The final result is always shown. |

## Alerts

| Limit | What you notice | Workaround |
|---|---|---|
| Mail login | Only the PLAIN login (over TLS) is supported, not LOGIN or OAuth, so Microsoft 365 and accounts that need OAuth refuse it. | Use an app password, a relay, or a webhook. |
| A failed alert is not sent later | After three tries in a few seconds the alert is given up, even while the condition still holds; the failure is shown under the schedule. | Fix the target and use **Send test**. |

## Clipboard

| Limit | What you notice | Workaround |
|---|---|---|
| OSC 52 length | Some terminals drop OSC 52 copies near 100 KB. | Export instead of copying large results. |
| tmux | tmux with `set-clipboard off` swallows OSC 52 and manydb cannot tell. | `set -g set-clipboard on` in `~/.tmux.conf`. |
| Windows | `clip.exe` reads the ANSI code page, so non-ASCII text may arrive garbled. | |
| Interleaving | An OSC 52 sequence can interleave with a screen redraw. | Copy again. |

## Safety and AI

| Limit | What you notice | Workaround |
|---|---|---|
| Read-only detection is not a parser | Safe Mode 2, Alert Mode 2 and read-only checks classify statements by keywords. A disguised write could be taken for a read. | Use `read_only = true` on PostgreSQL and MySQL, where the server enforces it; elsewhere use a database login that cannot write. |
| MCP read-only queries | `execute_read_query` runs in a read-only mode the database enforces (PostgreSQL, MySQL, MariaDB and engines that speak their dialect, and SQLite files); the other engines refuse it. A function that reaches out of the database, such as `dblink_exec`, is refused by name. On PostgreSQL and Greenplum it is also found [inside the views and functions](../../automation/mcp-server/#inside-views-and-functions) a statement uses, but not in SQL that a function puts together while it runs, in functions written in C, or in casts, domain checks and row-level security policies. On the other engines it is not found inside a view or another function. Redaction does not recognise backslash escapes or `$tag$` strings. | Give MCP tokens the `read-only` scope. |
| MCP approvals | If the request ends before you answer an approval sheet in the terminal, the sheet stays until you dismiss it and the answer is dropped. MCP clients cannot be disconnected one by one. | Remove the token from `[[mcp.token]]` and restart. |
| Masks and renamed columns | A masked column is followed through aliases, expressions, subqueries, `WITH`, `UNION`, `RETURNING` and `* REPLACE`, but not when a whole row becomes one value (`row_to_json(u)`), nor into a view that has it under another name. Columns whose source the statement does not say are hidden: `FROM customers t(a, b)`, `min(COLUMNS(*))`, and all columns of `SELECT … UNION SELECT * …`. When manydb cannot read a statement to its end, all values of its result are hidden, and a statement with more than 1,000 parentheses inside each other is not run on such a connection. On MongoDB the results of scripts and of stages that manydb does not know are hidden as a whole. On Redis so are the replies of scripts, of `HVALS`, `DUMP` and `GETRANGE`, and of commands that manydb does not know. InfluxQL does not list tag values or series on such a connection. | Revoke the column in the database. |

## Crashes

Panics in the main loop of the terminal UI and in web requests are logged to `crash.log`. So is a panic while the terminal plans or runs a statement or writes a file: it is shown as an error, `internal error: … (see …/crash.log)`, and the program goes on. A background job that panics (an export, an import, a search) ends as a failed job; in the browser it is in the log too, in the terminal it is not. A panic in any other background command of the terminal UI ends the process without a crash log. A panic before the first workspace opens is logged without console lines, because the console belongs to a workspace. See [Troubleshooting](../troubleshooting/#crashes-and-bug-reports).
