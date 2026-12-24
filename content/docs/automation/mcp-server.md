---
title: MCP server
description: Let Claude Code, Codex, Cursor, VS Code and other MCP clients list your connections and run queries, over stdio (--mcp) or HTTP with bearer tokens and scopes, with read-only enforcement, an approval sheet for writes, and an activity log, in the terminal and in the browser.
weight: 20
---

manydb is also a [Model Context Protocol](https://modelcontextprotocol.io) server. An MCP client (Claude Code,
Codex, Cursor, VS Code, any agent that speaks MCP) can list your saved connections, open one, run read-only
queries, and, with the right token and your approval, run statements that change data. It also reads your saved
queries, query history and metrics boards.

There are two ways to serve it:

| Mode | Start | Who can connect | Approval sheet | Activity log |
| --- | --- | --- | --- | --- |
| **stdio** | the client runs `manydb --mcp` itself | only that client | no: with `approval_for_unsafe` on, every non-read-only statement is refused | not shown anywhere |
| **HTTP** | `[mcp] enabled = true`, then run the terminal UI or `manydb --frontend` | any client with a bearer token from `[[mcp.token]]` | yes, in the UI that runs the server | **MCP activity** in that UI |

## stdio: `manydb --mcp`

The client starts manydb as a child process and talks JSON-RPC on its standard input and output. Print the
entry for your client with `-mcp-config`:

```console
$ manydb -mcp-config claude-code
# put this in .mcp.json (project) or ~/.claude.json
{"mcpServers":{"manydb":{"command":"/usr/local/bin/manydb","args":["--mcp"]}}}
```

| `-mcp-config` | Output | Where it goes |
| --- | --- | --- |
| `claude-code` | `{"mcpServers":{"manydb":{"command":…,"args":["--mcp"]}}}` | `.mcp.json` (project) or `~/.claude.json` |
| `cursor` | the same JSON | `~/.cursor/mcp.json` |
| `vscode` | `{"servers":{"manydb":{"type":"stdio","command":…,"args":["--mcp"]}}}` | `.vscode/mcp.json` |
| `codex` | `[mcp_servers.manydb]` with `command = …` and `args = ["--mcp"]` (TOML) | `~/.codex/config.toml` |

The `# put this in …` line goes to standard error, so `manydb -mcp-config vscode > .vscode/mcp.json` writes a
valid file (merge it by hand when the file already has servers). `command` is the absolute path of the running
binary. When you also pass `-config <file>`, the entry gets `"--config", "<absolute path>"` after `--mcp`. Any
other client name fails: `unknown MCP client "x" (claude-code | codex | cursor | vscode)`. For Claude Code you can
also run `claude mcp add manydb -- manydb --mcp`.

How the stdio server behaves:

- **Scope.** It uses the first `[[mcp.token]]` of the config (its scope and connection list, no token value
  needed). With no token configured it has the `full` scope over every connection, since stdio is your own user.
- **Writes.** There is no UI to ask, so with `approval_for_unsafe = true` (the default) `execute_query` refuses
  every statement that is not read-only:
  `needs approval: "UPDATE orders SET status = 'shipped' WHERE id = 1042" is not read-only and approval_for_unsafe is on`.
  Set `approval_for_unsafe = false` to let a `read-write` or `full` scope write over stdio without asking.
- **Input.** A line that is not JSON gets a JSON-RPC `Parse error` (id `null`) and the session goes on. Requests
  are answered as they finish, not in order: wait for `open_connection` to answer before you query it.
- **Stopping.** At the end of its input the server answers what it has read and exits. On SIGTERM or Ctrl-C it
  cancels the statements still running, closes its connections and exits.
- **Data.** Connections, saved queries, history and boards come from the same files as the UIs. The connections are
  read once at start.

## HTTP: `[mcp]` in `config.toml`

```toml
[mcp]
enabled = true
# port = 51003                   # listens on 127.0.0.1:<port>
# listen = "0.0.0.0:51003"        # another address; use TLS then
# tls_cert = "/path/cert.pem"     # both or neither
# tls_key  = "/path/key.pem"
# approval_for_unsafe = true      # ask in the UI before a non-read-only statement

[[mcp.token]]
name = "claude-code"              # shown in the log and on the approval sheet
value = "a-long-random-string"
scope = "read-write"              # read-only | read-write | full
connections = ["Shop (Postgres)"] # empty or missing = all connections

[[mcp.token]]
name = "reporting"
value = "another-long-random-string"
scope = "read-only"
```

The terminal UI starts the listener when it starts; `manydb --frontend` starts it too. It speaks MCP
"streamable HTTP" on any path of the address, so the client URL is `http://127.0.0.1:51003/`. Configure the
client with the header `Authorization: Bearer <value>`, for example
`claude mcp add --transport http manydb http://127.0.0.1:51003/ --header "Authorization: Bearer a-long-random-string"`.

| Rule | Detail |
| --- | --- |
| Authentication | every request needs `Authorization: Bearer <value>` matching a token; otherwise `401 invalid token`. With no `[[mcp.token]]` no client can connect |
| A client that goes away | when it closes the connection before it has the answer, or ends its session with `DELETE`, its call stops: a running statement is cancelled in the database, and a statement that waits for approval is not run. **MCP activity** and the audit log say why |
| Sessions | an idle session closes after 30 minutes; one token can hold at most 20 at once. A new one over that takes the place of the one that has been idle the longest, whose client gets `404 session not found` and starts another. With a running call or an open stream in all 20 the answer is `429`: `token "reporting" has 20 sessions in use: close one, or use another token` |
| Address | `listen` when set, else `127.0.0.1:<port>` (`port` defaults to 51003) |
| TLS | `tls_cert` and `tls_key` must be set together (`mcp.tls_cert and mcp.tls_key must be set together` at start); then the listener is HTTPS |
| Plain HTTP off loopback | the web server prints `manydb: WARNING: MCP is served as plain HTTP on …; bearer tokens cross the network unencrypted (set [mcp] tls_cert and tls_key)`; the terminal does not warn |
| One listener per port | when the port is taken (say the terminal UI already serves it), the terminal's **MCP activity** shows `✗ could not listen: listen tcp 127.0.0.1:51003: bind: address already in use`; the web server prints `manydb: mcp: …` and serves the UI without MCP |
| Errors after the bind | a certificate that does not load stops the listener just after it binds: the terminal shows `MCP server stopped: …` in the status line and in **MCP activity**; the web server prints `manydb: mcp: …` |
| Connections | the server sees the connections saved when it started: restart to pick up new ones |
| A renamed or deleted connection | a rename in either UI changes the name in the `connections` of the tokens too (for a server that runs already: after its restart). A deleted connection stays in the list; when a new connection takes its name, the entry gets `~` and the time added, so the token cannot use the new one until you name it there. For a token written before its connection exists this means: add the connection first |

A config with a token value is chmodded to 0600, like one with a password. Token checks: a duplicate name
(`mcp.token "x": duplicate name`) and a scope outside the three
(`mcp.token "x": scope "admin" is not one of read-only|read-write|full`) stop the app at start.

## Tools

| Tool | Parameters | Returns | Scope rules |
| --- | --- | --- | --- |
| `list_connections` | — | `[{"name","driver"}]` of the connections the token may use | all |
| `list_open_connections` | — | the names of the connections this server has open | all |
| `open_connection` | `connection`: saved connection name | `"opened PostgreSQL 16.15"`, or `"already open"` | the token's `connections` |
| `disconnect` | `connection` | `"closed"`; waits for tools still running on it | not `read-only` |
| `execute_read_query` | `connection`: an open connection; `sql`: one or more statements | the last statement's result | all, with the read-only checks below |
| `execute_query` | `connection`, `sql` | the last statement's result; when it answers with several, the ones after the first in `more_results` | `read-write` (no DDL) or `full`; approval below |
| `list_saved_queries` | — | `[{"path","name","keywords"}]` | all |
| `get_saved_query` | `name`: a `path` from `list_saved_queries` (`reports/monthly-revenue.sql`) | the SQL text, up to 1 MB | all |
| `list_history` | `connection`; `limit` (default 50) | the newest history entries, string literals hidden. Together they hold about 1 MB: the more entries, the earlier a long statement is cut (never below 2 KB), and the oldest are left out when that is not enough. A second text after the list says so | not `read-only` (history holds literals and row pre-images) |
| `list_boards` | — | `[{"name","connection","panels"}]`, without boards bound to a connection the token may not use | all |
| `run_board` | `name`; `connection` (default: the board's own); `vars`: `{"status":"paid"}` | one entry per panel: `title`, `kind`, and `number` (null for `NULL` or no row), `columns`/`rows`/`truncated` (and `notice`) or `error`. A panel that fails does not stop the others. Button, import, input, dropdown and exporter panels are skipped | all; runs read-only like `execute_read_query` |

Each tool carries the hints of the MCP specification, which a client can use to decide what it asks you about: `readOnlyHint` on
every tool except `open_connection`, `disconnect` and `execute_query`; `destructiveHint: true` on `execute_query` only. They are hints:
the checks below hold whatever the client makes of them. The server names itself `manydb` with the version of the program (`manydb --version`).

A query result is JSON: `{"columns":["status","n"],"rows":[["delivered",450],…],"affected":6,"message":"","truncated":false}`.
Binary data is text such as `"\\x6162"`, and so is a text that is not UTF-8 (inside a value that is itself JSON text, such as a ClickHouse array, it is `"\u005c\u007861ff62"`); a number JSON has no form for is `"NaN"`, `"+Inf"` or `"-Inf"`.
Rows stop at `[general] row_limit` (`truncated` is then true) and each call stops after `[general] query_timeout_secs`.

An answer also has a limited size, so that one `SELECT *` on a table with large values does not fill the client. In each case `truncated` is true:

| Limit | What the answer holds then |
| --- | --- |
| 64 KB of one value | its beginning, ending in `… [cut: 1048576 bytes in all]`. Binary data is written with two digits for each byte, so 32 KB of it are shown |
| about 1 MB of rows | the rows that fit, at least one. The panels of a board share it in equal parts |

`notice` says how many rows are missing, or that a value or the message is cut, and how to read the rest on the engine of the connection: `LIMIT` and `OFFSET` and `substr(col::text, 1, 60000)` on PostgreSQL, `LRANGE key 20 39` and `GETRANGE` on Redis, `$skip`, `$limit`, `$substrCP` and `$slice` on MongoDB. Where an engine has no function for a part of a value (Cassandra, DynamoDB, Elasticsearch), it only says what is cut.
The database still reads up to `row_limit` rows for it, so a smaller `LIMIT` is also faster.
An error is cut at 64 KB too: a server can quote a whole value in one.

Open connections belong to the server process, not to a client: one client's `open_connection` is visible to the others.

### Scopes and the checks on every statement

`sql` is split into statements with the connection's dialect, and every statement is checked before any runs:

| Check | Applies to | Refusal |
| --- | --- | --- |
| The token may use this connection | every tool with a connection | `token "claude-code" may not open "Shop (MySQL)"` / `may not use` |
| The connection is open | the query and board tools | `"Shop (Postgres)" is not open; call open_connection first` |
| `read-only` scope | `execute_query`, `disconnect`, `list_history` | `token "reporting" is read-only` (history: `…; history is not available to it`) |
| `read-write` scope: no DDL | `execute_query` | `token "claude-code" is read-write: DROP is not allowed`. Refused leading keywords: `DROP`, `ALTER`, `CREATE`, `TRUNCATE`, `GRANT`, `REVOKE`, `RENAME`, `DO`, `CALL`, `EXECUTE`, `EXEC`, `PREPARE` (on SQL Server and in a block of MariaDB also behind the first word), and a statement whose first word cannot be read (`an unclassifiable statement is not allowed`), unless manydb takes the whole statement for a read, such as `(SELECT 1) UNION (SELECT 2)`. `EXPLAIN ANALYZE …` is judged by the statement it explains. A MongoDB command document may be a read, `insert`, `update`, `delete` or `findAndModify`; any other is refused by its name: `drop is not allowed` |
| Read-only statement | `execute_read_query` | `not a read-only statement; use execute_query` |
| Side-effect functions | `execute_read_query`, `run_board` | `nextval is not allowed in a read-only query; use execute_query` (below) |
| Approval | `execute_query`, each statement that [may write](#what-may-write-means), when `approval_for_unsafe` is on | `denied by the user: "UPDATE orders SET …"` |

The first word is found after spaces and comments (`--`, `/* */`, and `#` on MySQL, MariaDB and ClickHouse). A
MySQL executable comment `/*!50000 DROP TABLE x */` is read as the statement inside it.

### How `execute_read_query` stays read-only

Three layers, all of which must pass:

1. **Keyword check**: every statement must be read-only for the dialect (the same check the editor uses).
2. **Side-effect check**: functions that change state or reach outside the database are refused even inside a
   `SELECT`. The check runs on a copy of the statement with comments and string literals removed and quoted
   identifiers unquoted, so `SELECT 'copy(this)'` passes while `SELECT "dblink_exec"(…)` does not. Refused:
   - every dialect: `dblink*` (`dblink_exec`, `dblink_connect` …), `lo_*`, `lowrite`, `pg_terminate_backend`, `pg_cancel_backend`,
     `pg_read_file`, `pg_read_binary_file`, `pg_stat_file`, `pg_ls_*`, `pg_switch_wal`, `pg_create_restore_point`, `pg_reload_conf`,
     `pg_rotate_logfile`, `pg_promote`, `pg_notify`, `pg_logical_emit_message`, `pg_file_*`, `set_config`, `pg_advisory_*`, `pg_try_advisory_*`, `pg_stat_reset*`, `pg_import_system_collations`,
     the functions that create, copy, drop, advance or read replication slots, `pg_replication_origin_*`, `pg_backup_*`,
     `pg_wal_replay_pause`, `pg_wal_replay_resume`, `pg_log_backend_memory_contexts`, every `crdb_internal.` function (CockroachDB), `query_to_xml*`, `cursor_to_xml*`, `setval`, `nextval`, `copy(…)`, a
     statement starting with `COPY`, and a Postgres `U&"…"` identifier (`a unicode-escaped identifier`);
   - MySQL and MariaDB: `LOAD_FILE`, `GET_LOCK`, `RELEASE_LOCK`, `RELEASE_ALL_LOCKS`, `SLEEP`, `BENCHMARK`,
     `SYS_EXEC`, `SYS_EVAL`, `INTO OUTFILE`, `INTO DUMPFILE`, `LOAD DATA`;
   - ClickHouse table functions: `file`, `url`, `urlCluster`, `s3`, `s3Cluster`, `remote`, `remoteSecure`, `hdfs`,
     `hdfsCluster`, `executable`, `azureBlobStorage`, `gcs`, `mysql`, `postgresql`, `mongodb`, `odbc`, `jdbc`,
     `sqlite`, `input`, `cluster`, `clusterAllReplicas`, `deltaLake`, `iceberg`, `hudi`.

   On PostgreSQL and Greenplum the same check [looks inside the views and functions](#inside-views-and-functions) the
   statement uses.
3. **Read-only transaction**: the statements run on one pinned connection inside `BEGIN READ ONLY` (PostgreSQL) or
   `START TRANSACTION READ ONLY` (MySQL, MariaDB), rolled back afterwards, or with `PRAGMA query_only` on (SQLite files).
   A connection saved with `read_only = true` on one of these engines is already read-only and runs without that.

{{< callout type="info" >}}
Engines without a server-side read-only transaction cannot pass layer 3, so `execute_read_query` and
`run_board` refuse them: `read-only queries cannot be enforced read-only on this redis connection (no server-side read-only mode or transaction)`.
That covers Redis, MongoDB, ClickHouse, Cassandra, DynamoDB, Vertica, DuckDB, SQL Server, Oracle, Snowflake, BigQuery, libSQL, Turso, Cloudflare D1, Athena, Elasticsearch and InfluxDB. Use `execute_query` with a
`read-write` or `full` token there (non-read-only commands then go through the approval sheet).
{{< /callout >}}

### Inside views and functions

On PostgreSQL and Greenplum a statement is also checked one step away. manydb reads the definitions of the views,
functions, aggregates and operators it names from the catalog, then of those that they name, and refuses the statement when one of
them calls a refused function: `dblink_exec (called in view public.v) is not allowed in a read-only query; …`. `run_board`,
plugin queries and the approval sheet use the same check, and a `read_only` connection does so in every front end.

- Names are matched in every schema. A harmless function with the same name as one that is refused is refused too.
- A definition is remembered for 30 seconds, and dropped at once when this connection changes an object. A change made elsewhere can
  take that long to be seen.
- When a definition cannot be read, the statements that use that object are refused and the message names an object
  it could not read; others still run. When the names cannot be looked up at all, or following the definitions takes
  more than 5 seconds, more than 8 steps or more than 2,000 definitions, the statement is refused.

Not seen:

- SQL that a function puts together while it runs, or a name it is given as text (a string written out in its body is read);
- what a function written in C does, other than those refused by name;
- code that runs without being named in the statement: casts, checks of a domain, row-level security policies, rules and triggers;
- what a foreign table does on its own server;
- views and functions of every other engine, CockroachDB, Redshift and Vertica included.

Give the connection a database role without write access when that matters.

### Transactions in `execute_query`

All statements of one `execute_query` call share one database connection, so `BEGIN; UPDATE …; ROLLBACK` in one call
rolls back, and a setting or temporary table holds for the rest of the call. A transaction must begin and commit in
the same call: one that is still open at the end, also after an error or a timeout, is rolled back. The answer then has
`"notice":"the call ended with a transaction still open, so it was rolled back: …"`, or the error text says so.
MySQL does not report open transactions, so there the notice follows the statements of the call: what a stored
procedure opened is rolled back without a notice.

Without a transaction each statement of a call is saved by itself. When one of several fails, the ones before it stay
saved and the rest are not run, and the error says so, so that a client does not send them twice:
`statement 3 of 4 failed (insert into …): <the server's error>`, then
`Statements 1-2 are saved: do not send them again. Statement 4 was not run.`, or `Nothing was saved.` after a transaction that was
rolled back. The same is in the fields of the answer (`structuredContent`): `statements`, `ran`, `failed_statement`,
`failed_sql`, `error`, `outcome`, and the numbers of the statements in `saved`, `rolled_back`, `not_confirmed` (no answer came,
or a MyISAM table kept a change that the transaction could not take back) and `not_run`. A failed `INSERT` of several rows can
leave some of them on MongoDB and in MyISAM tables: look before you repeat it. `execute_read_query` names the statement in the same way.

On a `read_only` connection to PostgreSQL, MySQL, MariaDB or SQLite each statement of a call stands alone, so that a
function that turns the server's read-only setting off cannot reach the statement after it.

On a connection that cannot keep one connection for a call, a call that opens a transaction is refused before
anything runs: `this connection cannot hold a transaction open across statements, so nothing was run; …`.

### What guards `execute_query`

`execute_query` runs on the connection directly, without the read-only transaction. It does not use the
connection's [safe mode](../../safety/safe-mode/); the token scope, the approval sheet and the connection's
`read_only` setting are its guards: a write on a `read_only` connection is refused whatever the token allows.

## The approval sheet

With `approval_for_unsafe = true` (the default), an HTTP client's `execute_query` stops at each statement that may
write and waits for you in the UI that runs the server, before anything of the call is written.

{{< ui tui="automation-mcp-approval" web="automation-mcp-approval" >}}The client with the token `claude-code` asks to run an UPDATE on "Shop (Postgres)".{{< /ui >}}

| | Terminal | Web |
| --- | --- | --- |
| Title | **⚠ MCP wants to run a statement** | **MCP client wants to run a statement** |
| Shows | `Token: <name>`, `Connection: <name>`, the statement | `Token <name> on connection <name>`, the statement |
| Approve | {{< key "y" >}} (**Approve**) | **Approve** |
| Deny | {{< key "Enter" >}}, {{< key "Esc" >}} or {{< key "n" >}} (**Cancel**) | **Deny**, **✕**, {{< key "Esc" >}} or a click outside the sheet |
| Stray keys | keys in the first 700 ms are ignored | clicks and keys are ignored until the sheet has been open for 700 ms and no key was pressed for as long; no button has the focus, so {{< key "Enter" >}} and {{< key "Space" >}} answer nothing until you {{< key "Tab" >}} to one |
| Waits | until you answer; when the client has gone the sheet stays, but an answer does nothing | until you answer or the client gives up, at most 5 minutes; then `approval timed out after 5 minutes` |
| Several waiting | one sheet at a time | one sheet at a time, oldest first; every open browser tab of the server shows it, on the connections page too, and any of them can answer |

Denying returns `denied by the user: "<first 60 characters>"` to the client and runs nothing of that call. A
statement you approve runs as sent. In a multi-statement call each unsafe statement gets its own sheet.

### What "may write" means

A `SELECT` can change data through a function it calls, so the keywords of a statement are not enough. A sheet
opens for:

- every statement that is not read-only by its keywords, `BEGIN` and `COMMIT` included;
- a statement that uses one of the side-effect functions above, also [inside a view or function](#inside-views-and-functions) on
  PostgreSQL and Greenplum, or one for which that cannot be found out; or on SQL Server `OPENQUERY`, `OPENROWSET` and
  `NEXT VALUE FOR`, on SQLite `load_extension`, on Oracle `NEXTVAL`, `UTL_*` and some `DBMS_*` packages, on Snowflake
  `NEXTVAL` and `SYSTEM$*`;
- on PostgreSQL and its relatives except Vertica, a statement that calls a function declared `VOLATILE` (the default
  for a function without a declaration), or one that cannot be looked up. Built-in functions that change nothing, such as
  `random()`, are not asked;
- on PostgreSQL, MySQL and MariaDB, a call that looks read-only but writes all the same, through a view for example. Such a
  call runs in a read-only transaction first; when the server refuses it, you are asked about each statement, and the call
  runs again from the start once you approve;
- on the same engines, every other statement of a call that writes, plain `SELECT`s too.

Not found, so not asked: what the check of [views and functions](#inside-views-and-functions) does not see; and on the
other engines, any function that is not in the lists. Give the connection a database role without write access when that
matters.

## MCP activity and clients

{{< ui tui="automation-mcp-activity" web="automation-mcp-activity" >}}The activity of two tokens: reads, an UPDATE that the user denied (at the top), a connection that the token `agent` may not use, and a statement that the side-effect check refused.{{< /ui >}}

| | Terminal | Web |
| --- | --- | --- |
| Open | {{< key "C-d p" >}} → **MCP activity** (`mcp_log` has no key) | **Open anything** → **MCP activity**, or the connection switcher menu (the connection name at the top of the sidebar) → **MCP activity** |
| Server off | `the MCP server is off: set enabled = true under [mcp]` | `The MCP server is off. Set enabled = true in the [mcp] section of the config and restart.` |
| Header | `listening on 127.0.0.1:51003 over http` (or `https (TLS)`), then the tool list | `Listening on 127.0.0.1:51003 over plain HTTP` (or `HTTPS (TLS)`), **Export log as CSV** |
| Entries | newest first: time, token, tool, connection, SQL, `✗ error` | a table **Time / Token / Tool / Connection / SQL / error**, newest first, refreshed every 3 s |
| Export | {{< key "e" >}}: form **Export the MCP log as CSV** with **File** (`mcp-log.csv`), then `saved 20 requests to mcp-log.csv` | **Export log as CSV** downloads `mcp-log.csv` |
| Clients | {{< key "c" >}}: **MCP clients**, every token in the log with its request count, last time and connection | **Connected clients**: each token that called a tool in the last 10 minutes, with **Requests** and **Last seen** |

The log keeps the last 200 tool calls in memory, for the running process only; it is not written to disk. Of a long statement or error it keeps the first 2 KB and the full length. String
literals in the SQL and in errors are shown as `'…'` (so a password in `ALTER ROLE … PASSWORD '…'` is not
logged); backslash-escaped and `$tag$` strings are not recognised. The CSV has the columns
`time,token,tool,connection,sql,error`, with the time in RFC 3339. A stdio client has no log in any UI, and its
token column is empty when no token is configured.

You cannot disconnect a client from either UI: to cut one off, remove its `[[mcp.token]]` (or change its `value`)
and restart.

## Settings

| Key | Default | Meaning |
| --- | --- | --- |
| `[mcp] enabled` | `false` | serve MCP over HTTP from the terminal UI and `--frontend` |
| `port` | `51003` | the port on 127.0.0.1 when `listen` is empty |
| `listen` | — | `host:port` to listen on instead |
| `tls_cert`, `tls_key` | — | PEM files; set both for HTTPS |
| `approval_for_unsafe` | `true` | ask before each statement that may write (HTTP), refuse it (stdio) |
| `[[mcp.token]] name` | — | the label in the log and on the sheet; must be unique |
| `value` | — | the bearer secret |
| `scope` | — | `read-only`, `read-write` or `full` (required) |
| `connections` | all | the saved connection names the token may use |

`[general] row_limit` and `query_timeout_secs` also apply to every MCP query. See the
[settings reference](../../configuration/settings-reference/).
