---
title: Audit log and column masking
description: Logging every statement that reaches a server, and hiding sensitive columns on a connection, in the terminal, the browser and for agents.
weight: 15
---

Two per-installation protections sit between both front ends (and the MCP server) and the drivers, so they hold the same way wherever a connection is used.

## Audit log

```toml
[security]
audit = true
audit_file = ""     # default: audit.log in the data folder (~/.local/share/manydb)
```

With `audit = true`, every statement that reaches a server is appended to the log as one JSON line: the time, the front end (`tui`, `web`, `mcp`, `schedule`, `notebook`), the operating-system user, the connection, the database, the action (`exec`, `apply`, `kill`, or `fetch` for a later page of an open result), the statement, whether it worked, the error, the duration and the row count. Changes made through the grid are logged in their display form, so a password the planner hides stays hidden.

- **A write that cannot be logged is not run.** If the log cannot be written, statements that change data are refused with the reason.
- The `bootstrap` statements of a connection are logged once, when it opens. When the log cannot be written, a connection that has some is refused before they run.
- A commit the server did not confirm has `ok: false` and `unknown: true` (`UNKNOWN` in the shell output): it may or may not have been saved.
- The file is created with mode 0600, rotated to `audit.log.1` at 64 MB, and statements and errors longer than 64 KB are cut.
- `audit` and `audit_file` can be changed in the file or in the terminal's settings, not from the browser.
- Read it with **Open anything → Audit log** (this connection, or all with `a` / the checkbox; {{< key "/" >}} in the terminal or the search field in the web keeps the entries with a text in the statement, user, connection or error). It shows a page of the newest entries, up to 2,000 and fewer when their statements are long (1 MB of text in all); **Load older** ({{< key "o" >}} in the terminal) adds the page before it. Or read it from a shell:

```sh
manydb -audit                         # the newest 200 entries, oldest first
manydb -audit -audit-filter prod      # entries mentioning "prod"
manydb -audit -audit-last 0           # all of them
```

Details and limits: the log records what manydb sent, on this machine. It is a file the same user can edit, so it is a record for review, not tamper-proof evidence. Catalog browsing (listing tables, reading rows of a table tab) is not logged; statements are.

## Column masking

```toml
[[connection]]
name = "prod"
# ...
mask = ["email", "users.api_token", "hr.staff.salary", "*.secret_*"]
```

Each entry is `column`, `table.column` or `schema.table.column`; every part is a name or a pattern with `*` and `?`, matched without regard to case. The connection form has the same field (**Mask columns**, comma separated).

A masked value reads as `••••••` in the grid, in query results, in exports, in notebook reports and in what an agent receives over MCP. NULL stays NULL.

- In the result of a free statement the table is often not knowable, so a column is masked **by its name alone**, whatever table a rule names. Hiding too much is the safe side.
- Masks follow a column through the statement: under an alias (`SELECT email AS e`), in an expression or a function (`substr(email, 1, 3)`, `max(email)`), and out of a subquery, a `WITH`, a `UNION`, `RETURNING` or the `OUTPUT` of SQL Server.
- They also follow the new names of `* REPLACE`, `* RENAME` and `WITH t(a, b)`, a list of `VALUES`, DuckDB's `FROM t SELECT …`, and an expression without a name in a subquery.
- A column is hidden, and the message names it, when the statement does not say which column of a table it is: `FROM customers t(a, b)`, `min(COLUMNS(*))`, `* APPLY(f)`, DuckDB's `#2`, Snowflake's `$2`, and every column of a `UNION` whose second or later part is `SELECT *`. Name the columns to see the others.
- On DuckDB, `PIVOT` and `UNPIVOT` turn values into columns and back. When such a statement names a masked column, or takes columns by pattern (`COLUMNS(…)`, `ON *`), the whole result is hidden, for `PIVOT` with the names of its columns. `SUMMARIZE` hides the statistics of a masked column.
- On SQL Server, Oracle, Snowflake and BigQuery, the whole result of a statement with `PIVOT (…)` or `UNPIVOT (…)` after `FROM` is hidden when the statement names a masked column, or when the `PIVOT` uses a column whose new name (`WITH t(a, b)`) may stand for one.
- On SQL Server, `FOR JSON` and `FOR XML` turn rows into one text. The whole result is hidden when such a statement names a masked column or selects `*`, in a subquery too. Name the columns to see the others.
- On MongoDB they follow a field through `distinct`, a projection and the stages of an aggregation (`{$group: {_id: "$email"}}`, `{$project: {x: "$email"}}`), and the result says which fields were hidden for that. What manydb cannot follow is hidden too, even when no masked field is in it: the whole result of a script (a variable, a function such as `map(d => d.name)`, the output of `print`), of a stage or of a command that manydb does not know, and a field made with an unknown operator, with `$function`, or with `$objectToArray` or `$toString` of a field other than `_id`. The statement still runs. A chain of methods such as `db.customers.find({…}).sort({…}).toArray()[0].name` is no script.
- On Redis the column of a rule is the field of a hash or of a stream entry, and the table is the key (`user:*.email`). The value is hidden in the grid and in the reply of `HGET`, `HMGET`, `HGETALL`, `HSCAN`, `HRANDFIELD … WITHVALUES`, `SORT … GET key->field`, `XRANGE` and the other commands that name the field. A reply that does not is hidden as a whole, even when no masked field is in it: `HVALS`, `DUMP`, `GETRANGE`, a script (`EVAL`, `FCALL`), a path in `JSON.GET`, and a command that manydb does not know. The command still runs. The script that creates a key again is refused when it would hold a masked value, and so is giving a masked field another name.
- In a document (MongoDB, DynamoDB, Elasticsearch, JSON text in a Redis value) a rule also hides the fields inside an object or a list, in the grid as well as in the Json and Tree views. A cell with a hidden value inside cannot be saved or copied to a new row until every placeholder is replaced.
- A row identified only by a masked value cannot be edited (its `WHERE` would compare with the placeholder), and the placeholder itself is never written back. A masked column can still be given a new value.
- [Data diff](../../tools/data-diff/#masked-columns) does not compare or copy masked values, and names the columns it left out.
- What a statement prints (`PRINT`, `RAISE NOTICE`, `DBMS_OUTPUT`) is not shown when the statement reads a masked column or `*`: the message says which. The text of an error is hidden then too, with its number left, because servers quote values in it (`Conversion failed when converting the varchar value '…'`). An error about the statement itself, such as a wrong column name or a syntax error, is still shown. This covers the SQL engines other than Cassandra, DynamoDB and InfluxDB. A procedure, a function or a view is not looked into.
- The process list hides statement text on a connection with masks: a running statement can carry the values.
- A mask entry that could never match (four parts, a broken pattern) is an error when the connection is loaded.

Details and limits: masking is a guard against showing, exporting or handing an agent values by accident. It is **not access control**: a filter can probe a value, and a value that leaves the statement another way is not followed (a whole row turned into one value such as `row_to_json(u)`, or a view, a procedure or a copy of the data that has the column under another name). Revoke the column in the database for that.
