---
title: Oracle
description: What manydb supports on Oracle Database 12c and later.
weight: 104
---

Oracle (`driver = "oracle"`, default port 1521) uses a pure-Go driver: no Oracle client is needed. **Database** is the service name; set `options = { sid = "XE" }` to connect by SID instead.

```toml
[[connection]]
name = "hr"
driver = "oracle"
host = "ora.example.com"
user = "hr"
password_cmd = "pass show hr"
database = "FREEPDB1"
```

As a URL: `oracle://user:password@host:1521/SERVICE`.

## What works

- Schemas (users), tables, views, materialized views, procedures, functions, sequences, packages, triggers and types; columns with identity and virtual columns, indexes, triggers, foreign keys; DDL from `DBMS_METADATA`.
- Browsing with `OFFSET ... FETCH` paging (`ROWID` settles the order of a table without a key), filters, row estimates from the statistics.
- Editing rows in one transaction; the structure editor (add, rename, drop and `MODIFY` columns, primary key, indexes, foreign keys, rename table).
- Packages, triggers and types open as their source, a package or type with its body after it, each ending in the `/` that runs it. They are not edited, renamed or dropped from the sidebar: copy the source into the SQL editor, or write the `DROP` there.
- PL/SQL: an anonymous block or a `CREATE PROCEDURE / FUNCTION / TRIGGER / PACKAGE` or a query that starts with `WITH FUNCTION` runs to a line holding only `/`, and `q'[...]'` literals are understood by the statement splitter and the safe-mode check.

## Details and limits

- Needs 12c or later (row limiting and the identity columns of the catalog).
- Names are case-sensitive once quoted, and manydb quotes them: a table created as `orders` is `ORDERS`.
- Dates and timestamps are read and written as ISO text, so a typed `2026-01-31 12:00:00` is stored as that. Edits, filters, imports and SQL exports spell the format out (`TO_DATE('...', 'YYYY-MM-DD HH24:MI:SS')`), so an `ALTER SESSION SET NLS_...` that you run changes only what your own statements read and write. A `TIMESTAMP WITH TIME ZONE` is shown with its offset, a `WITH LOCAL TIME ZONE` in the session's time zone, the one a typed value is read in.
- A `CHAR` or `NCHAR` is filled up with blanks when it is stored. In a filter those blanks do not count: `=`, `<>`, `<`, `IN`, `BETWEEN` and the like, and **Has suffix**, find `ab` in a `CHAR(5)` by `ab`, as `WHERE c = 'ab'` does in the SQL editor. `LIKE` takes the pattern as you type it, blanks included. In a `VARCHAR2` trailing blanks count.
- `XMLTYPE` columns are read as text. In a statement that Oracle takes in no subquery (`FOR UPDATE`, `NEXTVAL`) the driver cannot read a row whose `XMLTYPE` is NULL: select the column as `XMLSERIALIZE(CONTENT col AS CLOB)`.
- A `JSON` value, or a `CLOB` or `BLOB` with an `IS JSON` check, is read whole. The driver alone stops after 32 KB, so manydb asks Oracle for the column types of a `SELECT` first, which does not run it, and then sends it once, as a subquery whose columns are converted. A `BLOB` of JSON is shown as text when the result keeps the column's name, and as binary under another one. This costs a round trip or two per query. Where Oracle takes no subquery (`FOR UPDATE`, `NEXTVAL`), the statement is sent as you wrote it, and a longer value ends the statement with an error that says how to select it: `JSON_SERIALIZE(col RETURNING CLOB)`.
- A `VARRAY` or nested table of plain values is shown as a JSON list, and an object type with plain attributes as a JSON record (Oracle 19c and later). Any other type shows its name: `HR.ROUTE (not shown)`. These columns cannot be edited in the grid, and a SQL export refuses their values: leave the column out. A `VECTOR` is shown as its text and can be edited, filtered and exported. The SQL editor shows all of these as the grid does, except in a `FOR UPDATE` or `NEXTVAL` statement: that is refused before it runs, with an error that says how to select the column.
- An `INVISIBLE` column is in the structure, marked as that, and not in the grid, as with `SELECT *`. An export, of one table or of several, leaves it out unless you turn **Include INVISIBLE columns** on; a SQL file without them names them in its first line. The `CREATE TABLE` keeps them invisible. A duplicated row takes the value along. The rows of a table that has one and no primary key cannot be edited in the grid.
- A SQL literal holds 4,000 bytes in Oracle. In a SQL export, a row with a longer `CLOB`, `NCLOB`, `JSON` or `XMLTYPE` value, or a `BLOB` over 2,000 bytes, is a PL/SQL block that ends with a line holding only `/`. The import reads it, and so does SQL*Plus. A value of many megabytes makes a block that the server needs a lot of memory for: export such a table as CSV or JSON.
- In a table without a primary key, `CLOB`, `BLOB`, `JSON` and `XMLTYPE` values help to find the row you edit too, and `=`, `<>` and `IN` work on them in the filter bar. **Contains** and the other text searches look through the whole value, whatever its size. An empty `CLOB` or `BLOB` is shown as NULL, so a row that differs from another only in that is changed together with it.
- A default that is also used for NULL is shown as `ON NULL 7`. Change it to `ON NULL 8` to keep that; with `8` alone the column stays NOT NULL and refuses a NULL.
- An `ANYDATA` value is shown as its type (`ANYDATA SYS.NUMBER`), and a SQL export refuses it: leave the column out. A `BFILE` is shown and exported as `BFILENAME('dir', 'file')`.
- DDL commits whatever came before it, so a batch holding DDL is applied statement by statement and the error says what stayed applied. A key or an index that a structure change replaces is put back when Oracle refuses the new one.
- Every statement commits by itself, as on the other engines. For a transaction pin the connection to the tab: a `BEGIN`, `COMMIT` or `ROLLBACK` that stands alone opens or ends one there, and any other text is sent as it is written. Without a pinned connection `SELECT ... FOR UPDATE` gives its locks back with the result.
- A cancelled statement that the server does not answer within five seconds (one that waits for a lock, behind a proxy or a forwarded port) ends with its connection, and the server takes it back. Inside a transaction that you opened manydb waits for the statement instead, because closing the connection would lose the earlier changes: closing the tab ends both.
- What a statement prints with `DBMS_OUTPUT` is in its result's message, below the row count; a query's message holds what its functions print. The message of a block that fails ends with what it printed before the error. This costs one more round trip per statement. About 131,000 characters are shown, and the lines after that are counted. What a browsed view or a saved edit prints is not shown. On a pinned connection outside a transaction, a statement that leaves locks open (`SELECT ... FOR UPDATE`) keeps what is printed until the next statement that commits, and it shows there. An account without the right to run `DBMS_OUTPUT` gets no output and no error.
- A routine that does not compile is stored all the same: the message lists the compilation errors.
- There is no `INSERT ... DEFAULT VALUES`: a new row needs at least one value. An empty string is NULL, as always in Oracle.
- No plan view, process list or user management yet; a schema is a user (`CREATE USER`), so there is no create/drop schema.
- A whole number is shown as a number; a `NUMBER` with decimals or too many digits for 64 bits is shown as exact text.
- A write you run in the editor is sent in a transaction of its own and committed when it has answered, so a cancelled one is rolled back. The server may take a moment to notice the cancel, for example in `DBMS_SESSION.SLEEP`.
