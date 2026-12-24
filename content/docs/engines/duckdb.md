---
title: DuckDB
description: What manydb supports on DuckDB, how it runs the duckdb command-line tool, and what that means.
weight: 102
---

DuckDB (`driver = "duckdb"`) opens a local file. DuckDB has no pure-Go client and the release binaries are built without cgo, so manydb runs the **`duckdb` command-line tool**, once per call. Install it (`brew install duckdb`, or see duckdb.org) or point the connection at it:

```toml
[[connection]]
name = "analytics"
driver = "duckdb"
database = "~/data/analytics.duckdb"
tools = { duckdb = "/opt/homebrew/bin/duckdb" }   # only when it is not on the PATH
```

As a URL: `duckdb:///absolute/path.duckdb`. A file that is there also opens by its path alone: `manydb ./sales.duckdb`.

## What works

- Schemas, tables, views and sequences; columns, primary keys, unique constraints, indexes and foreign keys; the DDL DuckDB keeps.
- Browsing, filters (case-insensitive `ILIKE`), paging, row estimates; editing rows, applied in one transaction.
- The structure editor adds, renames and drops columns and changes a column's type, NULL-ability and default.
- **Generated columns** show `GENERATED ALWAYS AS (expr) VIRTUAL` in Extra; DuckDB has no `STORED` ones. Their values are only for reading, and every `INSERT` leaves them out. A clone gets an ordinary column with the values.
- A column's **collation** is part of its type: `VARCHAR COLLATE nocase`. The structure editor adds, changes and removes it there.
- `EXPLAIN` as a tree (from DuckDB's JSON plan); lists, structs, maps and unions are shown and edited as JSON text, and a `BLOB` as `\x` and hex digits.
- Everything DuckDB itself reads: `SELECT * FROM 'file.parquet'`, `read_csv(...)`, and so on.

## Details and limits

- **One process per call.** The file is opened and closed by every statement, so nothing stays locked while manydb is idle, but session state (temporary tables, `SET`, an open `BEGIN`) does not carry from one statement to the next. Changes made through the grid are sent as one transaction in one call.
- **One writer at a time.** DuckDB lets a single process write a file, and nobody else read it meanwhile. The statements of all tabs and connections of one manydb on the same file therefore wait for each other; those of [read-only](../../connections/) connections run side by side.
- When another program has the file open (the `duckdb` tool, a notebook, a second manydb), a statement tries again for two seconds. Then it fails without having run, and the message names the process. Close the file there; if the other program only reads it, a read-only connection works too.
- The tool does not report how many rows a statement changed, so `UPDATE` and `DELETE` answer "OK" without a count.
- Values are bound as literals (the tool has no parameters); they are quoted by manydb.
- The tool reads a statement line by line: it drops the `\r` of a Windows line break and stops at a NUL character. A text with one of them is therefore sent as `e'…\r…'`, or with `chr(0)`, and arrives as it is. A table or column name with one is refused with a message.
- An in-memory database (`:memory:`) is refused: it could not outlive one statement.
- DuckDB cannot drop a constraint; keys and foreign keys are set at `CREATE TABLE`, and so are generated columns.
- **A table with an index:** DuckDB drops, renames and retypes no column of it. A structure plan therefore drops the table's indexes and creates them again after the change, in the same transaction. To drop a column with an index on it or behind it, or to give an indexed column another type, it also moves the rows to a new table, which takes a while on a large one and needs the space for a second copy. The preview shows every statement. When one is refused, the table, its rows and its indexes are as before.
- **Renaming a table** drops and creates its indexes the same way, from the sidebar and in the web's structure editor. A table with a foreign key keeps its name: DuckDB 2.0 would leave the old name in the table that it references, and then refuse every `DELETE` there and any change of its key (`Table with name … does not exist`). A table that another one references cannot be renamed either. Make a new table and copy the rows.
- A file that has that error already, because the table was renamed with a statement or an older manydb, can be repaired. Create a table under the name in the message, with a foreign key to the table that refuses the `DELETE`, of the same type as its key, and drop it again: `CREATE TABLE old_name (x INTEGER REFERENCES parent (id)); DROP TABLE old_name;`
- What DuckDB cannot do at all is refused before anything is sent: dropping a column of a primary key, `UNIQUE` constraint or foreign key, or one that stands before such a column, and changing any column while another table's foreign key references the table or it has a trigger.
- In the SQL editor a JSON `null` and a missing value both show as NULL; in a table tab they are told apart.
- Warnings of the DuckDB 2 tool (such as "OFFSET is applied to a query whose row order is not guaranteed") are not shown.
- Timestamps with time zone are printed in UTC whatever the machine's zone.
