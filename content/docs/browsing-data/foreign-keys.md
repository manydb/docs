---
title: Foreign keys
description: Follow a foreign key from a cell to the row it points to, and come back.
weight: 90
---

With the cursor on a cell of a column that references another table, {{< key "C-d o" >}} (`follow_fk`) opens the referenced table in a new tab, filtered to the row the value points to, with the filter visible in the [filter bar](../filter-bar/) so you can widen it. The same action is in the cell menu of both UIs: **Open the row a foreign key points to**.

Go back with the tab keys or the history actions in [Tabs and workspaces](../../workspace/tabs/). A key of several columns is followed by the column under the cursor only, so the new tab shows every row that has that value in the referenced column; add the other columns in the filter bar to narrow it to one row. On a NULL, or on a column without a foreign key, a message says there is nothing to follow. The complete graph of a schema's keys is drawn by the [ER diagram](../../tools/er-diagram/).
