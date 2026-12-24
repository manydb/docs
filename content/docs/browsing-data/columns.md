---
title: Columns
description: Choose which columns are visible, hide and show them, resize them, and copy a whole column.
weight: 80
---

| Action | Key | Name |
|---|---|---|
| Choose visible columns | {{< key "C-d M-f" >}} | `columns` |
| Hide this column | {{< key "C-d _" >}} | `hide_column` |
| Show all columns | {{< key "C-d +" >}} | `show_all_columns` |
| Column header menu (sort, filter, hide) | {{< key "C-d M-H" >}} | `column_menu` |
| Copy all values of the column | {{< key "C-d M-y" >}} | `copy_column` |

The visible-columns picker lists every column with a checkbox and a search box; the order of the list is the table's order. In the browser it has the focus when a key opened it: the arrow keys and {{< key "Tab" >}} move in it, {{< key "Space" >}} ticks a column, {{< key "Esc" >}} closes it and goes back to the grid. Hidden columns are remembered per table in `state.json`, shared by both UIs, and while a primary key column is hidden the rows [cannot be edited](../../editing-data/pending-changes/#hidden-key-columns). Columns start at the width of their name and first rows; dragging the edge of a header saves the width, also per table ([Column widths](../data-grid/#column-widths)).

The column header menu in the browser opens with a right-click on the header and offers sort ascending and descending, filter on this column, and hide. It also copies the column's name, all its values, or its definition. Sorting by several columns is in [Sorting](../sorting/).
