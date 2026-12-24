---
title: BigQuery
description: What manydb supports on Google BigQuery over its REST API, and how to authenticate.
weight: 106
---

BigQuery (`driver = "bigquery"`) is reached over its **REST API**, with no Google client libraries in the binary. **Database** is the project id; datasets are the schemas.

```toml
[[connection]]
name = "events"
driver = "bigquery"
database = "my-project"
options = { dataset = "analytics", location = "EU", credentials = "~/keys/reader.json" }
```

As a URL: `bigquery:///my-project?dataset=analytics`.

Authentication, first match wins:

1. the password field as a ready access token (`password_cmd = "gcloud auth print-access-token"` gives a fresh one per connect);
2. `options.credentials`, else `$GOOGLE_APPLICATION_CREDENTIALS`: a service-account key or a user credentials file;
3. the file `gcloud auth application-default login` writes;
4. nothing, when **Host** names an emulator or private endpoint (`host = "localhost:9050"`).

## What works

- Datasets, tables, views and materialized views; columns with nested types, primary and foreign keys (informational in BigQuery).
- Browsing with filters and paging; row counts from the table's metadata (no query cost); long jobs are polled and cancelled on the server when you cancel.
- Editing rows: values are bound with the column's type (`INT64`, `NUMERIC`, `DATE`, ...), read from the table's schema.
- The structure editor (add, rename, drop columns; change type; drop NOT NULL; set and drop defaults; rename table); clone with `COPY` / `LIKE`; create and drop datasets.

## Scripts

Statements end at `;`. These stay together and are sent as one script, so that no part of them runs on its own:

- a block: `BEGIN … END`, `IF`, `CASE`, `LOOP`, `WHILE`, `REPEAT` and `FOR`, up to its own `END`, with or without a label;
- a `CREATE PROCEDURE` with its body;
- a `DECLARE` and everything after it, because a variable lives as long as its script;
- everything from a block with a `RETURN` or `RAISE` to the end of the text, because it can end the script.

**Run the statement under the cursor** runs the whole script the cursor is in, and safe mode treats it as a write. On a connection with [masked columns](../../safety/audit-and-masking/), every column of a script's result is masked when the script names a masked column. `BEGIN` alone and `BEGIN TRANSACTION` start a transaction.

## Details and limits

- **Tested against a simulated API and the open-source emulator**, not a Google project. Check a statement in Preview before sending it.
- **No transactions.** A batch is applied statement by statement; when one fails the error says how many were already applied.
- Queries cost money: every statement in the editor is a query job. Browsing a table is a `SELECT` with a `LIMIT`, which BigQuery still bills for the columns read.
- A filter value is typed text. When BigQuery refuses to compare it with a numeric column, manydb retries once with number-looking values sent as numbers.
- `ARRAY` and `STRUCT` cells are shown as JSON, and are edited as that JSON. A new row and an [import](../../import-export/import/) take the same JSON.
- A row of a table without a primary key is found by all of its values; `ARRAY`, `STRUCT`, `JSON` and `GEOGRAPHY` are compared through their text. Before an edited or deleted row is sent, manydb counts the rows with that key or those values, which is one more query that BigQuery bills. When none is left or there are several, nothing is sent: change equal rows with a statement in the SQL editor.
- An [export](../../import-export/export/) reads a table with one query. A JSON file holds `ARRAY`, `STRUCT` and `JSON` values as nested JSON, a SQL file as literals of their type.
- **Any column** and Search in database leave out `BYTES`, `ARRAY`, `STRUCT`, `GEOGRAPHY` and `JSON` columns.
- No indexes, triggers, process list or user management; an existing column cannot be made REQUIRED.
