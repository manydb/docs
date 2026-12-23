---
title: Set Value
description: Set a cell, or a column of every selected row, to NULL, EMPTY, DEFAULT, a literal, an expression, a date or a file.
weight: 30
---

Set Value is the one dialog for values you cannot type into a cell. Open it from the cell's menu ({{< key "m" >}} or right-click), or with {{< key "C-d M-Enter" >}} (`set_value`) in a table tab or an editable result. While rows are [marked](../editing-cells-and-rows/#mark-rows-in-the-browser) the browser also has a **Set value…** button in the toolbar.

{{< ui tui="editing-set-value" >}}The Set Value dialog.{{< /ui >}}

The terminal shows a list, the browser a dialog with a field or a button for each choice:

| Terminal | Web | What is sent |
|---|---|---|
| — (type over the cell) | **Value**, then {{< key "Enter" >}} or **Set value** | the text, quoted for the column type |
| **NULL** | **NULL** | `NULL` |
| **DEFAULT** | **DEFAULT** | the column default, the sequence's next value for serial and identity columns |
| **EMPTY** | **EMPTY** | the empty string `''` |
| **NOW()** (not in a query result) | **NOW()** | the server's current time |
| **Advanced…** | **gen_random_uuid()** (PostgreSQL) | a new UUID for each row |
| **Date picker…**: type a date and, if you want, a time | **Date**, then **Set date** | the date or timestamp as text, `2026-10-28 13:04:05` |
| **Add a file…**: type its path | **File** | the file's bytes, for binary columns |
| **Advanced…** | **Advanced**, then **Use expression** | an expression sent verbatim, for example `now()` or `price * 1.1`; the preview shows it unquoted |
| **Advanced…** | **Sequence**, then **Use nextval** (PostgreSQL, when the schema has sequences) | `nextval('…')` of the sequence you pick |

The browser asks before it takes an expression (**This expression is sent to the database as unescaped SQL. Use it?**), except for plain ones such as `now()` and `gen_random_uuid()`.

{{< ui tui="editing-set-value-date" >}}The date picker.{{< /ui >}}

The choice applies to one column of every selected row, so a column can be cleared or reset for a block of rows in one step. It is the column the cursor is in. In a table tab of the browser, **Column** in the dialog picks another one, and the dialog says how many rows it sets (`Sets it in 2 rows`). When rows were only marked and no cell has the cursor, it starts on the first column that is not part of the primary key.

The result is an ordinary pending mark: review it with {{< key "C-d P" >}} and commit with {{< key "C-d s" >}}.
