---
title: Layout
description: The frame around your data in the terminal and in the browser, the top bar, the sidebar, the status line, zen mode and the mouse.
weight: 10
---

A workspace is one open connection. Both UIs have the same parts: a place that says where you are, the
object sidebar on the left, the tabs and the focused pane in the middle, optional panes for row details and
the console, and a status line. The terminal says where you are in a bar across the top; the browser says it
at the top of the sidebar.

{{< ui tui="workspace-layout" web="workspace-layout" >}}A workspace on the demo database: the sidebar with Recent and Tables, two table tabs (`customers`, `orders`) and the console open below.{{< /ui >}}

## The terminal frame

Every pane is a rounded box. The box that has the keyboard is drawn in the accent colour and is the only one
that shows key hints on its bottom edge, so one set of hints is on screen at a time.

| Part | What it shows |
|---|---|
| Top bar (first line) | The `◆ manydb` badge, then the path: a status dot, the connection name, its tag badge (the tag in capitals, `DEVELOPMENT`, or `●` when the connection sets only a colour), `READ-ONLY` when the connection is read only, the driver and `database.schema`, and the title of the active tab. On the right: the safe-mode state, `enc <encoding>` when the connection sets one, `● unsaved` when a tab has pending edits, `sending…` while a commit runs, and `workspace 2/3` when more than one workspace is open. In a narrow terminal the names in the path are cut in the middle first, then the badge and other lesser parts go; the safe-mode state, `● unsaved`, `READ-ONLY` and the tag stay whole from 60 columns on. On the connection list the bar shows `N connections` instead of a path. |
| Sidebar | The object tree with three tabs set into its top edge: `1 Objects`, `2 Queries`, `3 History`. When the strip is too narrow the inactive tabs shrink to their digit. See [Sidebar](../sidebar/). |
| Main pane | The tab bar on its top edge (`1 ≡ SQL 1   2 ▦ customers   3 ▦ orders`), the active tab inside, and that tab's key hints on the bottom edge. When the tabs do not all fit, `‹` and `…` mark the ones left out; the active tab always shows. A tab that is loading adds a spinner and `loading…` after the tab bar. See [Tabs](../tabs/). |
| Row details | Optional pane on the right ({{< key "C-d Space" >}}). In a terminal too narrow for both it takes the sidebar's place. See [Panes](../panes/). |
| Console | Optional pane across the bottom ({{< key "C-d C-c" >}}). See [Console](../console/). |
| Status line (last line) | On the left, a pill naming the pane that has the keys (`OBJECTS`, `SAVED QUERIES`, `HISTORY`, `DATA`, `EDITOR`, `RESULTS`, `STRUCTURE`, `FILTER`, `CONSOLE`, `ROW DETAILS`), or `PREFIX` while the prefix is pressed, then where you are: `Ln 3, Col 12` in an editor, the sort columns (`total ▼`) and `2 filter(s)` on a data grid. On the right, key hints, or the latest message: `✓` in green for something that was done, `✗` in red for an error, `•` for everything else, such as why a command does nothing here. A message that is too long for the line is shown in full over the last lines above it. |

### The status dot and the safe-mode badge

The dot before the connection name is green while the connection is fine, turns into a yellow spinner while
a query, a load or a commit is running, and turns into a red `✗` when the keep-alive ping fails. A failed ping also
says `lost connection to <name> (...): press C-d R to reconnect`; the next good ping says
`<name> is reachable again`. The web shows **no answer** beside the red dot.

`reconnect` ({{< key "C-d R" >}}) asks **Reconnect Shop (Postgres)?** (*The connection is reopened; tabs stay,
unsent edits are kept.*) and reopens the connection on the database and schema that are open now. The web does the same from
its status line, see below; the details are in
[Sessions and databases](../../connections/sessions-and-databases/).

The safe-mode badge reads `⚠ <level>` in the warning colour for every level that asks before a write. At the
`silent` level it reads `safe mode off`: dimmed normally, in the warning colour on a connection tagged
`production`. Change the level with {{< key "C-d S" >}} (`safe_mode`); see [Safety](../../safety/).

### Production and staging colours

A connection tagged `production` or `staging` tints every pane border with the tag's colour (or the
connection's own colour when it sets one): the focused pane in the full colour, the others faded toward the
normal border colour. The warning is on the whole screen, not only in the top bar.

{{< ui tui="workspace-production" web="workspace-production" >}}The "Shop prod replica" connection: tagged production, read only, safe mode `alert2`. The terminal tints every border; the web paints the accent and draws a thicker line across the top.{{< /ui >}}

### Status-line hints

Out of the box the right side of the status line shows three or four keys for the focused pane and always ends
with {{< key "C-d ?" >}} help. Pairs that the focused pane already shows on its border are left out, and
when that leaves only help, `C-d p find anything` and `C-d e sql` fill the space. When the line is too narrow,
pairs are dropped from the end (help stays).

| Focused pane | Built-in hints |
|---|---|
| Data grid | `↵ edit`, `C-d s commit`, `C-d f filter`, `C-d e sql` (rows that cannot be edited: `↵ quick look`, `C-d f filter`, `C-d e sql`) |
| SQL editor | `C-d f find`, `C-d / comment`, `C-d C-Space complete`, `C-d . cancel` (the assistant: `↵ send`) |
| Results | `C-d c copy`, `C-d f search`, `C-d g chart`, `Esc editor` |
| Sidebar | `↵ open`, `/ find`, `m menu`, `C-d e sql` |
| Filter bar | `↵ apply`, `Tab field`, `Esc hide` |
| Structure | `↵ edit` (or `toggle`, `foreign key`, `column form`: what Enter does in that column), `C-d i add`, `C-d s commit` |
| Connection list | `↵ connect`, `n new` |

While you type in a cell the pairs are `↵ save`, `Tab next cell`, `Esc cancel`, and on a row marked for deletion Enter
is `↵ quick look`.

`[general] hints` replaces this set with your own list of action names, shown in that order in every pane.
Each entry shows the action's key in the focused pane and the start of its description (the text before `(`
or `,`). An action with no key in the focused pane is skipped, the help pair is not added, and pairs are
dropped from the end when the line is too narrow.

```toml
[general]
hints = ["commit", "preview", "discard", "open_anything"]
```

The web UI has no status-line hints; `[web] toolbar` chooses its buttons instead.

### The prefix panel

Press the prefix ({{< key "C-d" >}}) and a panel slides up over the bottom of the screen until you press the
next key: the bindings of the focused pane first, then the global ones, each group sorted by description and
laid out in columns. `tab_1` to `tab_9` collapse to one `1-9 go to tab` entry. When a group does not fit, its
last line says `… N more: C-d ? lists them all`. {{< key "Esc" >}} cancels; pressing the prefix twice sends
{{< key "C-d" >}} itself to the pane. A key that has no binding after the prefix says
`no binding for that key after the prefix (C-d ? lists them)`.

{{< ui tui="workspace-prefix" web="workspace-prefix" >}}The prefix pressed on a data grid: grid keys first, then the global ones. The web has every binding of the default keymap.{{< /ui >}}

{{< callout type="info" >}}
{{< key "C-c" >}} on its own does not quit (it is passed to the pane, outside the editor the status line says
`Quit with C-d q`). Quit is {{< key "C-d q" >}}; it asks first when a commit, a statement or a job is running, a `.sql` file
has unsaved changes, a tab holds an open transaction, or a tab has pending edits. One question lists everything that would be lost.
Running statements are cancelled, and manydb waits up to three seconds until the server has ended them. Closing the terminal
window does the same without a question, and the tabs are remembered.
{{< /callout >}}

### The empty workspace

A workspace with no tabs shows the connection, the server version, the database and how many objects the
sidebar loaded (or `Could not load objects`), then a short "Get started" list: {{< key "Enter" >}} to open the
highlighted table, {{< key "/" >}} to find one, {{< key "C-d e" >}} for a SQL editor, {{< key "C-d p" >}}
for Open Anything and the focus keys. A "Then" list follows with editing a cell, preview, commit, discard,
filters, structure and safe mode, and the last lines remind you that {{< key "C-d ?" >}} lists every key and
{{< key "Esc" >}} cancels the prefix. The keys shown are the ones bound in your keymap.

The web shows *Pick a table from the list, or start a new query.* with **New query**, **Open anything** and
**Key bindings** buttons, and a line saying that shortcuts start with the prefix.

{{< ui tui="workspace-empty" web="workspace-empty" >}}A workspace after Close all tabs.{{< /ui >}}

### Size

The terminal needs at least 20 × 6 cells; smaller, it says `manydb needs at least 20×6 cells (this
terminal is W×H)`. The sidebar takes a quarter of the width (24 to 40 cells), the row-detail pane a quarter
(30 to 46 cells) and the console a quarter of the height (5 to 12 lines). The console is only drawn when the
body is at least 14 lines tall; when the main pane would be narrower than 20 cells only one pane is
drawn: the sidebar while it has the keys, else the main pane.

Drag a pane's edge with the mouse to resize it: the sidebar's right edge, the row-detail pane's left edge, or the
console's top edge. Double-click an edge to put that pane back to its default size. The sizes are kept in
`state.json` (`pane_sizes`) for the next start. A dragged pane never leaves the main pane narrower than 40
cells: when the terminal gets narrower, the row-detail pane gives way first, then the sidebar, down to 16 cells
each.

## The web frame

With the sidebar on screen the browser has no bar across the page: the sidebar runs the full height and holds
the connection.

| Part | What it shows |
|---|---|
| Line across the top | The connection's `color`, else its tag's colour, across the whole window. |
| Connection (top of the sidebar) | The engine's mark in that colour, the connection name, the server version and the connection's encoding. Click it for the connection switcher: every saved connection (each with its colour bar; open ones show their database), **Close other connections**, **MCP activity** and **All connections** (back to the connection list). Picking a connection that is already open switches to its workspace; the session stays open on the server, so switching back is instant. |
| Below it | The safe-mode chip (click it to change the level), a `read only` chip, the database picker (`shop ▾`, only when the server has more than one database) and **Disconnect**. |
| Objects | Filter box, **+** (create), **↻** (refresh), the schema picker, then Pinned, Recent, your groups and the objects by kind. See [Sidebar](../sidebar/). |
| **History**, **Saved queries** | Under the objects. They open as drawers on the right, and so does **Jobs**. |
| Status line (bottom of the sidebar) | `● database.schema` (click to reconnect: it asks first and says how many unsent changes are kept and how many are lost, opens a fresh session, carries the open tabs over and closes the old one), **details** (connection details), **Jobs** with a count (the running jobs in the accent colour, else all listed jobs) and **?** for the key bindings. |
| Tabs | One tab bar per pane, with a **▾** tab menu (under the pointer) and **✕** on each tab and **+** for a new query at the end. **Open anything** and **New query** are at the right end of the row. See [Tabs](../tabs/). |
| Tab toolbar | Each table tab has its own toolbar (Reload, Filters, Columns, the Data / Structure / DDL view menu, Find, Export, `⋯`, Add row, Duplicate, Delete row) and a footer with paging. See [Browsing data](../../browsing-data/). |
| Staged changes tray | When a table tab has pending edits, a tray opens above its footer: `N staged changes`, **Hide list / Show list**, **Preview SQL**, **Discard all**, **Send changes**, and one line per change with its own **Undo**. See [Editing data](../../editing-data/). |
| Console | A pane under the tabs ({{< key "C-d C-c" >}}). See [Console](../console/). |

With the sidebar hidden ({{< key "C-d 0" >}}), in zen mode and in a window under 760 px wide, a **top bar** above the
tabs takes over: the connection switcher, the server version, the safe-mode chip, the `read only` chip, the database
picker and the buttons of the toolbar. The status line then runs along the bottom of the window with the
connection name beside the dot, except in zen mode, which hides it.

`[web] toolbar` chooses the buttons of both forms. What each name does, and which buttons move into the `⋯` menu of a
narrow window, is in [The browser app](../../web-ui/browser-app/#the-toolbar).

Messages appear as a toast at the bottom centre for 3.5 seconds. A message longer than 140 characters, or one
with several lines, keeps only its first line in the toast and stays until dismissed, with a **Details**
button that shows the whole text (and **Copy**).

A connection whose tag starts with `prod`, `production`, `live`, `staging` or `stage` has a thicker line
across the top of the page (3 px instead of 2). (The terminal tints borders only for the exact tags
`production` and `staging`.)

The prefix works in the browser as it does in the terminal: press {{< key "C-d" >}} and a panel at the bottom
right lists the keys for the focused area (`C-d then`). A click anywhere cancels a pressed prefix. Bindings the
web does not implement are listed in grey.

Drag the sidebar's right edge, a drawer's left edge (History, Saved queries, Jobs and Row details share one width)
or the console's top edge to resize it; the handle lights up under the pointer. With the keyboard, Tab to the handle
and use the arrow keys (16 px a step); Home or a double click puts the default size back. The sizes are kept in
the browser. However large you make them, the sidebar stays within 30% of the window's width, a drawer within 34%
and the console within 60% of its height, so the tabs keep room as the window shrinks.

On a phone-sized window the sidebar becomes a drawer (the **Objects** button in the top bar opens it), and the
drawers and the jobs centre cover the screen.

## Zen mode

`toggle_panels` ({{< key "C-d M-0" >}}) hides everything but the tabs; press it again to bring back what was
shown before.

| | Terminal | Web |
|---|---|---|
| Hidden | sidebar, console, row-detail pane, status line | sidebar, console, status line |
| Kept | tab bar, the tab, top bar | tab bars, the tab, row details; the top bar appears in place of the sidebar |
| Messages | take the right side of the top bar | toast, as usual (`Panels hidden: C-d M-0 brings them back`, then `Panels shown`) |

The individual toggles still work while in zen: {{< key "C-d 0" >}} (`toggle_sidebar`),
{{< key "C-d C-c" >}} (`toggle_console`) and {{< key "C-d Space" >}} (`toggle_row_detail`). In the terminal,
leaving zen restores the panes as they were when you entered it.

{{< ui tui="workspace-zen" web="workspace-zen" >}}Zen mode on the `orders` table: the top bar, the tab bar and the grid are left.{{< /ui >}}

## Mouse in the terminal

The terminal UI turns on mouse reporting, so the wheel and clicks reach it. Hold {{< key "Shift" >}} while
dragging to select text with your terminal as usual.

| Action | What happens |
|---|---|
| Wheel | Three presses of ↑ or ↓ in the pane under the pointer, or in the open dialog (a horizontal wheel moves one column). The focus stays where it is. The console scrolls only while it has the focus. |
| Click in the sidebar | Selects the row and focuses the sidebar; a click on the row that is already selected opens it. |
| Click on a tab in the tab bar | Shows that tab. |
| Click on a result tab | Shows that statement's result. |
| Click in a data grid, a query result, or the Structure or Index view | Moves the cursor to the cell. |
| Click a view name at the bottom of a table tab | Shows that view (Data, Structure, Index, DDL, Json, Tree). |
| Click in the Tree view | Moves the cursor to the line; a double click folds or unfolds it. |
| Click in the filter bar | Moves the cursor to the field; a double click applies the filters. A click in the rows takes the focus back. |
| Click in a split pane | Focuses the pane, then does what the click does there. |
| Click a column header | Sorts by that column, ascending; a second click sorts descending and a third removes the sort. |
| Drag a header edge | Resizes the column; the width is saved for that table. |
| Drag a pane edge | Resizes the sidebar, the row-detail pane or the console; a double click resets it (see [Size](#size)). |
| Double-click a cell | Same as {{< key "Enter" >}}: edit the cell, or quick look on a read-only grid. In the Structure and Index views it edits the cell, switches `YES` and `NO`, or opens the form. |
| Click in a SQL editor | Places the cursor (with a split editor, also focuses the editor you clicked). |
| Click in the console or the row-detail pane | Focuses it and selects the line or the field; a double click on a field opens it. The row-detail pane takes the focus only when the tab has rows to show. |
| Right click | Opens the menu for what is under the pointer: an object in the sidebar, the console, a tab in the tab bar, a column header (column menu), the filter bar, a grid cell (cell menu), a row of the Structure or Index view (row menu) or a query result (result menu). |

In a dialog and on the [connection list](../../connections/connection-list/):

| Action | What happens |
|---|---|
| Click a connection | Moves the cursor to it; a double click connects and a right click opens its menu. |
| Click an engine tile | Filters the list to that engine, or shows **All** again. |
| Click an item of a menu or a list | Moves the cursor to it and runs nothing: a double click is {{< key "Enter" >}} on it. This covers menus and pickers, Open Anything, the background jobs, the processes, the users, the metrics boards and the panels of a board, Settings, the themes, the key bindings and the JSON tree in quick look. |
| Right-click a job or a process | Opens its menu. |
| Click a field of a form | Moves the cursor to it. A click on `[ ]` ticks the box and one on `‹` or `›` changes a choice. |
| Click in a checklist | Moves the cursor to the row; a click on `[ ]` ticks it. A double click on a name applies the list, as {{< key "Enter" >}} does. |
| Click a button of a question | Answers it: a dialog that asks for a name still needs the name typed first. |
| Click a key in the dialog's frame | {{< key "Esc" >}} closes the dialog; {{< key "Enter" >}} sends a form or applies a checklist. The other keys there are only named. |
| Click in the cell editor or the trigger editor | Places the cursor. |
| Click beside a dialog | Nothing: it neither closes the dialog nor reaches the page behind it. |

The lock screen takes no clicks, and the ER diagram has no cursor to move. Two clicks count as a double
click when they land on the same cell within 450 ms. The web UI is a normal web page: every control is clickable, and right click opens
the same menus, with related entries of a long menu folded into submenus.

## Themes

Both UIs take their colours from `[theme]`: a built-in palette by `name` (`dark`, `light`, `auto`,
`silver-dark`, `jade-dark`, `polaris-dark`, `sunset-dark`, `sunset-light`), a theme file, and
`[theme.colors]` overrides for single keys such as `accent`, `sidebar_bg`, `tabs_bg` or `window_bg`. `auto`
follows the terminal's background in the terminal and `prefers-color-scheme` in the browser. Any Ghostty
theme works too. A connection, tag or sidebar item coloured with one of the preset colours (red, orange, amber,
green, teal, cyan, blue, purple, pink, grey) is drawn in the theme's own colour of that name, so it changes with
the theme; a colour code you typed yourself stays as it is. See [Themes](../../configuration/themes/).

## Settings

| Setting | Effect |
|---|---|
| `[general] hints` | The actions shown in the terminal status line, in order (terminal only). |
| `[web] toolbar` | The buttons of the web top bar and sidebar (web only). |
| `[general] show_connection_name`, `show_database_name` | What a workspace is called in the workspace list and the web switcher: the connection name, the database name, or both (the default when neither or both are set). |
| `[theme]` | Colours; see above. |

See the [settings reference](../../configuration/settings-reference/).
