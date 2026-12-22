---
title: Query parameters
description: Put named or positional parameters in a query, fill them in the Variables dialog on each run, and choose the format that marks them.
weight: 30
---

A parameter is a gap in a query that you fill when you run it. Write `:country` instead of a value, and
manydb asks for the country on each run and remembers your last answer.

```sql
SELECT id, name, email
FROM customers
WHERE country = :country AND created_at > :since;
```

## How to use it

Parameters are off by default, because `:name` and `?` mean something else in some SQL. There are two ways
to run with them:

| | Terminal | Web |
| --- | --- | --- |
| Ask on every run | set `query_params = true` in `[editor]` | the same setting |
| Ask this time only | {{< key "C-d M-v" >}} (`variables`) | {{< key "C-d M-v" >}} |

The dialog is called **Variables** in the terminal and **Query parameters** in the browser. It has one
field for each name, however often the name occurs. In the terminal the first field is the format, and
{{< key "Enter" >}} runs.

When the text has none, the terminal says `no parameters in the editor (format: colon)` and the browser
`No query parameters in the text`. Check the format first when you see this.

## Formats

`param_format` sets how a parameter is written:

| Format | In the query |
| --- | --- |
| `colon` (default) | `:name` |
| `dollar` | `$name` |
| `at` | `@name` |
| `brace` | `${name}` |
| `mustache` | `{{name}}` |
| `question` | `?`, filled by position: the first is `1`, the second `2` |

A name starts with a letter or `_`. PostgreSQL casts such as `total::int` are not taken for parameters.

## What is sent

manydb writes the values into the statement as literals:

| You type | It becomes |
| --- | --- |
| `42`, `3.5` | the number as it is; a negative one in parentheses, `(-5)` |
| `NULL` | `NULL` |
| `Portugal` | `'Portugal'` |
| `O'Brien` | `'O''Brien'` |
| `007`, or a number longer than 15 characters | text, `'007'`, so that no digit is lost |

You do not type the quotes. A value cannot stand for a table or column name, because text is always quoted.

## Remembered values

The values are kept while the connection is open and offered again on the next run.
{{< key "C-d M-V" >}} (`cleanup_variables`) forgets them.

The [history](../history/) of the terminal keeps the statement as you typed it, with the parameter names.
The browser's keeps it with the values filled in, so do not put a secret in a parameter there.

## Details and limits

- Text inside strings, quoted names and comments is never a parameter: `':country'` stays as it is. The
  setting `params_in_strings` is accepted but does nothing yet.
- Dollar-quoted text of PostgreSQL (`$$ … $$`) is not recognised, so a function body can appear to have
  parameters. Leave `query_params` off when you run such a script.

## Settings

In `[editor]` (see the [settings reference](../../configuration/settings-reference/)): `query_params`,
`param_format`.
