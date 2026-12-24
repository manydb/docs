---
title: Export data
description: Write a table, a filtered table, a page, a query result or several tables to CSV, JSON, SQL INSERTs, Excel or Parquet, with gzip and file-name patterns, in the terminal and in the browser.
weight: 20
---

Export writes rows to a file: a whole table (with the filters you applied), the page you are looking at, a query result, every result tab, or several tables at once. The formats are CSV, JSON, SQL `INSERT` statements, Excel (`.xlsx`) and [Parquet](#parquet); CSV, JSON and SQL can be gzipped. The terminal writes the file on this machine; the browser downloads it.

{{< ui tui="io-export-sql" web="io-export-sql" >}}The export dialog on `orders` with the SQL format, **Include structure** and **Drop table first** ticked.{{< /ui >}}

## How to open it

| | Terminal | Web |
|---|---|---|
| Keyboard | {{< key "C-d E" >}} (`export`) | the same {{< key "C-d E" >}} |
| Table tab | the row menu ({{< key "m" >}}): **Export…** | the **Export** toolbar button, or the row menu: **Export…** |
| Query result | the result menu: **Export…** | the result menu: **Export…**; **Export all tabs** in the result toolbar |
| Sidebar | right-click or {{< key "m" >}} on an object: **Export…**, **Export several tables…** | right-click an object: **Export…**, **Export several tables…** |
| Filter bar | {{< key "M-e" >}} (`filter_export`, no prefix) or the bar menu: **Export filtered rows** | the same {{< key "M-e" >}}, or the **Export filtered rows** button |
| Marked tables | mark tables in the sidebar with {{< key "C-d Space" >}} (`mark`), then {{< key "C-d E" >}} with the sidebar focused | the same |

What gets exported depends on where you are:

- **Sidebar focused** (or no tab open): the marked tables, one file each; with nothing marked, the highlighted object.
- **A table's data tab**: that table, with the filters you applied. The browser leaves out the columns you hid; the terminal asks (**Include hidden columns**).
- **A query tab with a result**: that result. With nothing to export the terminal says "open a table or run a query first"; the browser says "Run a query first, then export its result".

## What you can do

### Terminal

The dialog is titled **Export *table*** (or **Export result**). Fields that do not apply to the chosen format are hidden.

| Field | Shown for | What it does |
|---|---|---|
| **Format** | always | `csv`, `json`, `sql`, `xlsx` or `parquet`. |
| **Header row** | csv | Write the column names first. Starts from `[export] header` (on by default). |
| **NULL written as** | csv | The text written for NULL. Starts from `[csv] null_as` (empty: a NULL is an empty cell). |
| **Line breaks** | csv | `LF` or `CRLF`. Starts from `[csv] line_break`. |
| ⚠ warning | csv | "delimiter and decimal separator are both ",": decimal numbers will be quoted or split", when `[csv] delimiter` and `[csv] decimal` are both a comma. |
| **Gzip** | csv, json, sql | Compress the file; `.gz` is added to the default name. |
| **Include structure** | sql, a table | Write the table's `CREATE TABLE` (its DDL) before the rows. |
| **Drop table first** | sql, a table | Write `DROP TABLE IF EXISTS` first. For a temporal table of SQL Server, `SYSTEM_VERSIONING` is turned off before that. |
| **Current page only** | a table | Only the rows loaded in the grid, instead of the whole table. |
| **Include hidden columns** | a table | On by default: columns you hid in the grid are still written. Turn it off to leave them out. |
| **Include INVISIBLE columns**, on ClickHouse **Include MATERIALIZED and ALIAS columns** | an Oracle, MySQL, MariaDB, SQL Server (`HIDDEN`), CockroachDB (`NOT VISIBLE`) or ClickHouse table that has any | Off by default: `SELECT *` leaves such columns out, and so does the file. The message at the end names the ones that are not in the file. The browser has the same checkbox. A SQL file without them names them in its first line. |
| **Pick several tables (all schemas, one file each)** | a table, engines with schemas | Opens the table checklist instead, see [Several tables](#several-tables). |
| **All result tabs (one file each: name-1, name-2...)** | a query with more than one result tab | Writes every result tab with rows to its own file. |
| **File** | always | Where to write. Starts with the [file-name pattern](#file-names) plus the extension, relative to the folder you started `manydb` in. The default name follows the format and gzip until you edit it. |

{{< key "Enter" >}} starts the export ("file name required" for an empty **File**). When the file exists you are asked **Overwrite *path*?** first.

The **File** field may itself hold a pattern: `{connection}`, `{database}`, `{table}`, `{tag}`, `{date}` and `{time}` in the file-name part are expanded, the folder part is kept as typed. `exports/{table}-{date}.csv.gz` writes `exports/orders-2026-10-29.csv.gz`.

{{< ui tui="io-export-done" >}}A gzipped CSV export of the filtered `orders` table: the status line says "exported 150 rows to …" and the jobs centre lists the finished job, with **o** to open its folder.{{< /ui >}}

### Web

{{< ui tui="io-export-dialog" web="io-export-dialog" >}}**Export orders** with its defaults: CSV with a header row, the file name from `[export] filename`.{{< /ui >}}

| Control | Shown for | What it does |
|---|---|---|
| **Format** | always | **CSV**, **JSON**, **SQL INSERTs** ([not on every engine](#sql-inserts)), **Excel (xlsx)**, **Parquet**. |
| **Rows** | a table | **Whole table (filters applied)** or **Current page only**. |
| warning | CSV | The same delimiter / decimal warning as the terminal. |
| **Header row** | CSV | Starts from `[export] header` (on by default). |
| **NULL as** | CSV | Empty: the `[csv] null_as` setting (the placeholder shows it). |
| **Line breaks** | CSV | **As in the settings**, **LF (Unix)**, **CRLF (Windows)**. |
| **Compress with gzip** | not Excel or Parquet | Same as **Gzip**. |
| **Include the table structure (CREATE TABLE)**, **Drop the table first** | SQL, a table | Same as in the terminal. |
| **File name** | always | The name the download gets. Empty: the `[export] filename` pattern (shown as the placeholder) plus the extension. Tokens are expanded here too. {{< key "Enter" >}} in this field exports. |

Under the fields the dialog says how many columns go out: "*n* visible columns." when you hid some, otherwise "All columns.". A whole-table export runs as a background job and shows "*n* rows written…" while it runs; the file downloads when it is done and a toast says "Export saved". **Cancel** stops it.

There is no "All result tabs" checkbox in the browser; the result toolbar has an **Export all tabs** button instead (see [Query results](#query-results)).

## What each scope exports

| Scope | Terminal | Web |
|---|---|---|
| Whole table | Every row matching the applied filters, in the order of the primary key; without one, in most engines, as they are stored. The grid's sort is not used. How the rows are read depends on the engine, see [Details and limits](#details-and-limits). | The same, as a background job on the server. |
| Current page | The rows loaded in the grid as they are on screen, including pending edits you have not committed; rows marked for deletion are left out. | The page is read again from the database with the grid's filters, sort, page size and offset, so pending edits are **not** in the file. |
| Filtered rows ({{< key "M-e" >}}) | The filters that were last applied; edits in the bar that you have not applied are ignored. With no filter it is the whole table. | The filters as they stand in the bar, applied or not, over the whole table (not just the page). |
| Query result | The rows the result tab holds (up to the row limit it ran with). | As many rows as the result tab shows, **Load more** included. An editable result is written from the rows the server holds; for any other the statement is **run again**. Then only one read-only statement can be exported: "only a single read-only statement can be exported", and "the statement returned no rows" for one that returns none. |
| Columns | All of them, unless you turn **Include hidden columns** off. For a result, all of them. | The columns not hidden in the grid. For a result, all of them. |

### Query results

{{< ui tui="io-export-result" web="io-export-result" >}}Exporting a query result. The table-only fields (structure, drop, page) are not offered; the default name is `result-<date>`.{{< /ui >}}

- **All result tabs** (terminal): one file per result tab with rows, numbered before the extension: `report.csv` becomes `report-1.csv`, `report-2.csv`… (`.csv.gz`, `.json.gz` and `.sql.gz` count as one extension). The status line says "exported *n* files next to *path*".
- **Export all tabs** (web): one CSV download per result tab without an error, named `result-1.csv`, `result-2.csv`… after the tab's position, with the same rows as the export of one result. No options; the toast says "Exported *n* result tabs". A result that was cut at the row limit goes to `result-2-first-300-rows.csv`, and the toast counts such results.
- A SQL export of a result writes `INSERT INTO result (…)`, because a result has no table name; edit the name before running the file.

### The Message view

A statement without rows (or with PostgreSQL notices) shows the Message view. It can be saved as plain text: in the terminal press {{< key "s" >}} in the Message view ({{< key "m" >}} switches between rows and messages), which asks for a **File** (default `message.txt`, with the same overwrite question); in the browser use **Save as text** under the message, which downloads `message.txt`. **Copy** copies it instead.

### Several tables

{{< ui tui="io-export-many" web="io-export-many" >}}Picking tables across schemas. The terminal lists every table of every schema as `schema.table`; the browser groups them by schema with an **All tables of *schema*** box. On an engine without schemas (MySQL, ClickHouse, SQLite, MongoDB…) both list the tables of the open database.{{< /ui >}}

- **Terminal**: **Pick several tables** (or **Export several tables…** in the sidebar menu) opens **Export which tables? (all schemas)**, or **Export which tables?** on an engine without schemas, with the current table ticked. {{< key "Space" >}} toggles, {{< key "a" >}} checks all, {{< key "A" >}} unchecks all, {{< key "Enter" >}} goes on ("no table picked" when none is). With tables marked in the sidebar, {{< key "C-d E" >}} skips the checklist. The next form, **Export *n* tables: one file each**, has **Format**, **Gzip**, **Include structure** (SQL), **Include INVISIBLE columns, if any** (Oracle, MySQL, MariaDB, SQL Server, CockroachDB; on ClickHouse **Include MATERIALIZED and ALIAS columns, if any**) and **Folder** (default `.`, created when missing). Each table goes to `<folder>/<pattern>.<ext>` with `{table}` set to `schema.table` (the table name alone on an engine without schemas), all in one background job ("exported 2 of 5 tables…"). A name that comes twice, as with a pattern without `{table}`, gets `-2`, `-3`… A run that fails or is stopped says how many of the files were written. There is no header, NULL or drop choice here: the header row is always written.
- **Web**: **Export tables** lists the schemas, with the format, **gzip**, **structure** (SQL), **Include INVISIBLE columns, if any** (Oracle, MySQL, MariaDB, SQL Server, CockroachDB; on ClickHouse **Include MATERIALIZED and ALIAS columns, if any**), **Header row** (CSV) and a **File name** pattern applied per table. Each table is its own background job and its own download, so the browser may ask to allow several downloads. Without a pattern, tables from more than one schema are named `schema.table.ext`; with one schema the `[export] filename` pattern is used. A pattern for several tables must have `{table}`.

[System schemas](../../workspace/sidebar/#system-schemas) are left out of both lists, except the one that is open or that has the table you started from. `[sidebar] load_system_schemas` does not change that.

## Formats

### CSV

- Delimiter, quote and quoting follow `[csv] delimiter`, `[csv] quote` and `[csv] quote_mode`: `needed` (default) quotes only fields that hold the delimiter, the quote, a CR or a LF; `always` quotes every non-empty field (an empty field stays empty).
- NULL is written as **NULL written as** / **NULL as**, or `[csv] null_as`, or an empty cell. An empty cell reads back as NULL with **Empty is NULL** in the [import wizard](../import/).
- `[csv] decimal` replaces the decimal point of numbers: floating-point, `numeric` and `decimal` columns. Text that looks like a number and `money` values with a currency sign stay as they are.
- A query that returns two columns of one name (a join) keeps both, each with its own values and the same header.
- A row with one empty column is written as `""`, so it is not a blank line that an import would skip.
- Binary values are written as `\x` and hex digits, `\x00ff`. On SQLite a binary column can also hold a text that reads the same: such a text gets one more backslash, `\\x00ff`, and the import takes it away again. Other programs see that backslash. In a column that is not binary, texts are written as they are.

#### Formula guard

A text cell (and a header name) that starts with `=`, `+`, `-`, `@`, a tab or a carriage return gets a leading `'`, so a spreadsheet does not run it as a formula: `=SUM(A1)` is written as `'=SUM(A1)`. Values that parse as numbers (`-12.5`) are never changed. The guard is always on: the engine has an option to turn it off, but neither dialog nor the API offers it. The import wizard removes the apostrophe again unless **Keep formula apostrophe** is ticked.

### JSON

An array with one object per row, one row per line:

```json
[
  {"id": 1, "status": "paid", "shipping_address": {"zip": "10037", "city": "Springfield"}},
  {"id": 2, "status": "shipped", "shipping_address": null}
]
```

NULL is `null`, booleans and integers stay JSON values, `NaN` and infinities become `null`, other values (dates, decimals, UUIDs) are strings. A `json` / `jsonb` column is written as nested JSON, not as a string. When a query returns two columns of one name, the second key gets a number: `id`, `id_2`. The [import wizard](../import/) reads this format back.

Binary data is a string of `\x` and hex digits, `"\\x00ff"`. JSON holds only Unicode text, so a text that is not UTF-8, which SQLite and ClickHouse take, is written in the same form with all its bytes, and the message at the end of the export names the column and the number of such values. Where the column does not say what a value was, the file does, in the way it escapes the first two characters:

| In the file | The value was |
|---|---|
| `"\u005cx00ff"` | binary data in a column of another type |
| `"\u005c\u007800ff"` | a text that is not UTF-8 |
| `"\\\u007800ff"` | a text that reads `\x00ff` itself |

For any other program all of them are the string `\x00ff`. An import with manydb gives a SQLite table each value back as what it was. A program that reads the file and writes it again loses the difference, and then the column decides, as it does for a file without these escapes.

A ClickHouse array, map or tuple, and a nested value of a MongoDB document, can hold such a text too. It has the same form inside the JSON of that cell, `["ok","\u005c\u007861ff62"]`, in the grid and in every export format, and the message at the end of the export names the column. An SQL export has the bytes of a ClickHouse value instead. An import with manydb gives a ClickHouse table the bytes back. MongoDB documents with such a text are exported, but not imported or changed in that field: manydb refuses to write text that is not UTF-8 there.

MongoDB, DynamoDB and Elasticsearch write each document whole, in the form of the Json view, unless you choose columns: extended JSON on MongoDB (`{"$oid": "…"}`, `{"$date": "…"}`), and on DynamoDB `{"$ss": […]}`, `{"$ns": […]}`, `{"$bs": […]}` for sets and `{"$binary": "…"}` for bytes. On Elasticsearch it is the `_id` with the fields as they were sent; the routing of a document is not in the file. A field a document does not have is left out. An int64 is written `{"$numberLong": "5"}`, so it does not come back as an int32. Such a file imports again without loss. The terminal's **Current page only** writes the page's documents too, except while the grid holds unsent edits: those are only in the cells, so the page is then written as cell text.

### SQL INSERTs

One `INSERT INTO "schema"."table" (columns) VALUES (…);` per row, quoted for the connection's dialect. With **Drop table first** the file starts with `DROP TABLE IF EXISTS`, then with **Include structure** the table's DDL, as the [structure view](../../structure/structure-view/) shows it. On PostgreSQL a whole-table export ends with a `SELECT setval(pg_get_serial_sequence(…))` for each `serial` / identity column, so inserting after a reload does not collide with the copied ids (as `pg_dump` does).

Values are written the way the engine reads them back: binary data as a binary literal (`'\x00ff'` on PostgreSQL, `X'00ff'` on MySQL and SQLite, `0x00ff` on SQL Server, `HEXTORAW('00ff')` on Oracle), dates and times as `2024-01-02` and `2024-01-02 03:04:05` on MySQL, SQLite and ClickHouse and in ISO form with their offset elsewhere, `NaN` / `Infinity` in quotes. On Cassandra, numbers, UUIDs and durations are written bare and collections, tuples, user types and vectors with `fromJson('…')`. A repeated column name gets a number, as in JSON.

MongoDB, Redis, Elasticsearch and InfluxDB have no `INSERT` statement that could read such a file, so SQL is not offered there: use JSON, which holds whole documents on MongoDB and Elasticsearch, or CSV. The API refuses it with `this engine has no INSERT statement, so nothing could read an SQL file: use JSON or CSV`.

On DynamoDB the file has PartiQL, one `INSERT INTO "table" VALUE {'id': 'u1', 'roles': <<'admin', 'dev'>>, …};` per item with the attributes that item has, and importing it as SQL on DynamoDB gives the same items. PartiQL has no statement that creates or drops a table, so neither is offered. An item with binary data, or one whose statement would be longer than the 8,192 characters DynamoDB takes, stops the export with an error; JSON has neither limit. **Current page only** in the terminal needs the page without unsent edits.

Columns the server computes (`GENERATED ALWAYS AS (…)`, `AS (…)`, a SQL Server `rowversion`, the period of a temporal table) are left out, since an `INSERT` cannot set them. The values of an identity column that is always generated are kept: the statements say `OVERRIDING SYSTEM VALUE` on PostgreSQL and turn `IDENTITY_INSERT` on and off around each row on SQL Server. On MySQL and MariaDB the file of a table with an `AUTO_INCREMENT` column begins and ends with a `SET` line, so that a [row with the number 0](../../engines/mysql/#a-0-in-an-auto_increment-column) keeps it.

### Excel (xlsx)

One sheet named after the table (characters `: \ / ? * [ ]` become `_`, cut to 31 characters), the header row first, numbers and booleans as Excel values, NULL as an empty cell. `NUMERIC` and `DECIMAL` values are numbers too and show the decimals they have (`20.00`). A number of more than 15 digits is written as text, because Excel would round it. A text of more than 32,767 characters does not fit an Excel cell: the export stops and names the column and row, so leave that column out or use CSV or Parquet. Binary data, and a text that is not UTF-8, is written as `\x` and hex digits. A control character that an Excel cell cannot hold (such as the escape character) is replaced by `�`. The message at the end of the export names the columns with such texts and how many there are. Gzip does not apply. The header and NULL options are CSV-only and are ignored. Rows go through a temporary file on disk, and the workbook is written when the last row is in; the other text formats are written as the rows arrive.

### Parquet

**Parquet** is offered next to CSV, JSON, SQL and Excel. A column gets the Parquet type that stands for its database type:

| Column | In the file |
|---|---|
| whole numbers | `INT64`; `UINT64` for unsigned ones |
| floating-point numbers, and every number with a fraction in SQLite | `DOUBLE` |
| `DECIMAL`, `NUMERIC`, `NUMBER`, `HUGEINT` | `DECIMAL` with the precision and scale of the column; 38 digits and the longest fraction in the column where it has none |
| booleans | `BOOLEAN` |
| `DATE` | `DATE` (Oracle's has a time of the day: a timestamp) |
| `TIME` | `TIME` in microseconds, without a zone |
| `TIMESTAMP`, `DATETIME`, `DATETIME2` | `TIMESTAMP` that is not adjusted to UTC: the clock as the table shows it |
| `TIMESTAMP WITH TIME ZONE`, `DATETIMEOFFSET`, ClickHouse `DateTime`, BigQuery and Cassandra `TIMESTAMP`, MongoDB dates | `TIMESTAMP` adjusted to UTC: the same point in time in every zone. The offset it was written with is not kept. |
| `UUID` | `UUID` |
| binary, and a column with binary data next to other values or with text that is not UTF-8 | `BYTE_ARRAY` |
| `JSON`, and the lists, structs and maps of DuckDB, ClickHouse, BigQuery and Snowflake | JSON text, marked as `JSON`. They are not written as nested columns. |
| everything else (intervals, `TIME WITH TIME ZONE`, PostgreSQL arrays and `MONEY`) | text |

Timestamps are in microseconds, and in nanoseconds when a value has digits below microseconds. Nanoseconds only reach from 1677 to 11 April 2262: a column that has such digits and also a time outside that range, for example `9999-12-31 23:59:59.9999999` in a `DATETIME2`, is written as text, and the message at the end of the export names it. A point in time has its offset in that text (`2299-12-31 23:59:59.99999999+00:00`), and an import with manydb stores the same point in time again. Every column is nullable, and the column order is the result's.

Details and limits: when one value does not fit the type, the whole column is written as text, so that nothing is lost. That is so for `NaN` in a `NUMERIC` column, PostgreSQL's `infinity`, MySQL's `0000-00-00`, a MySQL `TIME` below zero or above 24 hours, a year before 1 or after 9999, and a number of more than 38 digits. MySQL's `TIMESTAMP` is written as the session shows it, without a zone. From MongoDB and DynamoDB the values in the documents decide the type, not the sample: a column of documents, lists or sets, and one with values of several types, is JSON text marked as `JSON`, in the form of the Json view, so nothing is lost. Whole numbers next to numbers with a fraction are `DOUBLE`, unless one is too long for it. `ObjectId`s are text, and the file notes in its metadata (`manydb.types`) that they were `ObjectId`s, so an import with manydb makes them again. A field that is null is written like one that is missing. A SQLite column can hold text in one row and binary data in the next, and SQLite and ClickHouse take text that is not UTF-8. Such a column is written as binary with the bytes of every value unchanged (a number as its text), and the message at the end of the export names it. The file notes in its metadata (`manydb.mixed`) what each value was, so an import with manydb gives a SQLite table its texts, numbers and binary values back. Other programs see binary data. All rows are read before the first one is written; those after the first 10,000 go through a temporary file, next to the export or in the temporary folder. Two result columns with the same name need an alias. gzip is not offered: a Parquet file is compressed inside.

## File names

The default name comes from `[export] filename`, default `{table}-{date}`, and the extension of the format (`csv`, `csv.gz`, `json`, `json.gz`, `sql`, `sql.gz`, `xlsx`, `parquet`) is added unless the pattern already ends with it.

| Token | Value |
|---|---|
| `{connection}` | the connection's name |
| `{database}` | the current database |
| `{table}` | the table name; `result` for a query result; `schema.table` for several tables in the terminal |
| `{tag}` | the connection's tag (`development`, `production`…) |
| `{date}` | today, `YYYY-MM-DD` |
| `{time}` | now, `HHMMSS` |

An empty token takes one neighbouring `-`, `_` or space with it, so `{tag}-{table}` on an untagged connection is `orders`, not `-orders`. Unknown tokens stay as typed. `/ \ : * ? " < > |` and control characters become `_`; a name that ends up empty is `export`; Windows device names (`CON`, `NUL`, `COM1`…) get a leading `_`.

## Where the file goes

- **Terminal**: the path in **File**, relative to the folder you started `manydb` in. The file is written to a hidden temporary file in the same folder (`.manydb-*`, mode 0600) and renamed into place when complete, so a failed or cancelled export never leaves a half-written file or destroys the old one. The jobs centre ({{< key "C-d M-J" >}}) keeps the full path; {{< key "o" >}} there (or **Open folder** in its menu) opens it in the file manager.
- **Web**: the file is downloaded by the browser into its download folder. A whole-table export is first written to a temporary file on the server; it is deleted after its one download. Up to three finished, not yet downloaded exports are kept per connection (older ones are deleted when a new job starts), and they count towards the 1 GiB temporary-file budget shared with import uploads ("this session's temporary files are over their 1024 MB budget; download or delete finished exports and retry"). A page or query export is streamed straight into the download. In the jobs centre, **Download** fetches a finished export that the dialog did not.

## Details and limits

- An export only reads; it does not pass the [safe mode](../../safety/safe-mode/) gate and works on `read_only` connections.
- The terminal runs one background job (export, import, backup, search) at a time per workspace: "another export, import or search is still running (cancel it first)". Cancel it with {{< key "C-d M-x" >}} (`cancel_queries`) or {{< key "s" >}} in the jobs centre. The browser runs up to four per connection: "4 background jobs are already running on this session; wait or stop one".
- How a whole table is read, and what is in the file when others write to it meanwhile:

  | Engines | How | Rows written meanwhile |
  |---|---|---|
  | PostgreSQL, CockroachDB, Redshift, Greenplum, Vertica, MySQL, MariaDB, SingleStore, SQL Server, Oracle, Cassandra, ClickHouse, MongoDB, BigQuery | one statement | On PostgreSQL, CockroachDB, Oracle, ClickHouse, InnoDB tables, and SQL Server with `READ_COMMITTED_SNAPSHOT`, the file is the table as it was when the export began. On MongoDB every document that is there from beginning to end is in the file once. |
  | SQLite, libSQL, Cloudflare D1, DuckDB | in short steps by `rowid`, so that writers never wait (a view in one statement) | Every row that is there from beginning to end is in the file once. |
  | Redis | in steps by the type's own cursor | See [Redis](../../engines/redis/#limits). |
  | the others, with a primary key of one integer column | in pages by key | the same |
  | the others | in pages by `OFFSET` | Rows can be left out or written twice. |

- A time limit the server sets for statements (`statement_timeout`, `max_execution_time`, `max_statement_time`) does not end an export on PostgreSQL, CockroachDB, MySQL, MariaDB and ClickHouse (there the limits on the size of a result, `max_result_rows` and `max_result_bytes`, do not either; for an account that has such a limit and may not change it, the table is read in pages by `OFFSET`); cancelling the export stops the statement on the server.
- The file holds the rows in the order of the primary key; without one, in most engines, as they are stored. The grid's sort does not apply to a whole-table export; to have the rows sorted, export a query.
- A CSV, Excel or Parquet file of a MongoDB, DynamoDB or Elasticsearch table has a column for every field of any document, also for fields the grid does not show because only later documents have them. The rows go through a temporary file until all are read, so the export needs that room as well. If you choose the columns, the file has only those.
- A failed or cancelled export is always an error and leaves no file. When a query result was cut at the row limit, only its loaded rows are exported, and the dialog says so: `Only the first 500 rows are exported: the query returns more.` The message at the end says it again, and the default name of the file too: `result-2026-10-29-first-500-rows.csv`. A name you type stays as you typed it.
- The process list has its own CSV export (**Export…** in its menu, {{< key "e" >}} in the terminal: `processes.csv`), and a metrics board **exporter** panel opens this dialog on the panel's query (at most 100,000 rows in both UIs, which say so when the query returns more). See [Process list](../../tools/process-list/) and [Metrics boards](../../tools/metrics-boards/).

### Copy as versus export

**Copy rows as…** ({{< key "C-d M-c" >}}, `copy_rows_as`) and **Copy selected cells as…** ({{< key "C-d M-C" >}}) put the selected rows or cells on the clipboard as Plain Text, JSON, HTML, Markdown Table, CSV, CSV with Header or INSERT Statement. Use them for a few selected rows; there is no "export the selection" to a file. Export works on whole tables, pages and results, and writes a file. See [Results](../../sql-editor/results/).

## Settings

| Setting | Default | Effect |
|---|---|---|
| `[export] filename` | `{table}-{date}` | the file-name pattern; empty means the default |
| `[export] header` | `true` | what **Header row** starts from in both UIs, and the header for API calls that do not say |
| `[csv] delimiter`, `quote`, `quote_mode` | `,`, `"`, `needed` | CSV layout |
| `[csv] line_break` | `\n` | CSV line break |
| `[csv] decimal` | `.` | decimal separator of floating-point, `numeric` and `decimal` values |
| `[csv] null_as` | empty | text written for NULL |

See the [settings reference](../../configuration/settings-reference/). The HTTP endpoint is `POST /api/sessions/{sid}/export` (`mode` `table`, `page` or `query`; `job: true` runs a table export in the background, fetched from `GET …/jobs/{id}/file`); see the [API](../../web-ui/api/).
