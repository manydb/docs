---
title: Keyboard
description: Every key of the SQL editor and its results pane, in the terminal and in the browser.
weight: 50
---

Keys written with {{< key "C-d" >}} are actions: press the prefix, then the key. They are the same in both
UIs, and you can [change them](../../configuration/key-bindings/). The other keys belong to the editor or the
results pane and are fixed.

## Actions in the editor

| Key | Action | Does |
| --- | --- | --- |
| {{< key "C-d Enter" >}} | `run_current` | run the selection or the statement under the cursor |
| {{< key "C-d M-Enter" >}} | `run_all` | run every statement, or the selection |
| {{< key "C-d ." >}} | `cancel_query` | cancel the run |
| {{< key "C-d X" >}} | `explain` | show the [plan](../explain/) |
| {{< key "C-d L" >}} | `set_limit` | set the row limit |
| {{< key "C-d C-Space" >}} | `complete` | open autocomplete |
| {{< key "C-d i" >}} | `beautify` | format the SQL |
| {{< key "C-d I" >}} | `uglify` | make the SQL compact |
| {{< key "C-d /" >}} | `toggle_comment` | comment the lines |
| {{< key "C-d M-/" >}} | `block_comment` | comment the selection as a block |
| {{< key "C-d U" >}} | `upper_case` | upper case |
| {{< key "C-d u" >}} | `lower_case` | lower case |
| {{< key "C-d M-u" >}} | `capitalize` | capitalize |
| {{< key "C-d f" >}} | `find` | find |
| {{< key "C-d n" >}} | `find_next` | next match |
| {{< key "C-d N" >}} | `find_prev` | previous match |
| {{< key "C-d M-f" >}} | `find_replace` | find and replace |
| {{< key "C-d M-e" >}} | `use_selection_find` | search for the selection |
| {{< key "C-d M-;" >}} | `jump_to_selection` | scroll to the selection |
| {{< key "C-d D" >}} | `select_next_occurrence` | next occurrence |
| {{< key "C-d C-g" >}} | `select_all_occurrences` | all occurrences |
| {{< key "C-d M-D" >}} | `select_word` | select the word |
| {{< key "C-d M-a" >}} | `select_all` | select everything |
| {{< key "C-d V" >}} | `block_select` | select a rectangle |
| {{< key "C-d v" >}} | `vim_mode` | Vim keys on or off |
| {{< key "C-d M-z" >}} | `fold` | fold the statement |
| {{< key "C-d M-g" >}} | `wrap_lines` | wrap long lines |
| {{< key "C-d M-s" >}} | `invisibles` | show spaces and tabs |
| {{< key "C-d M-v" >}} | `variables` | fill the [parameters](../parameters/) and run |
| {{< key "C-d M-V" >}} | `cleanup_variables` | forget the parameter values |
| {{< key "C-d a" >}} | `add_to_queries` | save as a saved query |
| {{< key "C-d W" >}} | `save_sql_as` | save as a file |

These work in every pane and are useful here:

| Key | Action | Does |
| --- | --- | --- |
| {{< key "C-d e" >}} | `new_query_tab` | new query tab |
| {{< key "C-d z" >}} | `undo` | undo |
| {{< key "C-d Z" >}} | `redo` | redo |
| {{< key "C-d M-x" >}} | `cancel_queries` | cancel what is running |
| {{< key "C-d `" >}} | `toggle_results` | hide or show the results |
| {{< key "C-d M-\"" >}} | `split_down` | second editor in the tab |
| {{< key "C-h" >}} {{< key "C-j" >}} {{< key "C-k" >}} {{< key "C-l" >}} | `focus_left`, `focus_down`, `focus_up`, `focus_right` | move to the pane on that side |

## Typing keys in the terminal

| Key | Does |
| --- | --- |
| Arrows, {{< key "PgUp" >}}, {{< key "PgDn" >}} | move |
| {{< key "C-Left" >}} {{< key "C-Right" >}}, or {{< key "M-b" >}} {{< key "M-f" >}} | a word left, a word right |
| {{< key "Home" >}} | the first letter of the line, then its start |
| {{< key "End" >}} or {{< key "C-e" >}} | the end of the line |
| Shift with a move | select |
| {{< key "C-a" >}} | select everything |
| {{< key "Tab" >}} | indent; on a selection of several lines, all of them |
| {{< key "S-Tab" >}} | outdent |
| {{< key "C-w" >}} or {{< key "M-Backspace" >}} | delete the word before the cursor |
| {{< key "C-c" >}} {{< key "C-x" >}} {{< key "C-v" >}} | copy, cut, paste |
| {{< key "C-z" >}} | undo |
| {{< key "C-y" >}} | redo |
| {{< key "Esc" >}} | drop the selection |

Some terminals keep a few of these for themselves; use the action keys above when one does not arrive.

## Typing keys in the browser

The browser's editor has the usual keys of your system. On top of those:

| Key | Does |
| --- | --- |
| Ctrl+Enter (Cmd+Enter on a Mac) | run the selection or the statement under the cursor |
| Ctrl+Shift+Enter (Cmd+Shift+Enter) | run every statement |
| Shift+Alt+arrows, or drag with Alt held | select a rectangle |

## Actions in the results

| Key | Action | Does |
| --- | --- | --- |
| {{< key "C-d f" >}} | `find` | search the rows |
| {{< key "C-d c" >}} | `copy_rows` | copy the rows |
| {{< key "C-d M-c" >}} | `copy_rows_as` | copy the rows in another format |
| {{< key "C-d C" >}} | `copy_cells` | copy the selected cells |
| {{< key "C-d M-C" >}} | `copy_cells_as` | copy the cells in another format |
| {{< key "C-d M-y" >}} | `copy_column` | copy the column |
| {{< key "C-d M-H" >}} | `column_menu` | open the column menu |
| {{< key "C-d M-m" >}} | `load_more` | load more rows |
| {{< key "C-d g" >}} | `chart` | show a [chart](../charts/) |
| {{< key "C-d i" >}} | `add_row` | add a row |
| {{< key "C-d D" >}} | `duplicate_rows` | duplicate the rows |
| {{< key "C-d Delete" >}} | `delete_rows` | delete the rows |
| {{< key "C-d M-Enter" >}} | `set_value` | set `NULL`, a default or another value |

The last four need a result you can [edit](../results/). The single keys of the results pane, such as
{{< key "/" >}} and {{< key "e" >}}, are in [Results](../results/).

## See also

- [All shortcuts](../../reference/shortcuts/), for every pane.
- [Keybindings](../../configuration/key-bindings/), to change a key.
