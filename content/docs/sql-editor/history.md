---
title: History
description: Every statement that ran on a connection, kept per connection in a JSONL file, searchable from the sidebar and the browser drawer, with Save As and Import.
weight: 100
---

manydb writes every statement that ran successfully to a history file for that connection: what you
ran in the editor, and the SQL generated when you commit edits in a grid. Both UIs read the same file, so
a query you ran in the terminal is in the browser's history too. Open an entry to run it again, insert it
into the editor, save it as a query, or export the whole history.

{{< ui tui="results-history" web="results-history" >}}The history of "Shop (Postgres)", newest first: the sidebar's History tab and the browser's History drawer.{{< /ui >}}

## How to open it

| Terminal | Web |
| --- | --- |
| The sidebar's **3 History** tab: focus the sidebar ({{< key "C-d M-h" >}}, or {{< key "C-d 0" >}} if it is hidden), then {{< key "3" >}}, or {{< key "Tab" >}} to cycle 1 Objects → 2 Queries → 3 History | the **History** button under the object list (with the sidebar hidden, in the top bar; on a narrow window, in its **⋯** menu). Click it again or **✕** to close the drawer |

## What the list shows

| | Terminal | Web |
| --- | --- | --- |
| Order | newest first (the header says `Shop (Postgres)  newest first`) | newest first |
| Entries loaded | the newest 500 (of those matching the search); a line under the header says so when there are more | the newest 200 (of those matching the search) |
| Each entry | the time (`14:05` for today, else `Oct 28`) and the statement on one line | the statement as written, the date and time, and **Run**, **⋯**, **Delete** buttons |
| Empty | `Nothing run yet` and the key for a new query | an empty list |

When a commit fails half way on an engine that takes nothing back (MongoDB, Redis, ClickHouse, a MyISAM table and others), the
statements that were saved are in the history, and only those: the terminal puts `½` before them, the browser adds "saved by a commit that
failed in part". `?` in the terminal and "may or may not be saved" in the browser mark a commit that the server did not confirm.

Statements that failed are not in the history (they are in the console log), and neither is what you run from an
editor that begins with [`-- sensitive`](../../workspace/tabs/#keep-a-tab-out-of-the-files). A statement with
[query parameters](../parameters/) is logged differently by the two UIs: the terminal writes it as you
typed it (`… ILIKE :pattern`), the browser writes it with the values filled in.

### Search

| Terminal | Web |
| --- | --- |
| {{< key "/" >}} in the sidebar, then type: the list keeps entries whose SQL contains the text, any case. {{< key "Enter" >}} keeps the filter and goes back to the list, {{< key "Esc" >}} clears it. The whole file is searched, not only the entries listed. | the **Search history** box at the top of the drawer, same rule (case-insensitive "contains"), searched on the server over the whole file |

## Using an entry

| Do | Terminal | Web |
| --- | --- | --- |
| Open in a new tab | {{< key "Enter" >}}, {{< key "l" >}} or {{< key "o" >}} on the entry | click the entry, or {{< key "Enter" >}} when it has the focus |
| Run it | open it, then {{< key "C-d Enter" >}} | **Run**: a new tab that runs at once (safe mode still applies) |
| Menu | {{< key "m" >}} | **⋯**, a right-click, the {{< key "ContextMenu" >}} key or {{< key "S-F10" >}} |
| Delete one entry | not available | **Delete** |

{{< ui tui="results-history-menu" web="results-history-menu" >}}The history entry menu.{{< /ui >}}

The menu has the same entries in both UIs:

| Entry | Does |
| --- | --- |
| Insert into editor | types the statement at the cursor of the current SQL editor; with no editor open it opens one holding it |
| Run in a new tab | the browser opens a tab and runs the statement; the terminal opens the tab with the statement and leaves running it to you |
| Add to saved queries… | the save dialog: in the terminal **Name**, **Keywords** and **Folder**; in the browser a name ("Save query as"). See [Saved queries](../saved-queries/) |
| Copy | the statement to the clipboard |
| Undo this commit… | previews the statements that reverse the commit this entry belongs to: [below](#undo-a-commit) |
| Clear all… | deletes the whole history of this connection after a confirmation (terminal: "Clear all history of Shop (Postgres)? This cannot be undone."; browser: "Clear history for this connection?") |

The browser also has a **Clear** button in the drawer's toolbar, with the same confirmation.

{{< callout type="warning" >}}
Clear all deletes the connection's history file. There is no undo; use Save As first if you may want it
back.
{{< /callout >}}

## Undo a commit

**Undo this commit…** in the entry menu reverses a change you committed from a grid: updated rows get their old
values back, deleted rows are inserted again and inserted rows are deleted. It needs the rows as they were, so turn on
`[general] log_original_values` first; commits made before that cannot be undone.

A commit the server did not confirm (the connection broke before the answer) is marked in the list: `?` in the terminal,
*may or may not be saved* in the browser. It cannot be undone, because nobody knows whether there is something to undo.

1. Pick **Undo this commit…** on any entry of the commit. The whole commit is undone, not one statement of it.
2. Check the preview. It lists the statements and a warning for every row that is no longer as the commit left it:

   | Warning | What the undo does |
   | --- | --- |
   | has changed since the commit (*columns*) | overwrites the newer values, or deletes the row the commit inserted |
   | no longer exists | leaves the row out |
   | exists again | leaves the row that is there now |
   | already has its old values | leaves the row out |

   When a row of the commit cannot be put back (it no longer exists, or another one has its key now), the first warning says so and
   counts them: *Only a part of this commit can be undone: 1 of 3 changed rows cannot be put back*. The message after sending repeats it.

3. Send it: {{< key "Enter" >}} in the terminal, **Send changes** in the browser. It passes
   [safe mode](../../safety/safe-mode/) and `read_only` like any commit, and it is logged like one, so an undo can be
   undone too.

An undo is all or nothing. When one row of the commit cannot be reversed (no primary key, a masked column, a key the
server generated), it is refused and the message says which row and why. Rows that a foreign key cascade or a trigger
changed along with yours are not restored. The full list is under
[Known limits](../../reference/known-limits/#editing-data).

## Entries of another database

The history belongs to the connection, not to one database. The browser shows the database under each statement, the terminal
puts it before a statement that ran on another one than the one open now. In the browser **Run** asks first for such an
entry, because the tables of the same names are other tables here. Opening an entry in a new tab runs nothing.

## Save As and Import

| | Terminal | Web |
| --- | --- | --- |
| Save As | {{< key "S" >}} on the History tab: form **Save history as** with **Format** (`csv` or `json`) and **File** (`history.csv`); asks before overwriting | **Save As…** in the drawer: downloads `Shop (Postgres)-history.csv` |
| Import | {{< key "i" >}} on the History tab: form **Import history** with **File (csv or json)** | **Import…** in the drawer: pick a `.csv` or `.json` file |

{{< ui tui="results-history-save" >}}Save history as, in the terminal.{{< /ui >}}

Save As writes the whole history of the connection, oldest first:

- **CSV** has the header `time,database,sql,duration_ms,source,unknown,partial`; the time is RFC 3339 with nanoseconds.
  `unknown` is `true` for a commit the server did not confirm, `partial` for a statement that was saved by a commit that failed.
  Files of older versions, without these columns, can still be imported.
- **JSON** is an array of the stored entries, with every field (including `orig`, below). Only this format keeps what
  an undo needs.

Import reads either format; which one is told by the first byte (`[` is JSON). A CSV must start with the
`time` header, otherwise it is refused with `not a history export: expected a JSON array or a CSV with the
header [time database sql duration_ms source unknown partial]`, and a short line names its line number.

Both UIs skip the entries that are already in the history, matched by their id or by their content, so importing the
same file twice adds nothing. The entries are stored in time order, so the newest ones survive the size limit.

- **Terminal**: a background job (`import history`, see {{< action "jobs" >}}) that reads the file and
  writes it in batches of 500, reporting `importing history… 1000 of 2400 read, 950 new`. A cancel or a
  failure says how far it got (`stopped after 500 of 2400 entries`). It ends with
  `imported 950 new entries (2400 in the file)`.
- **Web**: the file is sent to the server and added in one step; entries with no SQL are skipped and
  an entry without a source becomes `editor`.

## The history file

Each connection has one file, `~/.local/share/manydb/history/<connection>.jsonl` (under
`$XDG_DATA_HOME` when that is set). A name with characters other than letters, digits, `.`, `_` and `-`
is percent-encoded, so "Shop (Postgres)" is `Shop%20%28Postgres%29.jsonl`. Every line is one JSON entry:

```json
{"id":"3f1c9a…","time":"2026-10-29T14:05:12.31+01:00","db":"shop","sql":"SELECT status, count(*) …","dur":2512000,"src":"editor"}
```

| Field | Meaning |
| --- | --- |
| `id` | 24 hex characters, a hash of the connection, database, SQL, `orig`, time and duration. The same entry always gets the same id, which is how an import recognises entries it already has |
| `time` | when it ran |
| `db` | the database it ran in |
| `sql` | the statement; one over 64 KiB is cut and ends with `-- (truncated)` |
| `dur` | how long it took, in nanoseconds |
| `src` | `editor` for the SQL editor (and the terminal's Explain), `gui` for statements the app generated: a commit in a grid, a structure change, a drop or truncate from the sidebar. The browser also writes `bootstrap` (the connection's bootstrap statements, run when a session opens; `dur` is 0), `backup` (the backup or restore command it ran) and `import` (one line per import, `import <source> into <table>`) |
| `orig` | with `log_original_values` on, the changed rows of the commit (below) |
| `commit` | an id shared by the entries of a commit whose rows were logged |
| `unknown` | `true` when the server did not confirm the commit, so it may or may not have been saved |
| `partial` | `true` when the statement was saved and others of its commit failed |

The history is bounded: it keeps the newest 5000 entries, and a file that grows past 16 MiB is trimmed to
about half of that. Writes are locked, so the terminal and the browser can append at the same time.

### Commits and original values

When you commit edits from a grid, every generated statement is written with `src` `gui`. A commit of more than 20
statements (generated rows, a pasted sheet, many deleted rows) is one entry, so that it does not push out what you typed:
a comment with the number of statements, then the first 20 of them (fewer when they hold more than 32 KB). Running such an
entry runs only the statements it shows. The [audit log](../../safety/audit-and-masking/) records every statement.

With `[general] log_original_values = true`, the first entry of the commit also carries `orig`, a JSON text with
one item per changed row: `op` (`insert`, `update` or `delete`), the table, the `key`, the whole row `before` an
update or a delete, and `after` the commit (the whole row for an insert, the key and the changed columns for an
update). Values keep their type: `{"i":"42"}` is a whole number, `{"b":"…"}` binary data in base64. A row that
could not be read has a `note` that says why, and `masked` names the columns hidden by the connection's mask rules,
whose values are never written. Entries of older versions hold a CSV of the keys instead.

At most 500 rows and 512 KB are logged per commit; `more` counts the rows left out. Leave the setting off if the
history must not hold row data.

### MCP

Statements that an MCP client runs through manydb's MCP server are not written to the history; they
appear in the MCP server's own activity log (the last 200 calls). An MCP client whose token has the `read-write` or
`full` scope can read the history with the `list_history` tool; one with a `read-only` token cannot, because the history holds
literals and row values. See [AI and automation](../../automation/).

## Details and limits

- An open list follows what you run in the same program: the new entry, or an undo, appears on top. What the
  other program or another window runs appears when you open the list again (in the terminal {{< key "3" >}}).
- Entries cannot be edited. The terminal cannot delete a single entry; the browser can.
- The history follows the connection: when you [rename a connection](../../connections/connection-list/), its history goes along.

## Settings

| Setting | Effect |
| --- | --- |
| `[general] log_original_values` | write the changed rows (`orig`) with each commit, which **Undo this commit…** needs (default off) |

See the [configuration reference](../../configuration/).
