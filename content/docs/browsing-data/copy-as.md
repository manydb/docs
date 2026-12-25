---
title: Copy as
description: Copy cells, rows or a column to the clipboard as CSV, TSV, JSON, SQL and other formats, with the CSV settings and the clipboard over SSH.
weight: 100
---

| Action | Key | Name |
|---|---|---|
| Copy the selected cells as… | {{< key "C-d M-C" >}} | `copy_cells_as` |
| Copy rows / cells (results pane) | {{< key "C-d c" >}} / {{< key "C-d C" >}} | `copy_rows`, `copy_cells` |
| Copy rows as… (results pane) | {{< key "C-d M-c" >}} | `copy_rows_as` |
| Copy a whole column | {{< key "C-d M-y" >}} | `copy_column` |

The *as…* picker offers the formats both UIs implement: **Plain Text** (tab-separated, which spreadsheets paste into cells; quotes and NULL are [below](#the-text-of-copied-rows)), **JSON** (an array of objects), **HTML** (a table), **Markdown Table**, **CSV**, **CSV with Header** and **INSERT Statement** (for the current dialect, without computed columns, which an `INSERT` cannot set). CSV follows the `[csv]` settings (`delimiter`, `quote`, `line_break`, `decimal`, `null_as`, `quote_mode`), and a delimiter or decimal mark that would be ambiguous for a spreadsheet is pointed out once.

In **Plain Text**, **CSV** and **CSV with Header**, both UIs put a `'` in front of a value (or column name) that a spreadsheet would run as a formula: one that starts with `=`, `+`, `-`, `@`, a tab or a carriage return. Numbers such as `-42` stay as they are. Pasting into a manydb grid takes the `'` off again, so a copy and paste there does not change a value. SQL output quotes identifiers and literals for the engine, which is why the same copy on MySQL and PostgreSQL differs.

### The text of copied rows

**Copy rows**, **Copy selected cells** and **Plain Text** give this text in both programs, and both read it when you paste. Excel and Google Sheets write and read it in the same way.

| Part | Text |
|---|---|
| Between two cells, two rows | a tab, a line break (`\n`) |
| A value with a tab, a line break or a carriage return in it, or one that starts with `"` | in double quotes, each `"` in it doubled |
| NULL | `NULL` |
| The text `NULL` | `"NULL"` |
| An empty text | nothing |
| Binary | its text as the grid shows it, such as `\x00ff` |
| The text `\x00ff` in a `BLOB` column of SQLite | `\\x00ff`, with one more backslash. A paste into such a column of manydb takes it away again, and the [CSV export](../../import-export/export/#csv) writes the same |
| One value alone | as it is, without quotes or that backslash |

A `\r\n` inside a value stays one. Only when every line break of the text is `\r\n`, as some programs on Windows make them, the paste reads them all as `\n`. A copied row that holds a `\r\n` therefore ends with a line break.

**NULL and an empty text.** In the text above they are always told apart, so use **Copy rows** to take rows from one program to the other. CSV has no NULL of its own: it is written as `[csv] null_as`, which is empty unless you set it.

| Copied as CSV, pasted with Paste rows in another program or window | NULL arrives as | An empty text arrives as |
|---|---|---|
| `null_as` is empty | an empty text (nothing in the file says that it was a NULL, and an empty text is what is written there) | an empty text |
| `null_as` is a word, such as `\N` | NULL; a text that is this word is copied in quotes and stays a text | an empty text |
| the same with `quote_mode = "always"` | the word as a text, because everything is in quotes | an empty text |

A number that CSV wrote with another `decimal` mark is pasted as it is written. In the program that copied the rows nothing of this matters: it pastes the cells it has kept.

The terminal copies with the tool of the system (`pbcopy`, `wl-copy`, `xclip`, `clip`). Over SSH, with `MANYDB_OSC52=1`, or when there is no such tool, it uses OSC 52, which your own terminal turns into a clipboard write; see [Copying does not reach my clipboard](../../reference/troubleshooting/#copying-does-not-reach-my-clipboard). The browser uses the clipboard API, which needs a secure context or `localhost`.
