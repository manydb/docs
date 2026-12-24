---
title: Import data
description: Load a CSV, TSV, JSON, Parquet or SQL dump file into a table, with a preview, column mapping, NULL handling and one transaction per file, in the terminal and in the browser.
weight: 10
---

The import wizard reads a file, shows you the first rows the way the table will receive them, lets you map each file column to a table column, and then loads the whole file in the background. It takes CSV (and TSV or any other single-character delimiter), JSON, [Parquet](#parquet) and SQL dump files. On PostgreSQL, MySQL / MariaDB, SQLite, Oracle and SQL Server a CSV, JSON or Parquet file goes in as one transaction: every row or none.

{{< ui tui="io-import-dialog" web="io-import-dialog" >}}The import wizard opened on `docs_io_suppliers`. The terminal asks for a file path first; the browser uploads the file and shows the preview and the column mapping in the same dialog.{{< /ui >}}

## How to open it

| | Terminal | Web |
|---|---|---|
| Keyboard | {{< key "C-d I" >}} (`import`) | the same {{< key "C-d I" >}} |
| Sidebar | right-click or {{< key "m" >}} on a table: **Import into this table…** | right-click a table: **Import into this table…** |
| Grid | the row menu of a table's data tab: **Import…** | the **…** button of the table toolbar, or the row menu: **Import…** |
| Drag and drop | not available | drop a `.csv`, `.tsv`, `.txt`, `.json`, `.sql`, `.parquet` or `.pq` file, or one of these ending in `.gz`, on a table in the sidebar, or on the grid of an open table |
| Metrics board | an **import** panel opens the wizard on the panel's table | the same |

The wizard aims at the table that is highlighted in the sidebar, or the table of the active tab. In the terminal you can still type another table name in the **Table** field (it is created in the current schema when **Create the table** is ticked). In the browser the dialog is always tied to the table it was opened on: its title is **Import into *table***, and only tables can be imported into (a view answers "Only tables can be imported into").

Dropping a file anywhere else in the workspace opens a `.sql` file in a new editor tab and answers "Drop a CSV, JSON, SQL or Parquet file to import it into this table" for other files on a table tab. Importing a `.sql` file as a *saved query* is a different feature: see [SQL files](../../sql-editor/sql-files/).

## Step 1: the file and how to read it

### Terminal

The terminal wizard is a form. {{< key "Tab" >}} or the arrow keys move between fields, {{< key "←" >}} / {{< key "→" >}} change a choice or a checkbox, {{< key "Enter" >}} goes on, {{< key "Esc" >}} cancels. Fields that do not apply to the chosen format are hidden.

| Field | Shown for | What it does |
|---|---|---|
| **File** | always | Path of the file on this machine. Relative paths are read from the folder you started `manydb` in. A leading `~/` is your home folder. The ending of the path sets **Format**: `.json`, `.sql`, `.parquet` or `.pq`, and `csv` for `.csv`, `.tsv` and `.txt` (a `.gz` behind it does not matter). |
| **Format** | always | `csv`, `json`, `sql` or `parquet`. |
| **First row is the header** | csv | On (default): the first row names the columns. Off: the columns are called `column1`, `column2`… and the first row is data. |
| **Delimiter** | csv | One character. Starts with `[csv] delimiter` from `config.toml` (`,` by default). |
| **File encoding** | always | `utf-8`, `latin1`, `windows-1252`, `utf-16le`, `utf-16be`, `shift_jis`, `gbk`. |
| **NULL as** | csv, json, parquet | Cell text that becomes NULL, for example `\N` or `NULL`. Empty: for CSV the `[csv] null_as` setting is used; for JSON and Parquet nothing is converted. |
| **Empty is NULL** | csv, json, parquet | An empty cell (or a JSON `""`) becomes NULL instead of an empty string. This is how the CSV export writes NULL when `null_as` is empty, so turn it on to read such an export back. On MongoDB, DynamoDB and Elasticsearch leave it off for that: see [CSV files on document engines](#csv-files-on-document-engines). |
| **Keep formula apostrophe** | csv, json, parquet | Off (default): one leading `'` in front of `=`, `+`, `-`, `@`, a tab or a carriage return is removed from CSV cells and CSV header names, which undoes the formula guard the CSV export adds (see [Export](../export/#formula-guard)). A number after the apostrophe (`'-12`) is left alone. On: the apostrophe is kept. The field is also shown for JSON and Parquet, but their values are never changed by it. |
| **Create the table** | csv, json, parquet | Create the table first, with one column per file column. See [Creating the table](#creating-the-table). |
| **Table** | csv, json, parquet | The target table. Pre-filled with the table the wizard was opened on. |

{{< key "Enter" >}} checks the form before moving on: "cannot read that file" when the path is missing or a folder, "table name required" for an empty **Table**, and any error the reader meets in the first 100 rows (a bad delimiter, a blank header, a wrong encoding). The form stays open with your answers, and the wizard remembers them for the next import in the same workspace (except **Table**, which follows the table you open it on). Reading the preview gives up after a minute.

### Web

Pick the file with **Choose File** (or drop it). The format follows the file name (`.json` is JSON, `.sql` a SQL dump, `.parquet` and `.pq` Parquet, anything else CSV) and can be changed under **Source**.

| Control | Shown for | What it does |
|---|---|---|
| **Source** (**CSV** / **JSON** / **SQL dump** / **Parquet**) | always | Same as the terminal's **Format**. |
| **Encoding** | CSV, JSON, Parquet | **UTF-8**, **Latin-1**, **UTF-16 LE**, **UTF-16 BE**, **Windows-1252**. (The browser list has no Shift JIS or GBK; the terminal has.) |
| **Header row** | CSV | Same as **First row is the header**. |
| **Delimiter** | CSV | One character; empty uses `[csv] delimiter`. |
| **Create the table** | CSV, JSON, Parquet | See [Creating the table](#creating-the-table). |
| **NULL as**, **Empty is NULL**, **Keep formula apostrophe** | CSV, JSON, Parquet | Same as in the terminal. |
| **Match columns by** | CSV, JSON, Parquet, existing table | How the file columns find table columns, see [Step 2](#step-2-preview-and-column-mapping). |

The preview refreshes a quarter of a second after each change. For a CSV or SQL file larger than 1 MiB only the first MiB is sent for the preview (cut at its last line break), so the preview is quick on a big file; the import itself reads the whole file.

### TSV and other delimiters

Files with semicolons are common where the comma is the decimal sign, and a TSV file is a CSV file with a tab. When the first line of the file does not have the delimiter of the field, and exactly one of `,` `;` `|` and tab is in it, as often as in each of the next lines (quoted text does not count), both UIs put that one in the **Delimiter** field and say so: `Read with the delimiter ",", which is not in the first line. The file looks like it is separated by ";".` In the terminal the form stays open and {{< key "Enter" >}} goes on; the browser reads the preview again at once. This happens once for a file: what you put in the field afterwards stays, and the note is shown beside the preview or its error.

A tab cannot be typed into the field (the Tab key moves to the next one), but it can be pasted. For files that always come with another delimiter, set it under `[csv]` in `config.toml`, for example `delimiter = "\t"`: the terminal field then starts with it, and the browser uses it whenever its field is empty.

### What the reader accepts

- **CSV**: a UTF-8 byte-order mark is skipped. Quotes follow `[csv] quote` (default `"`), which must be one printable ASCII character that is not the delimiter. Quoting is strict: a stray quote stops the import with its line number instead of swallowing the rest of the file into one cell. Every row must have as many fields as the header: "line 7 has 4 fields, expected 5". A header cell that is empty stops the preview with "column 3 has no name; give it a name in the file". The line break is whatever the file uses; the `[csv] line_break` setting only applies to export.
- **JSON**: either an array of objects (`[{...}, {...}]`) or objects one after another (newline-delimited JSON). The keys of the **first** object are the columns, in their order. A later object may leave keys out (they become NULL) but may not add one: "unexpected key "x" (not in the first object)". On MongoDB, DynamoDB and Elasticsearch every object keeps its own keys, a string stays a string (`"0150"`), and the forms the export writes (`{"$oid": …}`, `{"$ss": …}`) are read as what they stand for. A file that ends before its closing `]` is an error. `null` is NULL, `true` / `false` stay booleans, numbers are passed as their exact text, and nested objects or arrays are stored as JSON text. `\x` and hex digits become bytes in a binary column. The bytes of a [text that is not UTF-8](../export/#json) come back as they were in SQLite and ClickHouse; a text column of another engine gets the `\x` form as text.
- **SQL**: a script of statements; see [SQL dumps](#sql-dumps).
- **Compressed files**: a gzip file, such as an export with **Gzip**, is unpacked while it is read, whatever its name.
- **Other kinds of files** are refused by their content, before anything is sent: an Excel workbook or a zip archive, a Parquet file read as text, a `pg_dump` archive, a UTF-16 file read as UTF-8, and anything else that is not text. An empty file ("the file is empty"), a SQL file without a statement ("the file holds no statements") and a file with column names but no rows are refused too; with **Create the table** the last one makes an empty table.
- **Encodings**: a file read with the wrong encoding is refused ("the file is not valid utf-16le: some bytes cannot be decoded, pick another encoding") instead of loading garbled rows.

## Step 2: preview and column mapping

{{< ui tui="io-import-mapping" >}}The terminal's second step: the first five rows as they will be stored (the empty rating already shows as NULL because **Empty is NULL** is on), then one choice per file column.{{< /ui >}}

The preview applies the same transformations as the import (NULL as, empty is NULL, the formula apostrophe), so what you see is what the table gets. Then every file column gets a target:

- **Terminal**: a second form, **Import *file***, headed **Preview (*n* rows read)** with up to five rows, then **Column mapping: file column → *table***. Each file column is a choice of `(skip)` or one of the table's columns; it starts on the table column with the same name, ignoring case, or `(skip)` when there is none. {{< key "Enter" >}} starts the import; with every column on `(skip)` it stays open.
- **Web**: a drop-down above each column of the preview table, with **skip** and the table's columns. **Match columns by** fills them in:
  - **Name (ignore case)**: only same-name matches; the rest is skipped. The default for a file with column names.
  - **Order**: the first file column goes to the first table column, and so on. The default without **Header row**.
  - **Name, then order**: same name ignoring case first, then the file columns left over take the table columns left over, in order.

  What you choose by hand stays when you change another option, until you change **Match columns by**. A choice that no longer fits is named: `Your choice for mail is not used: the file or people no longer has the column.`

  There is no fuzzy matching in either UI: names match exactly, ignoring case. Both list the file columns that no table column is named after ("Skipped, customers has no column of that name: foo, bar"), so a file for another table is noticed before it loads.

On MongoDB and DynamoDB, and with a JSON file on Elasticsearch, a field the table does not show yet is a new field, not a column to skip: every field of the file starts on its own name (names are case-sensitive there) and is imported as it is, and **skip** leaves one out. A field that first appears after the 100 previewed rows is imported under its own name too. The browser has no **Match columns by** there.

### CSV files on document engines

On MongoDB, DynamoDB and Elasticsearch an empty CSV cell leaves the field out of that document, because that is what the CSV export writes for a field a document does not have. With **Empty is NULL** the field is stored as null instead. A CSV file cannot tell a missing field from an empty text or a null: use JSON to keep the three apart. In a Parquet file a NULL leaves the field out in the same way, and an empty text stays an empty text; **Empty is NULL** stores both as null. A MongoDB row with an empty `_id` gets a new ObjectId.

A CSV file does not say what type a MongoDB `_id` has. In a collection that has documents, manydb reads it as the type theirs have. In an empty or a new collection it goes by the text: 24 hexadecimal digits become an `ObjectId`, because that is how the export writes one, `5` becomes a number, `{"a":1}` a document, and anything else stays text. A text that would be read as something else has to be in double quotes, as in JSON: `"5"` is the text `5` (in the file itself the quotes are doubled: `"""5"""`). The export of a collection writes such an `_id` that way, in CSV and in Parquet files, so `ObjectId`s, texts, whole numbers and documents come back as what they were. Dates, UUIDs, decimals and binary values do not come back from CSV: use JSON or [Parquet](#parquet), which keep the types, for these and for the types of the other fields. An `_id` typed into a new row is read by the same rule.

A row the engine cannot store stops the import, and the error names its line in the file: `line 3: attribute g is a key of index by_g, which takes no empty value and no NULL: leave the attribute out`. In a JSON or Parquet file it names the row: `row 3: …`. The batches before it stay.

Two file columns may not go to the same table column. The terminal refuses the form ("file columns "a" and "b" both map to "x""), the server refuses the import ("file columns 1 ("a") and 3 ("a") both go to table column "a"; map one to another column or skip it"). A file whose header repeats a name therefore needs one of the two skipped or mapped elsewhere when you import into an existing table.

Skipped columns are not sent at all, so the table's default applies to the columns nobody maps.

## Creating the table

MongoDB creates a collection with its first document: in the terminal, type the new name in the **Table** field; in the browser, tick **Create the table** and give the name. A name that is taken is refused there. DynamoDB does not offer it, because a table needs its key: create the table first. Elasticsearch does not offer it either: create the index with a raw request (`PUT /name`), which can give it a mapping.

With **Create the table** ticked the new table gets one column per file column, all nullable and of type `TEXT`, and the mapping offers the file's own column names. A repeated header name gets a numeric suffix (`name`, `name_2`), and **skip** leaves a column out of the new table. Change the types afterwards in the [structure editor](../../structure/structure-editor/), or send typed columns through the API (`column_types`, see [API](#api)).

{{< ui tui="io-import-create" web="io-import-create" >}}**Create the table** with a JSON file. In the terminal the new name goes in the **Table** field; the browser asks for it under **New table** once the box is ticked.{{< /ui >}}

On PostgreSQL, SQLite and SQL Server the `CREATE TABLE` runs inside the import transaction, so a failed import takes the new table with it. MySQL, MariaDB and Oracle commit `CREATE TABLE` on their own: the table is created before the transaction opens and stays when the data fails ("rolled back; the new table stays, MySQL commits CREATE TABLE").

### How values fit the column

When the table exists, its column types decide how a cell is read, so a file written by the [export](../export/) goes back in unchanged:

- `\x` followed by hex digits becomes binary data in a binary column (`BLOB`, `VARBINARY`, `BYTEA`…). In a text column it stays text. In a CSV file `\\x00ff`, with two backslashes, is the text `\x00ff` in a binary column: the [export](../export/#csv) of a SQLite table writes it so.
- A CSV file does not say what kind a value has. A number in a SQLite `BLOB` column comes back as the text `5`; the SQL and Parquet exports keep it a number.
- With `[csv] decimal` set to another character, a number with that character (`1,5`) is read as `1.5` in a numeric column. A number written with a point is accepted too.
- From a JSON file, a value goes into a JSON column as the file has it: the string `"123"` stays a string, `true` stays a boolean, and an object keeps the order of its keys where the column does. A string that holds a JSON document (`"{\"a\":1}"`, the way some tools write JSON columns) therefore stays a string. On MariaDB, whose JSON is text, such a string is stored as the document. A JSON `null` becomes NULL, because the file does not tell the two apart.
- `true` and `false` from a JSON file are those words in a text column.
- Columns the server computes itself (generated columns, a SQL Server `rowversion`) are skipped when the file has them. The values of an identity column that is always generated are kept.
- On MySQL and MariaDB a `0` for an `AUTO_INCREMENT` column is stored as 0, and the import says so when it is done: `0 in column id is kept as 0`. A cell that is NULL (see **NULL as** and **Empty is NULL**) gets the next number.

The preview shows the cells before these steps, because it does not know the table.

## Step 3: the import runs

Importing writes, so it passes the connection's [safe mode](../../safety/safe-mode/) first. The terminal shows the statement `IMPORT <file> INTO <table>` in the confirmation (or asks for the database password, depending on the level). The browser checks the statement kinds the import will run (`INSERT`, plus `UPDATE` for an upsert and `CREATE TABLE` when creating) and shows the confirmation or password field inside the import dialog. On a `read_only` connection the import is refused: the browser before any of the file is uploaded ("this connection is read-only; data-changing statements are refused"), the terminal when the first batch reaches the driver.

{{< ui tui="io-import-done" web="io-import-done" >}}A finished import: the terminal's status line says "processed 8 rows into docs_io_suppliers" and the jobs centre ({{< key "C-d M-J" >}}) lists the job; the browser dialog says "Done. 8 rows in 1 batch." and a toast says "Processed 8 rows".{{< /ui >}}

- Rows are sent in batches of 500, on ClickHouse and DuckDB of 10,000 (fewer when they hold more than 3 MB together). Progress shows in the status line ("importing… 1500 rows in 3 batches") or in the dialog ("Importing. 1500 rows in 3 batches."), and in the jobs centre.
- On **PostgreSQL** (10 and later), **MySQL / MariaDB** and **SQLite** up to 100 rows go into one `INSERT`, which makes a large file several times faster on a server. When such a statement fails, its batch is taken back to a savepoint and sent again row by row, so the error still names the row, and the outcome is that of one `INSERT` for each row. A table where it could differ gets one `INSERT` for each row: one with triggers or a foreign key to itself (MySQL only looks for triggers), on PostgreSQL also one with rules, partitions that are foreign tables, or row security, on MySQL one that is not InnoDB or a session without strict mode, and on SQLite one whose constraints roll back. The other engines, and databases that only speak the protocol of one of these, get one `INSERT` for each row; the next two points are the exceptions.
- On **ClickHouse** a batch is one `INSERT`, because every `INSERT` writes a data part that the server has to merge. A value that does not fit stops the import before anything of its batch is stored. To name the row, manydb tries the rows of the batch on the table function `null()`, which stores nothing; an account that may not use it gets the range of rows only.
- On **DuckDB** a batch goes in as one `INSERT`, which reads the rows from a temporary CSV file that manydb writes and removes. When it fails, nothing of the batch is stored and its rows are sent again one by one, so the error still names the row. A table with a foreign key to itself, a trigger, or a column of type `UNION`, `VARIANT` or `GEOMETRY` gets one `INSERT` for each row.
- On **MongoDB** a batch is one `insertMany`. It stops at the first document the server refuses; the documents before it stay.
- On **PostgreSQL**, **MySQL / MariaDB**, **SQLite**, **Oracle** and **SQL Server** a CSV, JSON or Parquet import pins one connection and wraps the whole file in `BEGIN` … `COMMIT` (on SQLite other writers wait until it is done): a failure anywhere rolls everything back and the message ends in "(rolled back, no rows were imported)".
- On other engines each batch is committed on its own. A failure after the first batch ends in "(processed 1000 rows; rows before the failure were committed)"; the count is that of the finished batches.
- The count says *processed*, not *inserted*: the database reports no per-row count back, so with an upsert that skips rows the number can be higher than what really changed.
- When it is done, the terminal reloads every open tab of that table (and the sidebar when a table was created or a SQL file ran); the browser refreshes the grid or the sidebar.
- The import runs in the background. In the terminal one background job runs at a time per workspace ("another export, import or search is still running (cancel it first)"); cancel it with {{< key "C-d M-x" >}} (`cancel_queries`) or {{< key "s" >}} in the jobs centre. The browser runs up to four jobs per connection; stop one with **Stop** in the import dialog or from the jobs centre. While an import runs, the browser dialog cannot be closed. A stopped import says what is left: "stopped (rolled back, no rows were imported)", or how many rows or statements stay where the engine commits batch by batch.

### Errors and row numbers

A failed batch names the rows it covered and the statement that failed, with the database's own message:

{{< ui tui="io-import-error" web="io-import-error" >}}A rating of `excellent` in a numeric column. The browser dialog shows the whole message: rows 1-3 of the file were in the batch, the statement holds the values of the bad row, and nothing was imported.{{< /ui >}}

`rows 1-3` is the range of file rows in the failing batch (counting data rows, not lines), and the statement after it holds the values of the bad row. PostgreSQL and CockroachDB show it as `Statement: INSERT …` below the message; the other SQL engines put it before the message, with its position in the batch: `rows 1-3: statement 2 (INSERT …): …` is the second row of that batch. After a [`0` in an `AUTO_INCREMENT` column](#how-values-fit-the-column) the message starts with the one row instead: `row 2: …`. The terminal shows the message in the status line and in the jobs centre; the browser shows it in the dialog under **Stopped:**.

## SQL dumps

With the **sql** format the file is run as it is, statement by statement, on the connection's current database. There is no table, mapping or NULL option.

{{< ui tui="io-import-sql" web="io-import-sql" >}}A SQL dump. The browser preview lists the first statements; the terminal goes straight to the import after **Enter**.{{< /ui >}}

- The file is read in 1 MiB chunks and split into statements the same way the SQL editor splits them for the connection's dialect: semicolons inside quotes, comments and PostgreSQL dollar quotes do not split, and MySQL `DELIMITER` lines switch the terminator (the `DELIMITER` lines themselves are dropped).
- Statements are sent in batches of 500. Each batch is one transaction where the engine has them, but the file as a whole is **not** one transaction: a failure leaves the earlier batches applied. On CockroachDB a batch also ends where `CREATE`, `ALTER` or `DROP` statements and others meet, because a new table with a foreign key takes no rows before its transaction has ended: when an `INSERT` fails, the tables made in front of it stay. The counts in the progress and the final message are statements, not rows.
- On **PostgreSQL**, **MySQL / MariaDB**, **SQL Server** and **SQLite** the whole file runs on one connection. What the dump sets (`SET search_path`, `SET foreign_key_checks = 0`, `USE`, `PRAGMA foreign_keys = OFF`) holds for all of it and never reaches your tabs.
- On these engines a `BEGIN` … `COMMIT` in the file, which `sqlite3 .dump` writes, counts instead of the batches, however long it is. A `ROLLBACK` in the file, an error before the `COMMIT`, or a file that ends without one undoes everything since the `BEGIN`; the message says how many statements before it stay. The count leaves out what was rolled back. On MySQL a structure change commits the open transaction, as it always does there.
- On-conflict modes do not apply to SQL dumps.
- PostgreSQL `COPY … FROM stdin` blocks, which `pg_dump` writes by default, cannot be run this way and stop the import with an error (`COPY … FROM stdin waits for data that cannot be sent this way`); dump with `--inserts`, or use [Restore](../backup-restore/) with `psql`.
- The `\restrict` and `\unrestrict` lines that `pg_dump` writes are skipped. Any other command of the `psql` program, such as `\connect`, stops the import with an error that names it: take it out of the file, or use [Restore](../backup-restore/).

{{< callout type="info" >}}
The browser preview always splits as PostgreSQL, because the real dialect is only applied when the import runs. A MySQL `DELIMITER $$` block can therefore look like one long statement in the preview and still import correctly.

A MySQL `DELIMITER` stays in effect until the next `DELIMITER` line, in a file of any size.
{{< /callout >}}

## Parquet

A `.parquet` file is imported like CSV or JSON: the preview shows its columns and first rows, and columns are mapped the same way. Text is text, numbers are numbers, dates, times and timestamps arrive as ISO text, decimals as exact decimal text, UUIDs as text, and binary columns stay binary. A timestamp that the file marks as adjusted to UTC goes into a column with a time zone as that point in time, and into one without as the clock in UTC.

On MongoDB and DynamoDB each value goes in with the type that the file states, whatever it looks like: a text `true` or `{"a":1}` stays text, whole numbers, `DOUBLE`s and booleans stay what they are, and a column marked as `JSON` becomes documents, lists and values, as in a JSON file. On MongoDB a `DECIMAL` becomes a `Decimal128` (one with more than 34 digits is refused, with its row), a `UUID` a UUID, and a timestamp that is adjusted to UTC a date, which keeps milliseconds. Other dates and times are text. Only the `_id` of MongoDB goes by its text too: 24 hexadecimal digits are an `ObjectId`, unless the text is in double quotes. In a Parquet file that an earlier version of manydb wrote from a collection, documents and lists are plain text, and they come back as text: export it again, or use JSON.

A binary column that manydb wrote from a column with values of several kinds (see [Export](../export/#parquet)) goes into SQLite with the kind that each value had. Into a binary column of another engine it goes as bytes, and into any other column the texts and numbers go as text.

Details and limits: only flat files are read; a file with a nested column (a list, struct or map) is refused with the column named. The file is read from its end, so an upload is spooled to a temporary file first. The text-encoding choice does not apply to it. On MongoDB, DynamoDB and Elasticsearch a NULL leaves the field out of the document: see [CSV files on document engines](#csv-files-on-document-engines).

## Limits

| Limit | Value |
|---|---|
| Rows per batch | 500; 10,000 on ClickHouse and DuckDB; 100 on DynamoDB |
| Rows per `INSERT` | 100 on PostgreSQL, MySQL / MariaDB and SQLite, fewer when the rows are wide or long (512 KiB of values); the whole batch on ClickHouse, DuckDB and MongoDB; 1 elsewhere |
| Preview | 100 rows read (the terminal shows 5 of them), one minute in the terminal |
| Browser upload | 512 MiB per file (multipart upload, streamed to a temporary file on the server) |
| Browser temporary disk | 1 GiB per connection for upload spools and finished, not yet downloaded exports together; older finished exports are deleted to make room, and an import that still does not fit is refused with "this session's temporary files are over their 1024 MB budget; download or delete finished exports and retry" |
| Background jobs | terminal: one at a time per workspace; browser: four running per connection |
| Quote character | one ASCII character |

## Upserts and on-conflict modes

Neither dialog offers an on-conflict choice: both import with plain `INSERT`s and stop at the first error, such as a duplicate key. The engine supports two more modes, reachable through the HTTP API (`on_conflict`):

| `on_conflict` | PostgreSQL, CockroachDB | MySQL / MariaDB |
|---|---|---|
| `""` or `stop` | plain `INSERT`; the first error stops the import | same |
| `update` or `replace` | `INSERT … ON CONFLICT (primary key) DO UPDATE SET` every imported non-key column; `ON CONFLICT DO NOTHING` when only key columns are imported | `INSERT … ON DUPLICATE KEY UPDATE col = VALUES(col)` |

Both upsert modes are the same upsert. `replace` does not use MySQL's `REPLACE INTO`, which deletes the old row first (losing the columns the file does not carry and firing cascades). An upsert needs a primary key, needs every key column among the imported columns ("primary key column "id" is not among the imported columns, so no row could ever conflict"), cannot be combined with creating the table, and is refused for SQL dumps and for Redshift, Greenplum and Vertica, which speak PostgreSQL but have no `ON CONFLICT`.

## API

The browser uses `POST /api/sessions/{sid}/import/preview` and `POST /api/sessions/{sid}/import`, as `multipart/form-data` with an `options` part (JSON) **before** the `file` part, or as a JSON body with the file in `content`. The options are `source` (`csv`, `json`, `parquet`, `sql`), `header`, `delimiter`, `quote`, `encoding`, `null_as`, `empty_is_null`, `keep_formula_quote`, `createTable`, `ref` (the table), `mapping` (file column → table column, `""` to skip), `on_conflict`, `column_types` (column → SQL type, for a created table), `confirmed` and `password` (the safe-mode answer). The import answers `{"job": id}`; follow it at `GET …/jobs/{id}/events`. See the [API reference](../../reference/). For CSV the answer of the preview, also a failed one, has `likelyDelimiter` and `delimiterNote`: both empty unless the file seems to have another delimiter.

## Settings

| Setting | Effect on import |
|---|---|
| `[csv] delimiter` | default delimiter (the browser uses it when its field is empty) |
| `[csv] quote` | quote character |
| `[csv] decimal` | decimal separator of numeric columns |
| `[csv] null_as` | cell text read as NULL when **NULL as** is empty |
| `[web] notifications` | desktop notification when a browser import finishes while the page is hidden |

See the [settings reference](../../configuration/settings-reference/).
