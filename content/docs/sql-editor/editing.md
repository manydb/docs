---
title: Editing
description: Autocomplete, find and replace, beautify, comments, multiple occurrences, block selection, folding, Vim keys and a second editor in the same tab.
weight: 20
---

The editor completes names from the connected database, formats SQL, and has the usual tools of a code
editor. The terminal and the browser share the same actions and keys; where they behave differently, this
page says so. For a plain list of keys, see [Keyboard](../keyboard/).

## Autocomplete

The list opens while you type. {{< key "C-d C-Space" >}} (`complete`) opens it by hand.

| Key | Does |
| --- | --- |
| {{< key "Down" >}} {{< key "Up" >}} | move in the list |
| {{< key "Tab" >}} | accept the first entry, or the one picked with the arrows |
| {{< key "Enter" >}} | accept the entry picked with the arrows, or the first one when you opened the list by hand. Otherwise it breaks the line and leaves the word as you typed it |
| {{< key "Esc" >}} | close the list |

With `complete_key = "enter"` or `"tab"` only that key accepts, and it always takes the highlighted entry.

It offers, best match first and at most 50 at a time:

- tables, views and functions of the current schema;
- the columns of the tables that the statement names after `FROM`, `JOIN`, `UPDATE`, `INTO` or `TABLE`;
- after a dot, the columns of that table or alias (`c.` in `FROM customers c`), or the tables of that
  schema;
- the keywords of your [saved queries](../saved-queries/), which insert the whole query. A keyword written
  as `snippet:top` is offered as `top`;
- SQL keywords. On Redis, its commands and its keys (a key with blanks or quotes in it is written in quotes);
  on MongoDB, the collections after `db.` and the methods after
  `db.orders.`

You do not need to type the start of a name: `ordit` finds `order_items`.

## Find and replace

| Do | Terminal | Web |
| --- | --- | --- |
| Find | {{< key "C-d f" >}} (`find`) | {{< key "C-d f" >}} |
| Next, previous match | {{< key "C-d n" >}}, {{< key "C-d N" >}} | the same, or the buttons of the search bar |
| Find and replace | {{< key "C-d M-f" >}} (`find_replace`) | {{< key "C-d M-f" >}} |
| Search for the selected text | {{< key "C-d M-e" >}} (`use_selection_find`) | {{< key "C-d M-e" >}} |

The terminal search ignores case, starts again at the top after the last match, and has no regular
expressions. Its replace changes every match at once and says `replaced 3 occurrence(s)`. The browser
opens a search bar in the editor, where you can replace matches one at a time.

## Beautify and uglify

{{< key "C-d i" >}} (`beautify`) lays the SQL out over several lines. {{< key "C-d I" >}} (`uglify`) puts it
on as few as it can. The browser has a button for each. They work on the selection, else on the statement
under the cursor, else on the whole text. MongoDB and Redis have neither, because another case or blank is
another statement there: the keys say `beautify works on SQL editors only`, and the browser shows no buttons.

Both change blanks, line breaks and the case of keywords, never what a statement says. Strings, quoted names
and regular expressions stay as they are, and so does a column that is called like a keyword
(`SELECT left, offset`). `uglify` drops `--` comments. When manydb cannot tell that the result would mean the
same, for example with `GO` lines between SQL Server batches, the text stays as it is.

`indent`, `indent_width`, `indent_type` and `uppercase_keywords` decide what the result looks like.

## Comments and case

| Do | Key |
| --- | --- |
| Comment or uncomment the lines | {{< key "C-d /" >}} (`toggle_comment`) |
| Put a block comment around the selection, or remove it | {{< key "C-d M-/" >}} (`block_comment`) |
| Upper case, lower case, capitalize | {{< key "C-d U" >}}, {{< key "C-d u" >}}, {{< key "C-d M-u" >}} |

The three case actions change the selection. Without one, the terminal changes the word under the cursor;
the browser needs a selection.

## Several places at once

| Do | Terminal | Web |
| --- | --- | --- |
| Next place with the same text: {{< key "C-d D" >}} (`select_next_occurrence`) | jumps to it | adds a cursor there, so you type in both |
| All places: {{< key "C-d C-g" >}} (`select_all_occurrences`) | highlights them until the next key | selects them all, to edit together |
| A rectangle: {{< key "C-d V" >}} (`block_select`) | the arrows stretch it, {{< key "C-c" >}} copies it, {{< key "Delete" >}} cuts it, {{< key "Esc" >}} ends | the arrows stretch it, {{< key "Esc" >}} ends; or drag with Alt held, or Shift+Alt+arrows |

The terminal has one cursor. To change every occurrence there, use find and replace. While a rectangle is
active it shows `[BLOCK]`.

## Fold, wrap, invisible characters

| Do | Key |
| --- | --- |
| Fold the statement under the cursor to one line, or open it | {{< key "C-d M-z" >}} (`fold`) |
| Wrap long lines, or stop | {{< key "C-d M-g" >}} (`wrap_lines`) |
| Show spaces and tabs as `·` and `→` | {{< key "C-d M-s" >}} (`invisibles`) |

A folded statement still runs in full.

## Vim keys

{{< key "C-d v" >}} (`vim_mode`) turns them on and off. In the terminal the mode is shown as `[N]`, `[I]`,
`[V]`, `[VL]` or `[:]`.

The terminal knows this part of Vim:

| | |
| --- | --- |
| Move | `h j k l`, `w b e`, `0 ^ $`, `gg G`, with counts |
| Change | `d c y > <` with a motion or doubled (`dd`), `x D C p u` |
| Insert | `i I a A o O` |
| Visual | `v`, `V`, and `o` to change ends |
| Commands | `:w`, `:q`, `:q!`, `:wq`, `:x`, `:noh`, and `:12` for a line |

`y` and `p` use a register of their own, not the system clipboard. `:w` writes the tab's `.sql` file or
saved query; when it has neither, it asks for a file.

The browser uses a fuller Vim. There `:w` saves to your saved queries, and `:q` refuses to close a tab with
unsaved text until you type `:q!`.

## Two editors in one tab

{{< key "C-d M-\"" >}} (`split_down`), or **Split down** in the browser, puts a second editor under the
first. Both use the same results pane, and a run takes the text of the editor you are in.

In the terminal, {{< key "C-d M-]" >}} and {{< key "C-d M-[" >}} move between the two, and
{{< key "C-d M-\"" >}} again closes the one you are not in. It asks first when that one has text.

{{< callout type="warning" >}}
The text of the second editor comes back after a reload of the page, but `auto_save_tabs` does not save it for the next
connect. Closing the tab asks first when it has text.
{{< /callout >}}

## Settings

In `[editor]` (see the [settings reference](../../configuration/settings-reference/)):

| Setting | For |
| --- | --- |
| `autocomplete`, `complete_key`, `complete_tables`, `complete_functions`, `complete_keywords` | when the list opens, what accepts, what it offers |
| `prefix_schema`, `add_space` | insert `schema.table`; add a space after a table or view |
| `uppercase_keywords` | keywords from completion and beautify in upper case |
| `close_braces` | closing brackets and quotes as you type |
| `indent`, `indent_width`, `indent_type` | indenting and beautify |
| `wrap`, `highlight_current` | how the text is shown |
