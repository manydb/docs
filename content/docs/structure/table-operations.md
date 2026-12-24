---
title: Table operations
description: Truncate, drop, rename, duplicate, import into, export, diagram and the other entries of a table's menu, in both UIs.
weight: 60
---

The table menu opens with {{< key "m" >}} or a right-click on a table in the sidebar, and on the tab in the browser. The entries come from one list shared by both UIs (`internal/menus`), so the two menus match. Entries an engine cannot do are left out.

| Entry | What it does |
|---|---|
| Open, open in new tab | the data grid |
| Open structure ({{< key "C-d )" >}}), Show DDL ({{< key "C-d M-d" >}}) | the structure views; the indexes have a key, {{< key "C-d M-i" >}}, and no entry |
| Truncate ({{< key "C-d M-Delete" >}} in the sidebar) | empties the table; you type its name to confirm |
| Delete… | drops it, with what depends on it when you choose *Cascade* (PostgreSQL and its relatives; Oracle for tables); typed-name confirmation; several marked tables ask for the count |
| Rename | renames the table (the web asks you to reopen the tab) |
| Clone… | clones the table, with or without its rows; the dialog says what is left out: foreign keys, triggers, policies and grants on PostgreSQL, foreign keys and triggers on MySQL, MariaDB and SQLite, everything but the columns on SQL Server, Oracle and DuckDB, a shard key and Atlas Search indexes on [MongoDB](../../engines/mongodb/) |
| Import into this table… | the [import wizard](../../import-export/import/) with the target fixed |
| Export… ({{< key "C-d E" >}}) | the [export dialog](../../import-export/export/) for this table |
| Build a query… | the [query builder](../../sql-editor/query-builder/) with this table |
| Diagram ({{< key "C-d d" >}}) | the [ER diagram](../../tools/er-diagram/) centred on this table |
| Edit triggers ({{< key "C-d M-t" >}}) | see [Views, functions and triggers](../views-functions-triggers/) |
| Copy name, copy DDL | to the clipboard |
| Pin / unpin, add to group | sidebar organisation |

Every destructive entry is previewed and gated by [safe mode](../../safety/safe-mode/); on a `read_only` connection they are refused. The full list per object kind (view, function, sequence, collection, key, schema, database) is in the [menus reference](../../reference/menus/).
