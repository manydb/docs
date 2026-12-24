---
title: HTTP API
description: "The JSON and event-stream API behind the web UI, for scripts that talk to a running manydb --frontend server: authentication, sessions, every endpoint, errors and a curl example."
weight: 50
---

`manydb --frontend` serves a JSON API under `/api/` next to the web app. The browser app is its only first-party client, and everything the app does goes through it, including safe mode.

{{< callout type="warning" >}}
**This API is internal and may change.** It exists to serve the web app that ships in the same binary, and the two are versioned together. There is no stability promise: endpoints, field names and status codes can change in any release. If you script against it, pin the manydb version, and check `GET /api/meta` (`version`) first. For a stable integration use the MCP server (`manydb --mcp`), which is designed for it.
{{< /callout >}}

## Conventions

| | |
|---|---|
| Base | `http://127.0.0.1:7788/api` (or your `--listen` address; `https://` with TLS). |
| Bodies | JSON, sent with `Content-Type: application/json`. Any other type on a request that has a body is `415` (`Content-Type must be application/json`). A JSON body is limited to 32 MB; uploads go through multipart instead (limit 512 MB). |
| Field names | Request bodies use the Go field names (`Name`, `Ref`, `Filters`, `Limit`). Go's decoder ignores case, so `name` and `Name` both work. Responses are a mix: session info and results use camelCase (`resultId`, `durationMs`); database objects keep the Go names (`Schema`, `Name`, `Kind`). Cells are strings; SQL `NULL` is JSON `null`. |
| Success | `200` with the JSON result, or `{"ok": true}` when there is nothing to return. |
| Caching | Every response has `Cache-Control: no-store`. |
| Compression | A JSON answer of 1 KB or more is sent with `Content-Encoding: gzip` to a client that sends `Accept-Encoding: gzip` from another machine or through a proxy (`X-Forwarded-For`, `Forwarded` or `Via`). A client on the same machine gets it as it is, and so do event streams and downloads. There is no setting for this: a client that does not send `gzip` in `Accept-Encoding` gets every answer as it is (see [Behind a reverse proxy](../serving/#behind-a-reverse-proxy) for when you may want that). |
| Unknown paths | `404 {"error": "no such endpoint"}`. |

### Authentication

By default the server asks for nothing: any program on the machine can call the API. Started with `--secure`, `--token` or `MANYDB_TOKEN`, it needs the access token on every request except `POST /api/login` and `POST /api/logout`:

```
Authorization: Bearer <token>
```

With `--secure` the token is the one printed at start. With `[web] password` set `POST /api/login` with `{"Password": "…"}`; the answer sets an `HttpOnly` cookie, `manydb_session`, that is valid for 12 hours and works in place of the header. A new login ends the earlier one.

| Status | Meaning |
|---|---|
| `401` | `{"error": "unauthorized", "login": false}`: no or wrong token, or no login. `login` is true when a password sign-in exists. |
| `403` | `origin not allowed`: the `Origin` header did not match (see [Behind a reverse proxy](../serving/#behind-a-reverse-proxy)), or the request is `Sec-Fetch-Site: cross-site`. A script that sends no `Origin` header is not affected. |

### Naming the database

A session has one current database, and another client of the same session can switch it. A request on a session can say which one it means:

| Header | Meaning |
|---|---|
| `X-Manydb-Database` | The database, percent-encoded. |
| `X-Manydb-Schema` | The current schema, percent-encoded. |

When the session is on another one, nothing runs and the answer is `409` with `moved` (`database` or `schema`), `database` and `schema`: where the session is now. A request without the headers is not checked. The browser app sends them.

### Errors

An error is a JSON object with a message, and sometimes extra fields the client acts on:

```json
{"error": "no such session (it was closed or the server restarted)"}
```

| Status | Used for | Extra fields |
|---|---|---|
| `400` | A bad request, or the database refused it. The text is the reason. | `partial` on `/apply`: true when part of a change may have run (no transactions, DDL on an engine that commits it by itself, or a tab's own connection on MySQL). `unknown` on `/apply`: true when the commit was sent and no answer came (the connection broke or the time ran out), so the change may or may not be saved. With both false nothing was saved. `saved` on `/apply`: the places, from 0, of the changes that are saved, out of `changes`, when an engine that takes nothing back failed part of the way. `stale` on `/plan` and `/apply`: the change that was refused because someone else had changed its row: `change` is its place, from 1, `columns` the changed columns and `message` the sentence for the user. `cancelled` on `/apply`: true when `/apply/cancel` stopped it. `pinned` and `inTx` on `/apply` when the edits ran on a query tab's connection: its state after the error. |
| `403` | The connection is read only and the statement writes. | |
| `404` | No such session, job or endpoint. | |
| `409` | A safe mode gate; a name that exists; a stale version. | `gate` `{confirm, password}`, `level`, `statements` for safe mode; `exists` for a saved name; `stamp` for the connection list. |
| `410` | An open session whose saved connection was edited or deleted since; see [Session](#session). | `changed`, `on` |
| `415` | Wrong `Content-Type`. | |
| `422` | More input needed. | `passwordRequired` (the connection asks for its password); `params` (the statements have query parameters: send `Vars` with a value for each name; the names of `?` are `1`, `2` and so on through all the statements, and `byStatement` says which statement each belongs to). |
| `423` | A [passcode](../../safety/passcode-lock/) is set and the server is locked: `locked: enter the passcode`. Only `GET /api/meta`, `POST /api/passcode/check` and `POST /api/passcode/lock` answer until the passcode is entered. | `locked`: true |
| `500` | A server fault; the text names the crash log. | |
| `507` | The session's temporary disk budget (1 GB for import spools and kept exports) is used up. | |

**Safe mode applies to the API.** A statement that the connection's safe mode level gates is refused with `409` and `{"gate": {"confirm": true, "password": false}, "level": "Alert Mode 2", "statements": [...]}`; a pinned tab also gets `on` with the `database` and `schema` of its connection. Repeat the same request with `"Confirmed": true` (alert levels) or `"Password": "…"` (safe levels). A read-only connection refuses every write with `403`. The browser cannot skip the gate and neither can a script.

## `GET /api/meta`

The first call the app makes. It returns what the pages need to draw themselves:

| Key | Holds |
|---|---|
| `version` | The manydb version. |
| `drivers`, `sslModes`, `safeModes`, `fileBased` | Engines, SSL modes, safe mode names (`silent`, `alert1`, `alert2`, `safe1`, `safe2`), engines whose connection is a file. |
| `operators` | Filter operators per dialect (`postgres`, `mysql`, `clickhouse`, `redis`, `mongo`, `sqlite`, `duckdb`, `cql`, `partiql`). |
| `keymap` | `{prefix, bindings: [{Action, Key, Context, NoPrefix, Desc}]}`: the resolved keymap, your overrides and plugin shortcuts included. |
| `menus` | The context menus (`welcome`, `tab`, `grid`, `sidebar_object` …), shared with the terminal. |
| `config` | The `general`, `editor`, `table`, `sidebar` and `csv` sections, each key in Go and in camelCase spelling. |
| `web` | `fontSize`, `lineHeight`, `notifications`, `autoHideScrollbars`, `toolbar`. |
| `theme`, `themes` | The resolved palette (`{Name, Colors}`) and installed theme names. |
| `security` | `{passcode: bool, lockAfterMins}`; never the hash. |
| `login` | Whether a sign-in password is set. |
| `rowLimit`, `query_timeout_secs` | `[general] row_limit` and `query_timeout_secs`. |
| `tags`, `export`, `queriesDir`, `mcp`, `ai`, `passwordCmdPresets`, `pluginConflicts`, `configWarnings`, `csvWarning` | Tag colours, the export file-name pattern, the saved-queries folder, the MCP listener and the assistant provider, the password-command presets, plugin shortcuts that were skipped for a clash, numbers of `config.toml` that were out of range and what is used instead, a CSV settings warning. |

## Sessions

Nearly everything works on a **session**: `POST /api/sessions` opens one, and the returned `id` goes in the path of the rest (`/api/sessions/{id}/…`). Sessions are server-side connection pools; they close on `DELETE`, after an hour with no requests, or when the server stops. There are at most 32.

```sh
curl -s -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -d '{"Name": "Shop (Postgres)"}' $BASE/api/sessions
```

```json
{"id": "78b27992b82e537e", "name": "Shop (Postgres)", "driver": "postgres", "serverInfo": "PostgreSQL 16.15",
 "database": "shop", "schema": "public", "level": "silent", "levelLabel": "Silent Mode", "rowLimit": 300,
 "color": "#7aa2f7", "tag": "development", "readOnly": false, "host": "127.0.0.1", "port": 5432,
 "caps": {"Schemas": true, "Transactions": true, "Dialect": "postgres", "Editor": "sql", "...": "..."}}
```

`Name` is a saved connection; `Password` is needed for a connection whose password is `ask` (otherwise `422 passwordRequired`). `caps` says what the engine supports (schemas, indexes, transactions, process list, users, document model …) and is what the app uses to hide features. `refused` lists the actions that this connection has no use for, each with the sentence to say instead. `place` is a mark of the server, account or file the connection leads to, tunnel included: two sessions with the same mark reach the same one.

### Reading data

```sh
curl -s -H "Authorization: Bearer $TOKEN" "$BASE/api/sessions/$SID/objects?schema=public"
# [{"Schema":"public","Name":"audit_log","Kind":"table","Detail":""}, {"Schema":"public","Name":"customers","Kind":"table","Detail":"24 kB"}, …]

curl -s -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -d '{"Ref": {"Schema": "public", "Name": "orders", "Kind": "table"}, "Limit": 2}' \
  $BASE/api/sessions/$SID/rows
```

```json
{"resultId": "d153b10853e5", "columns": [{"name": "id", "type": "int4", "pk": true}, {"name": "customer_id", "type": "int4"}],
 "cells": [["1", "8", "paid"], ["2", "15", "shipped"]], "affected": 2, "hasRows": true, "durationMs": 1, "truncated": false, "editable": true}
```

`Limit` is clamped to `[general] row_limit` (a missing or zero limit means the row limit, never "everything"); `truncated` is true when that clamp cut the result. `editable` and `resultId` appear for plain tables with a primary key on a connection that is not read only; the id refers to a copy of the rows kept on the server (at most 50 per session, and at most 256 MB together, where one under 1 MB is never dropped for its size; the oldest go first) that edits are planned against.

## All endpoints

Methods and paths exactly as the server registers them. `{id}` is a session id.

### Global

| Endpoint | What it does |
|---|---|
| `POST /api/login` | Trade the `[web] password` for the session cookie. `404` when no password is set; five wrong tries from one address in ten minutes lock sign-in from there for 60 s. |
| `POST /api/logout` | End the login of this browser and clear its cookie. |
| `GET /api/meta` | The configuration and keymap the app starts from (above). |
| `GET /api/connections` | The saved connections, each with `lastConnected`. The `ETag` header is the version of the connection files. |
| `PUT /api/connections` | Replace the whole list, as the terminal's editor saves it. `If-Match` with the `ETag` makes a stale write fail with `409`. `password_cmd` and `bootstrap` can only be changed by editing the file. |
| `POST /api/connections/test` | Open a connection from a body (not saved) and ping it with a 10 s limit; returns `serverInfo`. When it cannot be opened, here and in `POST /api/sessions`, the `400` has `advice` next to `error`: one sentence about what to check, left out when there is none. |
| `POST /api/connections/parse` | Turn a connection URL (`{"URL": …}`) into a connection object. |
| `POST /api/connections/format` | The reverse: a connection object into a URL (including the password). |
| `POST /api/connections/export` | Download `connections.wtdb`; optional `Passphrase`, `Passwords` (needs a passphrase), `Group`. There is no `GET` form, so a passphrase never lands in an access log. |
| `POST /api/connections/import` | Add the connections of an exported file (`Content` text or `ContentBase64`, `Passphrase`). A connection whose name is taken is added as `<name> (imported)`; commands and keys in the file are dropped. Answers `added` (the names as saved), `renamed` (`old → new`), `dropped`. |
| `POST /api/sessions` | Open a session. |
| `POST /api/passcode/check` | Check the lock-screen passcode (`{"Passcode": …}`) → `{ok}` and, when it is right, unlock the server for every client; after three misses from one address every try waits a second. |
| `POST /api/passcode/lock` | Lock the server again, for every client. |
| `POST /api/reveal` | Open a file's folder in the server's file manager; only for a loopback request (else `403`). |

### Settings, plugins, MCP

| Endpoint | What it does |
|---|---|
| `GET /api/settings` | The resolved config as TOML with every secret blanked; read only. |
| `GET /api/settings/schema` | Every editable setting with its current value, type, choices and documentation, plus the config path. |
| `GET /api/theme?name=` | One theme as the page applies it (`Name` dark / light / auto, `Colors`), for the live preview in settings; nothing is saved. 404 for an unknown name. |
| `PUT /api/settings` | Save `{"Values": {"section.key": "text"}}` to `config.toml` after validation; comments in the file are not kept (a `warning` says so). `restartKeys` in the answer lists the saved settings that the server reads only at its next start, and `restart` says whether there are any. Settings that name files (`web.tls_cert`, `theme.file`, …) are refused. |
| `PUT /api/settings/keys` | Save `{"Keys": {"commit": ["x"]}}` to `[keys]`; a conflict is `409` with the message. |
| `GET /api/plugins` | The installed plugins. |
| `POST /api/sessions/{id}/plugins/run` | Run a plugin by `Name` with its context; returns its text and effects. The command comes from the plugin file, never from the request. |
| `GET /api/mcp/log` | The MCP activity log (`?format=csv` downloads it). |
| `GET /api/mcp/clients` | MCP clients seen in the last ten minutes. |
| `GET /api/mcp/approvals` | Statements an MCP client is waiting to run. |
| `POST /api/mcp/approvals/{id}` | Answer one: `{"Approve": true}`. |
| `GET /api/schedules` | The [scheduled queries](../../automation/schedules-and-notebooks/) with their state and latest runs. `?alerts=1` also hands over the alerts not shown yet, once. |
| `POST /api/schedules/run`, `POST /api/schedules/test` | Run a schedule now (`Name`); send a test alert to everything its alerts go to. |
| `GET /api/audit` | The newest [audit log](../../safety/audit-and-masking/) entries, oldest first: `?connection=`, `?filter=` (text in the connection, statement, user or error), `?limit=` (500, at most 5000). An answer holds fewer entries when their statements are long (1 MB of text in all, always at least one entry). `older` in the answer, passed as `?before=`, gives the entries before these; it is empty at the start of the log, and refused (400) once the log was rotated. `enabled` is false when auditing is off. |
| `GET /api/assistant/models` | The models the configured AI provider lists. |

### Session

| Endpoint | What it does |
|---|---|
| `GET /api/sessions/{id}` | The session info above. `410` with `changed` (`edited` or `deleted`) and `on` (the place it is still on) when the saved connection does not lead there any more; a page that shows the session already adds `?open=1` and is answered. |
| `DELETE /api/sessions/{id}` | Close the session and its pins and jobs. |
| `POST /api/sessions/{id}/safe-mode` | Set the level (`Level`: `silent`, `alert1`, `alert2`, `safe1`, `safe2`); also saves it in `connections.toml`. Leaving a safe level needs `Password` (or `Confirmed` when no password is stored). |
| `POST /api/sessions/{id}/color` | Set the connection's colour (`Color`, `#rgb` or `#rrggbb`, empty for none); saved to `connections.toml`. |
| `POST /api/sessions/{id}/ping` | Check the connection is alive (10 s limit). |
| `GET /api/sessions/{id}/databases` | The databases and the current one. |
| `POST /api/sessions/{id}/database` | Switch database (`Name`); clears the session's caches. `409` while an import, a restore or a write of the browser app is still running on the current one. |
| `GET /api/sessions/{id}/schemas` | The schemas and the current one. |
| `POST /api/sessions/{id}/schema` | Switch the current schema (`Name`). |
| `GET /api/sessions/{id}/objects` | The objects of a schema (`?schema=`): tables, views, functions, sequences and so on. On Redis at most 10,000 keys (`caps.ObjectLimit` of the session). |
| `GET /api/sessions/{id}/objects/total` | How many objects there are, for an engine with an `ObjectLimit`: `{"total": 500006}`. `400` on the others, which list everything. |
| `GET /api/sessions/{id}/objects/find` | Search every object by name on such an engine (`?text=&limit=`, at most 1000): `Objects`, `More` (stopped at the limit) and `Partial` (stopped before every name was looked at). Text with a `*` is a pattern for the whole name. Closing the request stops the search. |
| `GET /api/sessions/{id}/object/{what}` | Metadata of one object (`?schema=&name=&kind=`); `{what}` is `columns`, `indexes`, `triggers`, `fks`, `ddl`, `definition` (the DDL as a script that replaces the object), `trigger` (the script that replaces the trigger `?trigger=`, or creates one without it) or `script` (with `?script=`). |
| `GET /api/sessions/{id}/datatypes` | The column types the engine offers. |
| `GET /api/sessions/{id}/diagram` | The ER diagram data of a schema (`?schema=`): tables, columns, foreign keys and cluster numbers. |
| `GET /api/sessions/{id}/processes`, `POST …/processes/kill` | The server's process list; kill one (`ID`), gated like a write. A process with `ends` runs nothing but may hold a transaction open: send `Ends: true` to end its session. `ends`, or `note` for another process, is the text that says what the kill does. `idle` marks one that runs no statement. |
| `GET /api/sessions/{id}/users`, `POST …/users/plan` | Database users and their grants; plan a change (the statements go through `/apply`). |

### Rows, queries and edits

| Endpoint | What it does |
|---|---|
| `POST /api/sessions/{id}/rows` | One page of a table: `Ref`, `Filters`, `Sort`, `Columns`, `Limit`, `Offset`. `unordered` in the answer is a text for the user: nothing puts the pages in a fixed order. `pageSort` is one too: the page is in the asked order only by itself. `next` and `prev` are there when the rows are in the order of a primary key: send one back as `At`, with the `Offset` that page would have, and the server finds the page by the key instead of reading all rows before it. Send the same `At` and `Offset` to get the same page again, also when rows were added or deleted before it. `walked` then has `offset`, the number of rows before the page, and `more`, whether rows follow it. Without `At` the page is the one at `Offset`. On a document store `docs` in the answer has each row as the whole document, as JSON text. `LeaveLargeDocs: true` leaves out more than 1 MB of them, and the answer has `docsLeft: true`; `OnlyDocs: true` answers the documents of the page and nothing else. With `CutCells: true` a binary value over 8 KB comes as its first 1 KB and its size (`\x89504e47… (261120 bytes)`), never in a key column; `cutId` is then the result that has the whole values. `/plan` refuses such a text as a value. |
| `POST /api/sessions/{id}/count` | Row count of a table with the same filters; `Estimate: true` allows the statistics estimate. Answers `{n, exact}`. |
| `POST /api/sessions/{id}/filters/sql` | The `WHERE` clause a filter set becomes. |
| `POST /api/sessions/{id}/builder/tables` | What the query builder shows about its tables: `query` (the model, whose `tables` have `schema`, `name`, `alias`, `join` and `on`) and, to add one, `add` (`Schema`, `Name`, `Kind`). Returns the `query`, the `columns` and the suggested `joins` per alias, and the `kinds`, `aggregates` and `operators` of the engine. |
| `POST /api/sessions/{id}/builder/sql` | The `SELECT` of a builder `query`: `sql`, `warnings` (a cross join), and `error` with what is still missing. Nothing runs. |
| `POST /api/sessions/{id}/exec` | Run SQL (or the engine's language): `Text`, `Current` + `Offset` for one statement, `Limit` (`0` = the row limit, negative = none), `Vars` for query parameters, `Pin`/`Tab` for a pinned connection (with a `Tab`, a cut result may stay open and carries a `cursor`), `Syntax` for Mongo, `Sensitive: true` to keep the statements out of the history, `Confirmed`/`Password` for the gate. Returns one result per statement, and the `database` and `schema` the session is on afterwards, and `objects: true` when a statement may have changed the lists of tables or columns; more than 100 statements return one summary. |
| `POST /api/sessions/{id}/exec/stream` | The same as an event stream (below). |
| `GET /api/sessions/{id}/exec/late?run=` | After you closed the request of a run that you sent with a `Run` name of your own: `{note}`, what is saved or may be, of the statement the cancel hit and of those before it, else `""`. `?tab=` asks for the last run of a `Tab` that had no `Run`. It waits for the server's answer, 10 seconds at most. |
| `POST /api/sessions/{id}/exec/page` | Rows `Offset`… of a result: `Text`, `Limit`, `Offset`, and the result's `Cursor`, `Tab` and `ResultID` (the cached copy of an editable result, which grows by the same rows), and `Sensitive` as in `/exec`. Reads on in the open cursor, and the answer is the next rows. Without one the statement runs again from the start: the answer is the whole result so far with the next rows (`replace: true`), or, with a `ResultID`, only the rows the cached copy does not have. `notice` says why a cursor was gone, and `supported: false` comes with a `reason`. |
| `POST /api/sessions/{id}/notebook` | Run editor text as a [notebook](../../automation/schedules-and-notebooks/) (`Text`, `Title`, `Format` `html` or `markdown`); answers the report as `name`, `content` and `cells`. |
| `DELETE /api/sessions/{id}/cursors/{tab}` | Close the results a query tab has open. |
| `GET /api/sessions/{id}/notices/{rid}` | The server notices (PostgreSQL `RAISE NOTICE`) of a result, by its `noticeId`. |
| `POST /api/sessions/{id}/explain` | `EXPLAIN` one statement as a tree of nodes: `Text`, `Current` + `Offset`, `Vars` and `ParamFormat` as in `/exec`; on PostgreSQL and MySQL also `suggestions` (`table`, `columns`, `sql`, `reason`). |
| `POST /api/sessions/{id}/results/{rid}/whole` | Rows of an editable query result with every column of their table (`Rows`: row numbers of the result, from 0), in the order asked for. `400` when one of them has changed on the server since. |
| `DELETE /api/sessions/{id}/results/{rid}` | Forget a cached result. |
| `POST /api/sessions/{id}/results/{rid}/cells` | Whole values of a cached result: `{cells: [[row, column], …]}` answers `cells` with one row of one value for each. |
| `POST /api/sessions/{id}/pin/{tab}`, `DELETE …/pin/{tab}` | Pin a query tab to its own connection (so `BEGIN` and temp tables carry over) or release it. At most eight pins; a pin with no statement running is dropped after ten idle minutes and a transaction in it rolls back. The next `exec` with that `Pin` then answers `400` once with `transactionLost: true`, `inTx: false` and `pinned`, and runs nothing. |
| `POST /api/sessions/{id}/plan` | Plan edits to a cached result (`ResultID`, `Updates`, `Deletes`, `Inserts`); stores the SQL and returns a `planId`, the statements and the `gate`. |
| `DELETE /api/sessions/{id}/plans/{planId}` | Give a plan back that will not be sent, so that the server does not keep it. The other previews stay: up to 20 per session and 64 MB together. |
| `POST /api/sessions/{id}/plan/admin` | Plan an administrative operation (drop, truncate, rename, create database and so on) for one or several objects. |
| `POST /api/sessions/{id}/plan/undo` | Plan the reverse of a commit in the history (`{historyId}`). The answer is a plan like the others plus `warnings`, one line for each row that is no longer as the commit left it. |
| `POST /api/sessions/{id}/plan/table` | Plan one structure edit of a table (add a foreign key, move a column). |
| `POST /api/sessions/{id}/structure/plan` | Plan a whole table definition change (`Old` null creates). `Old` is the table as you read it, with all fields: the plan is refused when the table has changed since. |
| `POST /api/sessions/{id}/apply` | Run a stored plan (`PlanID`, plus `Confirmed` or `Password` for the gate). Only SQL the server planned can run here. Edits of a result that came from `/exec` run on the connection of its `Tab` while that is pinned. |
| `POST /api/sessions/{id}/apply/cancel` | Stop the plan `/apply` is sending (`PlanID`). `409` when it is not being sent any more, and, with `partial: true`, when a part of it could stay: send it again with `Confirmed`. What became of the change is the answer of `/apply`. |
| `POST /api/sessions/{id}/tools/schema-diff`, `…/data-diff`, `…/bulk-update`, `…/fake-rows` | Plan a schema diff, a data diff, a bulk `UPDATE` or generated rows; each returns a plan for `/apply`. `GET …/tools/schema-diff` lists the saved connections a schema can be compared with (`With`). |
| `POST /api/sessions/{id}/tools/migration` | Preview the up and down scripts of a schema diff (`From`, `To`, `With`, `Drops`). Writes nothing. |
| `POST /api/sessions/{id}/tools/migration/save` | Save a preview (`ID`, `Name`, `Style` `numbered` or `timestamp`) in the migrations folder; returns both paths. |

### Import, export, backup, search and jobs

| Endpoint | What it does |
|---|---|
<<<<<<< HEAD
| `POST /api/sessions/{id}/export` | Download a table (`Mode: "table"`), the loaded page (`"page"`, with the `Limit`, `Offset` and `At` it was read with) or a read-only query (`"query"`) as `csv`, `json`, `sql`, `xlsx` or `parquet`. The file is streamed as an attachment. A query takes `Loaded`, the number of rows shown (without it the row limit applies), and `ResultID`, the result to write instead of running the statement again. `Job: true` on a table export runs it in the background instead, and `Invisible: true` adds Oracle's INVISIBLE columns to one. |
=======
| `POST /api/sessions/{id}/export` | Download a table (`Mode: "table"`), the loaded page (`"page"`) or a read-only query (`"query"`) as `csv`, `json`, `sql`, `xlsx` or `parquet`. The file is streamed as an attachment. A query takes `Loaded`, the number of rows shown (without it the row limit applies), and `ResultID`, the result to write instead of running the statement again. `Job: true` on a table export runs it in the background instead, and `Invisible: true` adds the INVISIBLE columns (Oracle, MySQL, MariaDB, SQL Server, CockroachDB) to one. The header `X-Manydb-Note`, percent-encoded, says what to know of the file, for example that a Parquet column was written as binary; a job has it as a line, and its file as the header. |
>>>>>>> origin/dev
| `POST /api/sessions/{id}/import/preview` | Parse the first rows of an upload and propose a column mapping. |
| `POST /api/sessions/{id}/import` | Start an import as a job. JSON with `Content`, or `multipart/form-data` with an `options` part and then the `file` part. An upload may take as long as it needs; one that sends nothing for two minutes is dropped. |
| `POST /api/sessions/{id}/search` | Start a search across tables as a job; `…/search/{job}/pause` and `…/search/{job}/resume` hold it between tables. |
| `GET /api/sessions/{id}/backup/options` | The flags the backup (`?restore=1` for restore) dialog may offer for this engine. |
| `POST /api/sessions/{id}/backup`, `POST …/restore` | Run the engine's dump or restore tool as a job (`Run: false` only shows the command line). Files live in the data folder's `backups/`. |
| `GET /api/sessions/{id}/jobs` | All jobs of the session, newest first. |
| `GET /api/sessions/{id}/jobs/{jid}` | One job's state: progress, hits, output lines. |
| `GET /api/sessions/{id}/jobs/{jid}/events` | The same as an event stream (below). |
| `POST /api/sessions/{id}/jobs/{jid}/cancel` | Stop a running job; it stays listed. |
| `DELETE /api/sessions/{id}/jobs/{jid}` | Dismiss a job (and delete its kept file). |
| `GET /api/sessions/{id}/jobs/{jid}/file` | Download a finished export's file once. |

### Boards, charts and the assistant

| Endpoint | What it does |
|---|---|
| `GET /api/boards`, `POST /api/boards` | List the boards; add a chart to a board (creating it, never overwriting). |
| `PUT /api/boards/{name}`, `DELETE /api/boards/{name}` | Save a whole board (a new name renames it); delete it. A shared board (`shared: true`) is read only. |
| `POST /api/boards/duplicate` | Copy a board under a new name. |
| `POST /api/sessions/{id}/boards/run` | Run a board's read-only panels. |
| `POST /api/sessions/{id}/boards/panel` | Run one panel; names the panels that refresh with it. |
| `GET /api/sessions/{id}/boards/{name}/options` | A dropdown panel's options (`?panel=`). |
| `POST /api/sessions/{id}/boards/{name}/export` | Run an exporter panel's query as an export job. |
| `POST /api/chart` | Draw a chart from cells the client already holds. |
| `GET /api/sessions/{id}/chats`, `POST …/chats` | List (`?q=` searches) and start assistant conversations. |
| `GET`, `PUT`, `DELETE /api/sessions/{id}/chats/{cid}` | Read, save or delete one. |
| `POST /api/sessions/{id}/assistant` | Send the conversation (`Messages`, optional `Model`, `Provider`) to the configured AI provider. |
| `POST /api/sessions/{id}/assistant/stream` | The same as an event stream (below). |

### Saved queries, history and shared state

The history, the console and what is under `/api/state/` for a connection take its name (`?conn=`, or `Conn` in the body). With `?session=` a request goes to the connection of that open session, also when it was renamed since. When the connection was deleted, or edited to lead somewhere else, the session has a name of its own by then, and stores nothing for the connection.

| Endpoint | What it does |
|---|---|
| `GET /api/queries` | The saved queries, each with its `etag`. |
| `GET /api/queries/{path…}` | One saved query; the `ETag` header is its version. |
| `POST /api/queries` | Save a query (`Folder`, `Name`, `SQL`, `Keywords`); an existing name is `409 {exists: true}` unless `Overwrite`. |
| `PUT /api/queries/{path…}` | Replace a query's SQL. With `If-Match: <etag>` a query that changed since you read it is `409`; the answer carries the new `ETag`. |
| `DELETE /api/queries/{path…}` | Delete a saved query file (only a `.sql` file). |
| `POST /api/queries/rename` | Rename (`From`, `Name`; the folder stays) or move (`From`, `To`: the same file name in another folder keeps the query's name); an existing target is `409`; shared queries are read only. |
| `GET /api/shared` | The shared folders with their git state (nothing is fetched). |
| `POST /api/shared/publish` | Write a copy into a shared folder (`path`, `name`, `folder`, and one of `query`, `board`, `text`); an existing file is `409 {exists: true}` unless `overwrite`. |
| `POST /api/shared/pull` | Fetch and fast-forward the folder at `path`; the answer lists the files that changed. |
| `POST /api/shared/preview`, `POST /api/shared/push` | What a push would commit, with a `token`; commit with `message` and push exactly that (`token`). |
| `GET /api/queries/export`, `POST /api/queries/import-file` | Download all queries; import a `.sql` file as a saved query. |
| `GET /api/history`, `DELETE /api/history` | A connection's history (`?conn=&q=&limit=`); delete one entry (`?id=`) or all (`?all=1`). The list leaves out `orig`, the logged rows of a commit; the export has them. |
| `GET /api/history/export`, `POST /api/history/import` | Download as CSV or JSON; import. |
| `GET /api/state/table`, `PUT /api/state/table` | A table's saved filters, sort, hidden columns and widths (`?conn=&db=&table=`). |
| `GET /api/state/shortcuts`, `POST /api/state/pin`, `POST /api/state/touch` | Pinned and recent items of a connection; toggle a pin; record a use. |
| `GET`, `PUT /api/state/groups` | Sidebar groups of a connection. |
| `GET`, `PUT /api/state/tabs` | The editor tabs saved for `auto_save_tabs` (`?conn=`). `PUT` takes `{was, tabs}`: `was` is the list this client read or saved last, so that what another client saved meanwhile is kept. A plain list replaces everything. |
| `GET`, `PUT /api/state/folds` | Folded editor statements. |
| `GET`, `PUT /api/state/recent-files`, `POST /api/files/open` | The shared recent `.sql` files; read one that is on the list (a `.sql` file up to 8 MB). |
| `GET`, `PUT /api/state/connection-sort` | The start page's sort order. |
| `GET`, `PUT /api/state/backup-options` | The backup dialog's last options. |
| `GET /api/console`, `DELETE /api/console` | The server's console log (`?conn=`); clear it. |
| `POST /api/split`, `/api/format`, `/api/params` | Split SQL into statements (UTF-16 offsets for CodeMirror); beautify or uglify it; list its query parameters (`Text`, `Current` + `Offset` as in `/exec`, `ParamFormat`, `Session`). |

## Event streams

Three endpoints answer with `text/event-stream` (Server-Sent Events). They are plain HTTP responses, but `EventSource` cannot send an `Authorization` header, so a script reads the body itself (`curl -N`, or `fetch` and a reader). A failure before the stream starts is the usual JSON error.

**`POST /api/sessions/{id}/exec/stream`** takes the same body as `/exec`, runs the same gate, and sends, per result `i` (a statement that answers with several results has several):

| Event | Data |
|---|---|
| `columns` | `{i, stmt, label, columns}` |
| `rows` | `{i, cells}`: batches of up to 100 rows. |
| `done` | `{i, stmt, label, error, affected, message, noticeId, durationMs, truncated, hasRows, docs, editable, table, resultId}` |
| `end` | `{pinned, inTx, autoPinned, database, schema, objects}`: once, after the last statement (also after a cancel). `trouble` is there when the statements ran but could not be written to the history; `/exec` and `/apply` have it too. |

The rows of a statement are fetched whole and then sent in batches, so the stream shows structure early but is not a database cursor.

**`GET /api/sessions/{id}/jobs/{jid}/events`** follows a job: `progress` (counters and hits, when they change), `line` (a new line of backup or restore output) and a final `done` (`{error, download}`). The server samples the job every 150 ms. `GET …/jobs/{jid}` gives the same state when you would rather poll.

**`POST /api/sessions/{id}/assistant/stream`** takes the same body as `/assistant` and sends `text` events (`{text}`: what arrived since the last one) and a final `done` (`{reply, blocks, error}`). `reply` is the text to keep; it replaces the pieces when the model declines part-way. With an `error` it is what arrived before the error. Abort the request to stop the answer.

## Cancelling

Closing the connection cancels a running statement: abort the HTTP request. The app's **Cancel** does exactly that, asks `GET /api/sessions/{id}/exec/late?run=` (the `run` of the request) what became of it, then opens the process list on PostgreSQL and MySQL when the server is still running something.

## Example: list the tables

```sh
BASE=http://127.0.0.1:7788
TOKEN=...   # started with --secure or --token: the value after #token= in the printed address. Otherwise leave the header out
auth="Authorization: Bearer $TOKEN"

# open a session on a saved connection
SID=$(curl -s -H "$auth" -H 'Content-Type: application/json' \
        -d '{"Name": "Shop (Postgres)"}' "$BASE/api/sessions" | jq -r .id)

# list the tables of the public schema
curl -s -H "$auth" "$BASE/api/sessions/$SID/objects?schema=public" \
  | jq -r '.[] | select(.Kind == "table") | .Name'
# audit_log
# categories
# customers
# ...

# run a query
curl -s -H "$auth" -H 'Content-Type: application/json' \
  -d '{"Text": "select status, count(*) from orders group by status"}' \
  "$BASE/api/sessions/$SID/exec" | jq '.results[0].cells'

# close the session
curl -s -X DELETE -H "$auth" "$BASE/api/sessions/$SID"
```

Without `jq`, read the JSON by eye; the field names are the ones above. `Content-Type: application/json` matters on every request with a body.

## See also

- [Serving the web UI](../serving/): the token, TLS and the origin check.
- [Development](../development/): running the app against a dev API.
- [Safety](../../safety/): what the safe mode gate asks.
