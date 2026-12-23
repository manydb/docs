---
title: Result modes
description: Replace the result tabs on each run or append to them, stop a run at the first error, name results in the SQL, and read the summary of a long run.
weight: 40
---

These settings decide what a run does to the [result tabs](../results/): whether the old ones go, what
happens after an error, and what you see when a script has hundreds of statements.

## Tabs or append

`result_mode` in `[editor]`:

| Value | On each run |
| --- | --- |
| `tabs` (default) | the tabs of the last run are replaced |
| `append` | the new tabs are added after the ones that are there |

In `tabs` mode, [pin](../results/#pinning-a-result) a result to keep it through the next runs.

## After an error

By default every statement of a run is tried, and the tab of a failed one is shown when the run ends. Set
`return_on_error = true` to stop at the first error; the statements after it are not run.

A `USE`, `SET ROLE` or `SET search_path` that fails always stops the run, because the rest would go to the wrong tables.
The message says how many statements were not run.

{{< callout type="info" >}}
Neither value undoes what ran before the error. Put `BEGIN` and `COMMIT` in the script when it must be all
or nothing (see [One connection for a transaction](../query-tab/#one-connection-for-a-transaction)).
{{< /callout >}}

## Name a result

A comment above a statement names its tab:

```sql
-- name: Top customers
SELECT customer_id, sum(total) FROM orders GROUP BY 1 ORDER BY 2 DESC LIMIT 10;

-- name: Orders today
SELECT count(*) FROM orders WHERE created_at >= current_date;
```

`-- label:` and `-- tab:` do the same.

## Long runs

A run of more than 100 statements does not open a tab for each. It keeps one tab, **Summary**, and the rows
of the statements are not shown. The tab says:

| | Terminal | Web |
| --- | --- | --- |
| Statements that ran | yes, with the total | yes, and how many did not run |
| Failed | yes | yes |
| Rows returned, rows affected | yes | yes |
| Errors | the first one | the first five |

Each error has the number of its statement. To see the rows of one statement, put the cursor on it and run
it alone.

## Settings

In `[editor]` (see the [settings reference](../../configuration/settings-reference/)): `result_mode`,
`return_on_error`.
