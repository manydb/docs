---
title: Cells and rows
description: Inline and popover cell editing, NULL and DEFAULT, adding, duplicating, deleting and pasting rows.
weight: 20
---

## Editing a cell

| Action | Terminal | Web |
|---|---|---|
| Edit in place | {{< key "e" >}} on the cell, type, {{< key "Enter" >}} | double-click the cell, or {{< key "Enter" >}}: the cell editor opens |
| Popover editor | {{< key "Enter" >}} opens the cell; JSON is pretty-printed; {{< key "C-s" >}} saves, {{< key "Esc" >}} cancels | the same dialog; {{< key "C-Enter" >}} saves |
| Save and move to the next cell | {{< key "Tab" >}} | {{< key "Tab" >}} in the cell editor |
| Quick look (read-only) | {{< key "Enter" >}} on a cell you do not edit, see [Quick look](../../browsing-data/quick-look/) | Ctrl+click or middle-click the cell, or **Quick look** in its menu |

Typing over a cell replaces its value. Boolean and enum columns offer their values; JSON cells are validated before they become a mark; binary cells open in the hex editor. To set a cell to NULL, an empty string or the column default use [Set Value](../set-value/), so an empty edit is never confused with NULL.

## Rows

| Action | Terminal | Web |
|---|---|---|
| Add a row | {{< key "C-d i" >}} | the **Add row** button or {{< key "C-d i" >}} |
| Duplicate / delete | {{< key "C-d D" >}} / {{< key "C-d Delete" >}} (in a table tab also plain {{< key "Delete" >}}), or the row menu ({{< key "m" >}} or right-click) | the same prefixed keys, the **Duplicate** and **Delete** buttons, or right-click |
| Select a range | hold Shift with the arrow keys or `H` `J` `K` `L` | hold Shift with the arrow keys, or shift-click |
| Duplicate, delete or Set Value on several rows | select a range first | select a range first; the buttons say how many rows they cover |
| Paste rows from the clipboard | {{< key "C-d v" >}} (`paste_rows`) | the same |
| Paste into the selected cells | {{< key "C-d V" >}} (`paste_cells`) | the same |

Text copied from a grid pastes back cell for cell in the same program or browser tab (as Plain, CSV or a whole column), with its commas, line breaks and empty values. Other text is split at tabs, and every line is a row; a value in double quotes may hold tabs and line breaks, as spreadsheets and the browser's own copy write it. Without a tab, Paste rows in the terminal reads it as CSV with the `[csv]` settings, and Paste into cells puts one line in one cell. The terminal removes the `'` that its own copy put before a leading `=`, `+`, `-` or `@`. In the browser the word `NULL` in other text becomes a real NULL, while in the terminal it stays text. A duplicated row leaves a key that the server makes by itself (auto increment, identity, a default such as `gen_random_uuid()`) to the server. Any other key is copied: change it before you commit, or the server refuses the row. On MongoDB and DynamoDB a field that the document does not have stays out of the copy; a field that is null is copied as null. A new row shows the column defaults in place; a column you leave untouched is sent as `DEFAULT`.

The row detail pane ([Row detail](../../browsing-data/row-detail/)) edits one record as a form and can apply the same value to several selected rows.
