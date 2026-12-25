---
title: Destructive confirmations
description: Typed-name confirmations for drop, truncate and delete, unsent changes on close and disconnect, restore into a new database, read-only connections and bootstrap statements, in the terminal and in the browser.
weight: 20
---

Some actions cannot be undone: dropping a table, truncating it, dropping a schema or a database. manydb makes you
type the name of the thing (or a count) before any of them, and these prompts come before
[safe mode](../safe-mode/): you type the name first, then the planned statements still pass the safe mode
check of the connection. Before it throws away edits you have not sent, manydb [asks a question](#closing-and-disconnecting-with-unsent-changes)
without typing. A reflexive {{< key "Enter" >}} says yes to [neither](#what-enter-does-in-a-confirmation). Edits committed from a grid are different: with `[general] log_original_values = true` they
[can be undone](../../sql-editor/history/#undo-a-commit).

{{< ui tui="safety-typed-name" web="safety-typed-name" >}}Deleting `customers`: the name is typed only partly, so the terminal shows "type “customers” to confirm" and the web **OK** button stays disabled.{{< /ui >}}

## Where it goes

Another connection or database often has a table of the same name. So these prompts, the previews of statements and the safe
mode questions start with the place, for example `On Shop · analytics.public`: the connection, then the database and the
schema. For a tab with a connection of its own it is the database of that connection.

## Typed-name confirmations

| What | Terminal | Web |
|---|---|---|
| Delete one table, view or other object (`delete_item`, {{< key "C-d Delete" >}} in the sidebar) | form "Delete *name*?" with **Cascade** (PostgreSQL and its relatives, and tables on Oracle), the line "This cannot be undone. Type the name to confirm." and the field **Type its name**, which has the focus; the footer says "↵ delete" | prompt "Delete *name*? This cannot be undone. Type its name to confirm" |
| Truncate one table (`truncate`, {{< key "C-d M-Delete" >}}) | the same form titled "Truncate *name*?"; on PostgreSQL it adds **Restart identity** | the same prompt with "Truncate" |
| Delete or truncate several marked tables | form "Delete 3 tables?" listing the names, **Cascade**, and "Type 3 (the number of tables) to confirm." | prompt "Delete 3 tables? This cannot be undone. Type 3 (the number of tables) to confirm", with the names |
| Drop a schema | picker "Drop which schema?", then form "Drop schema *name*?" with **Cascade (drops what is in it)** and **Type its name** | prompt "Type the name of the schema to drop (*current* is the one shown)", then "Type *name* again to drop schema *name* and everything in it", then a choice **Drop with its contents** / **Drop only if empty** |
| Drop a database (database list, `drop`) | form "Drop *name*?" with "This deletes the database and everything in it." and **Type its name** | prompt "Type *name* to drop it" |
| Drop a user or role | "This cannot be undone. Type the name to confirm." | see [Users and roles](../../tools/users/) |
| Delete a connection group with its connections | **Type its name**; refused while one of them is still sending a change | prompt "Type *group* to delete this group and its N connections"; refused when the group holds connections from a `[[source]]` file |
| Delete a metrics board | form "Delete board *name*?", "This removes *path*.", **Type its name** | see [Metrics boards](../../tools/metrics-boards/) |
| Send a plan that manydb worked out, when it [deletes rows or is large](#plans-that-manydb-works-out) | form "Apply N statements?" with "Type N to confirm" | after **Send changes**, prompt "Send N statements? This deletes 2 rows. This cannot be undone. Type N to confirm" |

What happens when the text does not match:

- Terminal: the form stays open with a red "✗ type “*name*” to confirm" (or "type 3 to confirm") and nothing
  is planned. The comparison is exact and case-sensitive. {{< key "Esc" >}} cancels.
- Web: **OK** is disabled and {{< key "Enter" >}} does nothing until the text matches exactly. {{< key "Esc" >}}
  cancels. Only **Drop schema** differs: when the second name is not the first one, the prompt closes, a notice says
  "The names did not match; nothing dropped." and nothing is sent.

After a matching name, the web can ask two more questions. On PostgreSQL and its relatives, and for tables on Oracle, it asks
"Also drop everything that depends on *name*?" (**Drop with dependents** / **Drop only this**), and for a PostgreSQL
truncate "Also reset the sequences of the table (restart identity)?" (**Reset the sequences** / **Keep the sequences**). The terminal
has the same choices as the Cascade and Restart identity checkboxes in its form. Either way the statements then
appear in the preview and pass the safe mode gate. On PostgreSQL and CockroachDB they name the other tables that a
truncate with Cascade empties, with their row counts. The terminal, which shows no preview of a truncate while safe mode
is off, asks "Also empty 2 tables?" with their names first.

### Plans that manydb works out

These ask for the number of statements, after the preview and before safe mode, in both UIs and on every engine:

| Plan | Asks when |
|---|---|
| [Data diff](../../tools/data-diff/) | it deletes rows, documents or Redis elements, or has more than 100 statements |
| [Undo this commit…](../../sql-editor/history/#undo-a-commit) | the undo deletes rows (the commit had added them), or has more than 100 statements |
| [Fake data](../../editing-data/bulk-update-and-fake-data/#fake-data) | it has more than 100 statements; it only inserts |
| [Schema diff](../../tools/schema-diff/), sent from the browser | it drops tables, or has more than 100 statements. The terminal writes a schema diff to an editor tab and sends nothing |

What counts is the kind of each planned change, not the words in its statement, so a deleted document (`deleteOne`) or Redis
field (`HDEL`) counts like a `DELETE`. A bulk update is one `UPDATE` and does not ask.

A commit of a grid does not ask for a number, also when it deletes rows: you marked each of them yourself, the preview lists them,
and [safe mode](../safe-mode/) can ask before every commit.

The open database cannot be dropped, in either UI: "the open database cannot be dropped; open another one
first". Redis is the other way round: only the open db index can be dropped, which deletes everything in it
(`FLUSHDB`) and keeps it open.

## What Enter does in a confirmation

In the terminal Enter never confirms a loss: dialogs that lose something (red frame and a ⚠ in the title) answer only to `y`:

| Key | Ordinary dialog | Destructive dialog |
|---|---|---|
| `y` | yes | yes |
| {{< key "Enter" >}} | yes | **cancel** |
| {{< key "Esc" >}}, `n`, `q` | cancel | cancel |
| `j` / `k`, arrows | scroll a long text | scroll a long text |

The buttons show it: "Disconnect  y" and "Cancel  ↵/Esc/n". The MCP approval sheet additionally ignores every
key for the first 700 ms after it opens.

The browser follows the same rule with the focus. When the button names something destructive (**Delete**, **Drop**,
**Truncate**, **Discard**, **Kill**, **Clear**, **Roll back**, **Overwrite**, **Replace**, **Close**, **Remove**,
**Restore**, **Open and run**…), the focus is on the other button, **Cancel** or the milder choice such as **Drop only this**, so
{{< key "Enter" >}} does not lose anything. {{< key "Esc" >}}, ✕ and a click outside the dialog cancel too. The previews
"Send N statements?" and "Run these statements?" open with the focus on ✕, so Enter closes them; in the password field
of Safe Mode 1 and 2, Enter sends.

{{< callout type="info" >}}
Other questions in the browser, such as **Disconnect**, **Switch** and **Reconnect**, have the focus on their button, so
{{< key "Enter" >}} answers yes.
{{< /callout >}}

## Closing and disconnecting with unsent changes

{{< ui tui="safety-unsent-disconnect" web="safety-unsent-disconnect" >}}A row of `orders` is marked for deletion but not sent; disconnecting asks first.{{< /ui >}}

| Situation | Terminal | Web |
|---|---|---|
| Close a tab with pending edits | "Close *tab* with unsaved changes?" / "Pending edits in this tab will be lost." (**Close**, destructive) | "Discard pending changes in the tab(s) being closed?" (**Discard**) |
| Close a query tab with an open transaction | "This tab has an open transaction. Close it and roll back?" (**Roll back and close**) | the same text and button |
| Close a modified SQL file tab | "Save changes to *file*?" with Save / Don't save / Cancel | — |
| Close several tabs | "Close N tabs with unsaved changes?" | the same "Discard pending changes…" question |
| Disconnect (`disconnect`, {{< key "C-d M-." >}}) | always asks "Disconnect *name*?" / "All of its tabs are closed.", and names an open transaction and pending edits that go with them; destructive (only `y`) when a tab has unsent changes | asks when a tab has unsent changes or an open transaction, with the two questions above, and "Disconnect *name*?" when a statement or a job still runs; otherwise it does not ask |
| Leave the workspace (another workspace, the connections, the browser's Back) | does not close it | "Leave without sending the changes?" (**Discard and leave**) or "A tab has an open transaction. Leave and roll back?" |
| Close the other connections | "Close the other connections?"; with unsent changes "N of them have unsaved changes that will be lost." (destructive) | "Close N other connections?" (**Close**) |
| Switch database | "Switching database closes all tabs", when a tab has something to lose: "Pending edits in 1 tab of *name* will be lost.", "The SQL typed in *tab* is lost: save it first to keep it." or "Open transaction in *tab*: everything since BEGIN is rolled back. COMMIT first to keep it." (destructive) | the unsent-changes questions, then "Switching closes all open tabs. Continue?" |
| Reconnect | "Reconnect *name*?"; unsent edits are kept | "Reconnect to *name*?", with the number of unsent changes that are kept (table tabs) and lost (query results, a table structure) |
| Reload a table, change its filter, sorting, page or visible columns | "Discard pending changes?"; for a reload "Reload and discard pending changes?" | "Discard pending changes?" |
| Change the structure of a table, run a bulk update on it or import into it, with pending edits in its rows | "Discard pending changes?"; the edits go when it has happened, and stay when it is declined or refused | the same question |
| Truncate or delete a table with pending edits | the form says "Pending edits in 1 tab will be lost." | "Discard pending changes?", when the preview is sent |
| Drop a schema with pending edits in its tables | the form says "Pending edits in 1 tab will be lost." | "Discard pending changes?", when the preview is sent |
| Run a query again over edited results | "Discard pending result edits?" | "Discard pending changes in the result tabs?" (**Discard**) |
| Leave the structure view with unsent structure edits | — | "Discard the unsent structure changes?" |
| Quit (`quit`, {{< key "C-d q" >}}) | "Quit with uncommitted changes?" / "Pending edits will be lost."; "A commit is still running. Quit anyway?"; "A statement is still running. Quit and cancel it?"; "*tab* has an open transaction. Quit and roll back?"; the lines below name everything that is lost | closing or reloading the browser tab triggers the browser's own "Leave site?" warning |

## Restore into a new database

A restore overwrites data, so the terminal treats it like a `DROP`: the restore command line (for example
the `pg_restore …` call) is the "statement" that passes the safe mode gate, and the dialog "Restore into *database* on *connection*?" is
destructive (only `y`). The browser asks the same question after **Restore**, with the focus on **Cancel**. With **Restore into a new database** the question is "Restore into the new database *name* on *connection*?" and the dialog says "First creates database *name*:"
followed by the `CREATE DATABASE` statement, then the restore command. The create goes through the gate first;
the restore runs only if it succeeded. On MongoDB there is no
statement before the restore, because `mongorestore` makes the database.

If the restore then fails, the database it created is empty or half filled:

- Terminal: a destructive dialog "Drop the new database *name*?" / "The restore failed." with the `DROP DATABASE`
  statement. `y` drops it (through the gate); anything else keeps it.
- Web: the error ends with "(database *name* was created before the restore and is still there; drop it if
  you do not want it)".

Backup and restore are refused on a `read_only` connection in both UIs ("*name* is read-only: backup and
restore are refused"), because the dump tools
log in on their own and the session's read-only guard does not reach them.

## Password levels without a stored password

Safe Mode 1 and Safe Mode 2 ask for the password the connection was opened with. When that password is empty
(no `password`, or a `password_cmd` that printed nothing), a blank field would always match, so it is never
offered:

- Terminal: a destructive dialog "Safe Mode 2: this connection has no stored password. Send?" with the statements.
  Only `y` sends. Lowering the level away from Safe Mode 1/2 shows "This connection has no stored password.
  Change safe mode to *level*?".
- Web: the server turns the password gate into a confirmation ("confirm changing safe mode from Safe Mode 2" when
  changing the level).

## Read-only connections

`read_only = true` on a connection (the **Read only** checkbox in the connection form) means "this connection
must never write". The terminal shows **READ-ONLY** in the top bar and **RO** next to the name in the
connection list; the web shows a red **read only** chip at the top of the sidebar.

{{< ui tui="safety-read-only-refused" web="safety-read-only-refused" >}}An `UPDATE` on the read-only production replica. Both refuse it.{{< /ui >}}

The terminal, the browser, notebooks and MCP clients all refuse a write with "this connection is read-only;
data-changing statements are refused". What stands behind that check depends on the engine:

| Engine | Enforced by |
|---|---|
| PostgreSQL, CockroachDB, Redshift, Greenplum, Vertica | the server (every connection starts with `default_transaction_read_only = on`) and the driver |
| MySQL, MariaDB, SingleStore | the server (every connection runs `SET SESSION TRANSACTION READ ONLY` first) and the driver |
| SQLite, DuckDB | the file is opened read-only, and the driver checks |
| SQL Server, Oracle, Snowflake, BigQuery, libSQL, Turso, Cloudflare D1, Athena, Elasticsearch, InfluxDB | the driver |
| ClickHouse, Cassandra, DynamoDB, Redis, MongoDB | the session every front end opens the connection through |

{{< callout type="warning" >}}
Where the server does not enforce it, `read_only` relies on manydb's statement classifier. It protects against
slips, not against a crafted statement. Use a database account without write permission when that matters.
{{< /callout >}}

Some functions change something even in the server's read-only mode, because they use a connection of their own, write
files on the server or change the mode itself. manydb refuses these by name on a `read_only` connection: `dblink*`,
`set_config`, `pg_file_*` and the writing `lo_*` functions on PostgreSQL and its relatives, `sys_exec` and `sys_eval` on
MySQL and MariaDB, `OPENQUERY` and `OPENROWSET` on SQL Server. `SELECT … INTO OUTFILE` and `INTO DUMPFILE`, which write a file on
the server, are refused on MySQL and MariaDB as well. On PostgreSQL and Greenplum it also finds them inside the
views and functions that a statement, a browsed view or a raw SQL filter uses, with
[these limits](../../automation/mcp-server/#inside-views-and-functions). On the other engines a view or function of your
own that does the same is not recognised: use a database role that cannot write when that matters.

Elsewhere `read_only` also:

- turns off editing of table data and query results in the browser;
- makes plugin queries run on the read-only server session (see [Safe mode](../safe-mode/#where-safe-mode-applies));
- refuses backup and restore (above).

The classifier is the one described under [what counts as read-only](../safe-mode/#what-counts-as-read-only):
it refuses anything it is not sure about, so a read-only connection may refuse an odd but harmless
statement.

## Bootstrap statements

A connection's `bootstrap` list (in `connections.toml`, or **Bootstrap** in the connection form) runs on
connect, without safe mode and without a prompt. They are meant for session settings such as
`SET search_path TO app` or `SET statement_timeout = '30s'`.

- Some engines run them on every new physical connection of the pool, others once after connecting: see
  [Bootstrap SQL](../../connections/connection-form/#bootstrap-sql).
- A failing statement refuses the connection, in both UIs: `bootstrap (<statement>): <error>`.
- On a `read_only` PostgreSQL or MySQL connection the server refuses a bootstrap statement that writes.
  On ClickHouse, Cassandra, DynamoDB, Redis and MongoDB bootstrap statements are not checked against `read_only`.
- Importing connections from a file drops `bootstrap` (see [Secrets and files](../secrets-and-files/#exporting-and-importing-connections)).

## Details and limits

- A batch of several marked tables on MySQL runs statement by statement; when one fails, the earlier ones stay
  applied and the sidebar reloads to show what is there now.
- N in "Type N to confirm" is the number of statements in the preview, not of the rows that are deleted.
