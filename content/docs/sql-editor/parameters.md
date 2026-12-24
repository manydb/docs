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

{{< key "C-d M-v" >}} runs the selection when there is one, else the statement at the cursor, or every statement
with `run_default = "all"`. It asks for the parameters of what it runs, and safe mode asks its questions as for
any other run.

Without either, a statement goes to the server as you wrote it. When the server refuses it because of the parameter, a line
under its message names the parameter, the key and the setting. An error about something else, such as a missing table,
stands alone.

{{< key "C-d M-v" >}} looks for parameters in the format of the settings first, then in the [other formats](#formats).

[Explain](../explain/) asks for the values too. It starts from the format and the values you last ran the statement with.

The dialog is called **Variables** in the terminal and **Query parameters** in the browser. It has one
field for each name, however often the name occurs, also when several statements run together: they share the
value. A `?` has no name, so [each one has its own field](#several-statements). In the terminal the first field is the format, and
{{< key "Enter" >}} runs.

When what would run has none, the terminal says `no parameters in the statement at the cursor (format: colon)` and
the browser `No query parameters in the statement at the cursor`: none of the formats found any.

## Formats

`param_format` sets how a parameter is written:

| Format | In the query |
| --- | --- |
| `colon` (default) | `:name` |
| `dollar` | `$name` |
| `at` | `@name` |
| `brace` | `${name}` |
| `mustache` | `{{name}}` |
| `question` | `?`, filled by position: the first of the run is `1`, the second `2` |

A name starts with a letter or `_`. The colons of the language are not taken for parameters:
casts such as `total::int` and `'2026-01-31'::date`, CockroachDB's `0:::INT8`, slices `a[1:2]`, paths `src:name`,
`x := 1`, and `:new.id` in an Oracle trigger. In `a[:i]` the `:i` is a parameter; for a slice up to the column `i`, write
`a[: i]` or `a[1:i]`.

With `question`, PostgreSQL's operators `?`, `?|` and `?&` for JSON keys are no parameters when a text, an array, a bracket or
another `?` follows: `data ? 'city'`, `data ? ?`. In front of a column name (`data ? k`) the `?` is taken for a parameter.

### Several statements

When several statements run together, a name is one parameter for all of them and a `?` belongs to its statement:

| In the editor | The dialog asks for | Runs with |
| --- | --- | --- |
| `INSERT INTO a VALUES (:n); INSERT INTO b VALUES (:n);` | `n` | the same value in both |
| `INSERT INTO a VALUES (?); INSERT INTO b VALUES (?);` | `1` under the first statement, `2` under the second | a value of its own in each |

When you run one statement of these alone, its first `?` is `1`.

## What is sent

A value is data. manydb writes it into the statement as a literal of the engine's own language, so whatever
you type arrives as you typed it and never runs as code. You do not type the quotes.

On engines with SQL, CQL, PartiQL or InfluxQL:

| You type | It becomes |
| --- | --- |
| `42`, `3.5` | the number as it is; a negative one in parentheses, `(-5)` (in CQL without them) |
| the same on PostgreSQL beside `=`, `<>` or in an `IN` list | in quotes, `'42'`, which PostgreSQL reads as the type of the other side: a number for a number column, a text for a text column |
| `1.10`, `0.00001` | the number, with the digits you typed. On SQLite, ClickHouse, Oracle and DynamoDB, which would make another text of it (`1.1`, `1.0e-05`), it is text: `'1.10'` |
| `NULL` | `NULL` |
| `Portugal` | `'Portugal'` |
| `O'Brien` | `'O''Brien'`, or with the escape the engine uses |
| `007`, `+4915112345`, `-0`, or a number longer than 15 characters | text, `'007'`, so that no character is lost |
| `1e3`, `1,000`, `NaN`, `true`, `2026-01-31` | text, with the characters you typed |

A number column reads such a text as the number it is; an engine that never does that (BigQuery) refuses
it with a message. Right beside `+`, `-`, `*`, `/` or `%` only a number can
stand, so `price * :rate` gets `1.10` as a number on every engine. In other places you can say it yourself:
`CAST(:v AS REAL)`. DynamoDB and Cassandra have no such cast, see below.

### DynamoDB and Cassandra

These two never compare a text with a number: the key `"42"` is found by `'42'` and not by `42`. So the type of the column
decides before the look of the value, where manydb knows it:

| Engine | The type is known for | You type | It becomes |
| --- | --- | --- | --- |
| DynamoDB | the keys of the table and of its indexes | `42` or `00123` for a string key | `'42'`, `'00123'` |
| | | `007` or `1.10` for a number key | `7`, `1.10` |
| Cassandra | every column | `1001` for a `text` column | `'1001'` |
| | | a UUID, `true` | without quotes, for a `uuid` or `boolean` column |

This holds for a value beside a comparison, in `IN` and `BETWEEN`, in the values of an `INSERT` and in the `SET` of an
`UPDATE`. DynamoDB does not say which type another attribute has. For that, both dialogs have a choice for each parameter:
**sent as** in the terminal, **Send … as** in the browser, with *automatic*, *text* and *number*. Pick *text* for a code such
as `42` in an attribute that is no key: DynamoDB finds nothing with the number and does not say why. *Number* also sends
`1.10`, and refuses what is not one. The choice is remembered with the value.

### MongoDB

In a shell statement and in a command document:

| You type | It becomes |
| --- | --- |
| `42`, `-5`, `NULL` | the number, `null` |
| `ObjectId("65f0c0ffee65f0c0ffee65f0")`, `ISODate("2026-01-31")` | that id, that date |
| anything else, `O'Brien`, `C:\temp`, `true`, `{a: 1}`, and also `1.10`, `+5` and `007`, which a number does not keep | a string with exactly that text |

A string never equals a number in MongoDB, so to find the price 3.50 type `3.5`. For another type, write the
constructor in the statement: `NumberLong(:n)`, `NumberDecimal(:price)`, `ObjectId(:id)`, and `String(:code)` for digits
that are a string.

### Redis

On Redis every value is one argument of the command, with its spaces, quotes and line breaks. Numbers and
`NULL` are not special there: `SET greeting :text`.

## Where a parameter can stand

A parameter stands for a value, not for a name or a part of the language. Where it cannot, nothing runs and
the message says why.

| Engine | A parameter can be | It cannot be |
| --- | --- | --- |
| SQL, CQL, PartiQL | a value | a table or column name, a keyword, a part of another text. With `${name}` and `{{name}}` a number can be a part of a name: `sales_${year}` |
| MongoDB | a value in a document, an argument: `find({city: :city})`, `limit(:n)`, `db.getCollection(:name)` | a field name, a method, a collection written as `db.name`, or a part of JavaScript that runs: `$where`, `$function`, `$accumulator`, `eval` |
| Redis | a whole argument; with `${name}`, `{{name}}`, `$name` and `@name` also a part of one: `GET user:${id}` | the command, a subcommand (`CONFIG :what`), the script of `EVAL`. Give a script its values as arguments, `EVAL "…" 1 key :v` |
| Elasticsearch | a value in SQL | anything in a request such as `POST /orders/_search`: its JSON is sent as it is, and manydb does not ask |
| InfluxDB | a value in a query | anything in an `INSERT` in line protocol |

A colon that belongs to the language is not a parameter: `{"active":true}` in MongoDB and `{'active':true}`
in PartiQL, and in Redis the colons inside a key (`user:name`, `*:session`).

{{< callout type="info" >}}
In an aggregation MongoDB itself reads a text that starts with `$` as the name of a field. When a value there
can start with `$`, write `{$literal: :value}`.
{{< /callout >}}

## Remembered values

The values are kept while the connection is open and offered again on the next run.
{{< key "C-d M-V" >}} (`cleanup_variables`) forgets them.

The [history](../history/) of the terminal keeps the statement as you typed it, with the parameter names.
The browser's keeps it with the values filled in, so do not put a secret in a parameter there.

## Details and limits

- Text inside strings, quoted names, regular expressions and comments is never a parameter: `':country'`
  stays as it is, and so does the text between `$$` and `$$`. The setting `params_in_strings` is accepted but
  does nothing yet.

## Settings

In `[editor]` (see the [settings reference](../../configuration/settings-reference/)): `query_params`,
`param_format`.
