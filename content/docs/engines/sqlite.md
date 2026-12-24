---
title: SQLite
description: What manydb supports on SQLite, a database in one local file opened without a server.
weight: 101
---

SQLite (`driver = "sqlite"`) opens a local file with a pure-Go driver, so it works in every release binary. The connection has one field that matters: **Database**, the path of the file (`~` expands; a relative path is relative to where manydb was started). There is no host, login or SSH tunnel.

```toml
[[connection]]
name = "notes"
driver = "sqlite"
database = "~/data/notes.db"
```

As a URL: `sqlite:///absolute/path.db` or `sqlite://relative/path.db`. A file that is there also opens by its path alone: `manydb ./notes.db`.

## What works

- Tables and views in the sidebar; columns, indexes (partial ones with their condition), foreign keys and triggers; the DDL view shows the statements SQLite itself keeps.
- Browsing, filters, sorting, paging; editing rows as pending changes, committed in one transaction.
- The structure editor can add, rename and drop columns, add and drop indexes, and rename the table.
- `EXPLAIN QUERY PLAN` as a tree, and a pinned connection for `BEGIN ... COMMIT` in the editor.
- A `CREATE TRIGGER ... BEGIN ...; END` statement is kept whole by the statement splitter.
- `read_only = true` opens the file itself read-only, not only the statement check.

## Details and limits

- Foreign keys are enforced (`PRAGMA foreign_keys = 1` on every connection) and a busy database is waited on for five seconds.
- `ATTACH` and `PRAGMA` count for the connection they ran on, which other tabs use too: pin the tab for them (see [Known limits](../../reference/known-limits/)).
- A file that does not exist is created when its folder exists; a missing folder is an error, and a read-only connection never creates a file.
- SQLite cannot change the type, NULL-ability or default of an existing column, nor add or drop a primary key or foreign key after `CREATE TABLE`. The structure editor says so instead of sending a statement that fails.
- `TRUNCATE` is `DELETE FROM`, and there is no `DEFAULT` keyword in `VALUES`: a cell set to its default is left out of the `INSERT`.
- A table tab shows `DATE`, `DATETIME` and `TIMESTAMP` columns as the text the table holds. Editor results and exports show a date SQLite understands in one form, `2024-01-02 03:04:05`. An offset stays (`2024-01-02 03:04:05+05:30`), and a `DATE` without a time of day stays a plain date.
- `true` and `false` typed into a `BOOLEAN` cell are stored as `1` and `0`. A filter on such a column finds `1` with `true` and `0` with `false`, and also the words where they are stored as text.
- `:memory:` works, on a single connection, and is gone when the connection closes.
