---
title: Table operations
description: Truncate, drop, rename, duplicate, import into, export, diagram and the other entries of a table's menu, in both UIs.
weight: 60
---

The table menu opens with {{< key "m" >}} or a right-click on a table in the sidebar. The entries come from one list shared by both UIs (`internal/menus`), so the two menus match. Entries an engine cannot do are left out.

| Entry | What it does |
|---|---|
| Open, Open in new tab | the data grid |
| New table… | the [structure editor](../structure-editor/) with an empty table |
| Open structure ({{< key "C-d )" >}}), Show DDL ({{< key "C-d M-d" >}}) | the structure views; the indexes have a key, {{< key "C-d M-i" >}}, and no entry |
| Truncate… ({{< key "C-d M-Delete" >}} in the sidebar) | empties the table; you type its name to confirm |
| Delete… | drops it, with what depends on it when you choose *Cascade* (PostgreSQL and its relatives; Oracle for tables); typed-name confirmation; several marked tables ask for the count |
| Rename… | renames the table. In the browser an open tab of it takes the new name; the terminal closes the tab, and asks first when it has pending changes |
| Clone… | clones the table, with or without its rows; the dialog says what is left out: foreign keys, triggers, policies and grants on PostgreSQL, foreign keys and triggers on MySQL, MariaDB and SQLite, everything but the columns on SQL Server, Oracle and DuckDB, a shard key and Atlas Search indexes on [MongoDB](../../engines/mongodb/) |
| Import into this table… | the [import wizard](../../import-export/import/) with the target fixed |
| Export… ({{< key "C-d E" >}}), Export several tables… | the [export dialog](../../import-export/export/) for this table, or for a choice of tables |
| Build a query… | the [query builder](../../sql-editor/query-builder/) with this table |
| Diagram ({{< key "C-d d" >}}) | the [ER diagram](../../tools/er-diagram/) centred on this table |
| Triggers… ({{< key "C-d M-t" >}}) | see [Views, functions and triggers](../views-functions-triggers/) |
| Copy name | the name goes to the clipboard |
| Copy script: CREATE, DROP, TRUNCATE, SELECT top 100 | the statement goes to the clipboard |
| Pin / unpin, Mark / unmark, Add to group…, Set colour… | [sidebar](../../workspace/sidebar/) organisation |
| New schema…, Drop schema… | see [Schemas and databases](../schemas-and-databases/) |

Every destructive entry is previewed and gated by [safe mode](../../safety/safe-mode/); on a `read_only` connection they are refused. The full list per object kind (view, function, sequence, collection, key, schema, database) is in the [menus reference](../../reference/menus/).
