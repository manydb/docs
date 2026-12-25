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

SQLite and ClickHouse take a text that is not UTF-8. Both programs show such a text as `\x` and the hex digits of its bytes, for example `\x61ff62`, and you edit it in that form; what you save is a text again, not binary data. A replace leaves these cells alone. A duplicated row, and one that is copied and pasted in the same program or browser tab, has the same bytes. In another program the pasted cell is the text `\x61ff62`.

In SQLite a `BLOB` column can also hold the text `\x00ff`, which looks like the two bytes `00 ff`, and a `TEXT` column can hold bytes. A duplicated row, and one that is copied and pasted in the same program or browser tab, has what the original has: text stays text and bytes stay bytes. Between two programs that is so for `BLOB` columns when you copy more than one cell; bytes from a column of another type arrive there as the text `\x00ff`. `\x` and hex digits that you type into a `BLOB` column are always bytes, unless the cell shows them already.

Inside a ClickHouse array, map or tuple, which a cell shows as JSON, such a text is written `"\u005c\u007861ff62"`. Leave it as it is while you edit the rest of the value, and its bytes stay the same; type other hex digits to change them. Without these escapes, as `"\\x61ff62"`, it is the text `\x61ff62`.

A generated column cannot be edited, because the database computes its value from the other columns: its cells open for reading only, {{< key "Tab" >}} passes over them, and a paste or a replace leaves them as they are.

In the browser a click beside the cell editor closes it; when you have typed something it asks **Discard the changes to this cell?** first. {{< key "Esc" >}} and **Cancel** drop the text without a question.

## Rows

| Action | Terminal | Web |
|---|---|---|
| Add a row | {{< key "C-d i" >}} | the **Add row** button or {{< key "C-d i" >}} |
| Duplicate / delete | {{< key "C-d D" >}} / {{< key "C-d Delete" >}} (in a table tab also plain {{< key "Delete" >}}), or the row menu ({{< key "m" >}} or right-click) | the same prefixed keys, the **Duplicate** and **Delete** buttons, or right-click |
| Select a range | hold Shift with the arrow keys | hold Shift with the arrow keys, or shift-click |
| Mark rows, also ones that are not next to each other | — | the box before the row number, or {{< key "x" >}}; see [Mark rows in the browser](#mark-rows-in-the-browser) |
| Duplicate, delete or Set Value on several rows | select a range first | select a range or mark the rows first; the toolbar says how many rows are meant |
| Paste rows from the clipboard | {{< key "C-d v" >}} (`paste_rows`) | the same |
| Paste into the selected cells | {{< key "C-d V" >}} (`paste_cells`) | the same |

In the terminal your terminal's own paste key (Cmd+V, Ctrl+Shift+V) works in the grid too: it adds rows, or fills the cells from the top left of the selection on when you have selected a range. Use it when the terminal does not let programs read the clipboard; see [Troubleshooting](../../reference/troubleshooting/#pasting-does-nothing).

Text copied from a grid pastes back cell for cell in the same program or browser tab (as Plain, CSV or a whole column), with its commas, line breaks, empty values and NULLs. Rows go from the terminal to the browser, from the browser to the terminal and between two terminals too: both programs write [the same text](../../browsing-data/copy-as/#the-text-of-copied-rows) and read it in the same way. Text is split at tabs, and every line is a row; a value in double quotes may hold tabs and line breaks. Paste rows reads text without a tab as CSV with the delimiter and the quote of the `[csv]` settings, when the table has more than one column and every line has the same number of fields, two at least. In all other cases, and in Paste into cells, text without a tab is one value per line. The `'` is removed that a copy puts before a leading `=`, `+`, `-` or `@`. In tab-separated text and in Paste into cells the word `NULL` is a real NULL, and `"NULL"` in double quotes is the text. In text that is read as CSV the word of `[csv] null_as` without quotes is a NULL, when it is set; an empty field is an empty text ([why](../../browsing-data/copy-as/#the-text-of-copied-rows)). When you paste more than one line with Paste rows and the first line is the names of the grid's columns, as in a copy as **CSV with Header**, that line is not a row and is left out. A duplicated row leaves a key that the server makes by itself (auto increment, identity, a default such as `gen_random_uuid()`) to the server. Any other key is copied: change it before you commit, or the server refuses the row. Hidden columns are copied too: the page is read again with all of its columns first, and when a row has changed on the server since, nothing is copied and a message says so. On MongoDB and DynamoDB a field that the document does not have stays out of the copy; a field that is null is copied as null. A new row shows the column defaults in place; a column you leave untouched is sent as `DEFAULT`.

### Where a new row stands

A copy stands right under its original, so you can compare the two and change the copy at once. Copies of several rows stand together under the last of them. An added or pasted row stands under the row with the cursor. The cursor goes to the new row, or to the first of several.

This is only the place until you commit. The rows are then read again, and the new row stands where the table's order puts it, which can be another page. The cursor goes there with it when the new row's key is known from what you typed; when the server made the key, or the row is on another page, the cursor goes back to the row that the new one stood under.

### Mark rows in the browser

In a table whose rows can be changed, a box stands before each row number. It shows under the pointer, and once one row is marked all boxes show (on a touch screen they always do). The terminal and query results have no boxes: select a range there.

| To | Do this |
|---|---|
| Mark or unmark a row | click its box, or press {{< key "x" >}} on the row with the cursor |
| Mark every row from the last one marked | shift-click a box |
| Mark all rows of the page | click the box in the header |
| Clear the marks | {{< key "Esc" >}}, or **✕** beside `2 marked` in the toolbar |

While rows are marked the toolbar shows how many, and **Set value…**, **Duplicate** and **Delete** work on exactly those rows. So do the keys and the cell menu, **Copy rows** included; a selected range counts again when no row is marked. The changes are staged like any others, and the rows stay marked. The marks are gone when the rows load again: after a reload, another page, a new sort or filter, and Send changes.

The row detail pane ([Row detail](../../browsing-data/row-detail/)) edits one record as a form and can apply the same value to several selected rows.
