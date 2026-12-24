---
title: Sessions and databases
description: Open several connections side by side, switch between them, change the database, reconnect after a drop, and what keep-alive, slow queries and bootstrap statements do.
weight: 70
---

Connecting opens a **workspace**: one live connection with its own sidebar, tabs and safe mode. You can have several open at once and switch between them without reconnecting.

## Open, switch and close

| Action | Terminal | Web |
|---|---|---|
| Open another connection ({{< action "open_connection" >}}) | a list of saved connections, type to filter | the connection switcher |
| Open one and pick its database ({{< action "new_session" >}}) | the same list, then the database list | the switcher, then the database list |
| Switch to an open workspace ({{< action "switch_session" >}}, {{< action "workspaces" >}}) | the **Workspaces** list, which also has **‹ connection list ›** and **‹ close other connections ›** | the switcher; an open connection shows its database |
| Next / previous workspace ({{< action "next_workspace" >}}, {{< action "prev_workspace" >}}) | yes | yes |
| Close the other connections (`close_other_connections`) | **Workspaces** or [Open anything](../../workspace/open-anything/) | the switcher |
| Disconnect ({{< action "disconnect" >}}) | asks **Disconnect *name*?** | the **Disconnect** button; asks only when there are unsent changes, an open transaction, or a statement or job that still runs |

The web's switcher opens from the connection name at the top left. When the database list has only one entry, **new session** does not ask.

Closing the others keeps the workspace you are in. The terminal refuses while one of them is sending a change or running a background job, and warns when unsaved changes would be lost.

The same saved connection can be open twice in the terminal, for two databases side by side. In one browser tab, picking a connection that is open goes to its workspace; use a second browser tab for a second one.

Connecting gives up after 30 seconds, not counting the time you take to type a password. In the terminal {{< key "Esc" >}} on the connection list cancels it.

You can go on working in another workspace of the terminal while a connection opens. When it is ready it is shown at once only if you have done nothing since you asked for it; otherwise it waits, and the status line names the key that goes there (`connected to slow: C-d } goes there`).

### Reopen on start

With `[general] reopen_workspaces = true` (the default) the terminal opens the connections that were open when you quit, each on the database it was showing, with their tabs. The first one that is ready is shown and stays in front. A connection given on the command line opens alone. The browser does the same once per browser tab, the first time you open the start page in it.

## Change the database

{{< action "open_database" >}}, or the database name near the top of the browser's sidebar, lists the databases of the server. The word follows the engine: a keyspace on Cassandra, a region on DynamoDB, a db index on Redis, a project on BigQuery.

The workspace moves to the database you pick, and **its tabs are closed**. You are asked first when that would lose something: the terminal names the tabs with typed SQL that is not saved, unsent edits or an open transaction, the browser asks whenever tabs are open. The sidebar opens on the schema the new database starts with, and SQL runs there. The terminal does not switch while a query runs (`a query is still running; cancel it before switching database`). To keep the tabs, open the other database in a new session.

The saved connection does not change. The next connect opens the database in its **Database** field again.

A **schema** is not a database: pick it above the sidebar, and the tabs stay open. It does not change while a statement runs. See [Sidebar](../../workspace/sidebar/).

## Keep-alive

With `[general] keep_alive = true` (the default) manydb pings every open connection each 30 seconds, so that servers, firewalls and SSH tunnels do not drop it while you read.

When a ping fails, the terminal's status dot turns red and the status line says `lost connection to <name> (…): press C-d R to reconnect`. If a later ping gets through, it says `<name> is reachable again`. The browser's status dot turns red with **no answer** beside it, and a notification says `<name> stopped answering`, then `<name> answers again`. What you typed and staged stays in both; send it, or press **Try again** in the table, when the database is back.

## Reconnect

{{< action "reconnect" >}} closes the connection and opens it again, on the database and schema that are open now. If they cannot be opened, the reconnect fails; it never lands on another database. Use it after a network change or a server restart.

| | Terminal | Web |
|---|---|---|
| Also | — | click the text beside the dot in the status line |
| Tabs | stay | stay |
| Unsent edits | **stay** | **stay** in table tabs; the ones in query results and in a table structure are lost, and it says how many first |
| When it fails | **Reconnect failed**, the old connection is kept | `Could not reconnect: …`, the old one is kept |

{{< action "cancel_queries" >}} stops a reconnect that takes too long in the terminal. A pinned query tab stays on the old connection there: unpin and pin it again. Open transactions, temporary tables and `SET` values end with the old connection. In the browser a running statement or job ends too, and the question names it.

When the connection was edited meanwhile and goes to another server, the browser asks before it moves there, and unsent changes do not come along. Another SSH host, proxy, database file or cloud account counts as another server. The terminal reconnects to the server it was on; disconnect and connect again to use the new settings.

An open workspace follows its connection when another terminal or the browser changes it, and the terminal says so in its status line:

- **Renamed**: history, pins, saved tabs and the last session go on under the new name.
- **A stricter safe mode or read-only**: both hold in the open workspace at once. In the terminal new masks do too. A looser setting changes nothing until you connect again.
- **Deleted, or moved to another place**: the workspace goes on under a name of its own. Its history, safe mode, pins and saved tabs are no longer stored for the connection, also when a new connection takes the old name.

## Slow queries

After `[general] query_timeout_secs` (300 by default) a statement in the SQL editor is not stopped; manydb asks whether to keep waiting or cancel. See [Query tab](../../sql-editor/query-tab/#slow-queries). Other work, such as loading a table, ends at that limit.

## Bootstrap failures

The connection's [bootstrap statements](../connection-form/#bootstrap-sql) run when it is opened. When one fails there, connecting fails and the message names it: `bootstrap (SET no_such_setting = 1): …`.

{{< ui web="connections-bootstrap-failed" >}}A bootstrap statement the server refuses stops the connect.{{< /ui >}}

The driver runs the statements, and neither UI runs them again. Both list them in the console, without a duration. On the engines that run them [on every new connection](../connection-form/#bootstrap-sql) they still run more than once in a session, and PostgreSQL also repeats them when it [resets a used connection](../../reference/known-limits/). So keep them to statements that can be repeated: settings, or `CREATE … IF NOT EXISTS`, and no `INSERT`.

## Details and limits

- The web server keeps a session open when you switch away or reload the page, so coming back is instant. It closes a session nobody has used for an hour, unless a background job is running in it.
- At most 32 sessions can be open on one web server. When all are in use, those idle for ten minutes are closed first; after that you see `too many open sessions (32); disconnect one first`.
- Pages that were open when the server restarts say that the connection was closed on the server, and show **closed** in the status line. Reconnect: tabs and unsent changes in table tabs stay.
- Closing a browser tab does not disconnect at once; use **Disconnect** for that.

## Settings

| Setting | Default | Effect |
|---|---|---|
| `[general] reopen_workspaces` | `true` | reopen the last workspaces |
| `[general] keep_alive` | `true` | ping open connections every 30 seconds |
| `[general] query_timeout_secs` | `300` | when to ask about a slow query; `0` = never |
| `[general] show_connection_name`, `show_database_name` | `false` | which part of `connection / database` the lists of open workspaces show; with neither set, both |

See the [configuration reference](../../configuration/settings-reference/).
