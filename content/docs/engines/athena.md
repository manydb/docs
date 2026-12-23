---
title: Athena
description: Query files in S3 through Amazon Athena with manydb. How to sign in, what is billed, and what is read only.
weight: 109
---

Athena (`driver = "athena"`) runs SQL over files in S3. The tables come from the AWS Glue catalog. manydb reads them; it does not edit rows.

```toml
[[connection]]
name = "logs"
driver = "athena"
database = "weblogs"
options = { region = "eu-west-1", workgroup = "primary", output_location = "s3://my-bucket/athena/" }
```

As a URL: `athena:///weblogs?region=eu-west-1&workgroup=primary`.

## Sign in

- **User** and **Password** are an access key id and its secret. For temporary credentials write the password as `secret:session-token`.
- Leave both empty to use the default AWS chain: environment variables, `~/.aws`, SSO or an instance role. The option `profile` picks a profile.
- **Host** stays empty. Set it only for another endpoint, such as a VPC endpoint.

| Option | Meaning |
|---|---|
| `region` | the AWS region; without it, the region of your AWS configuration |
| `workgroup` | the workgroup; without it, `primary` |
| `output_location` | where Athena writes results (`s3://…`); needed when the workgroup sets none |
| `catalog` | the data catalog; without it, `AwsDataCatalog` |

## What works

- Databases, tables and views, columns and partition keys, the table's DDL.
- Browsing with filters, sorting and paging. A filter value is written as a literal of the column's type. Sort by a column that tells the rows apart before you page: Athena has no keys, and without an order the rows of a page can change from one query to the next.
- The SQL editor, including `CREATE TABLE AS`, `INSERT INTO` and other DDL. The message under a result says how much data the query read.
- Cancel stops the query at Athena.
- **Explain** shows the plan as text.
- Export.

## Details and limits

{{< callout type="warning" >}}
Athena bills every query by the data it reads, and opening a table is a query. manydb does not count the rows of a table by itself: ask for the exact count when you want it.
{{< /callout >}}

- **Tested against a recorded protocol, not a live account.**
- **Rows are read only.** There is no cell editing, import, bulk update or fake data, and no structure editor. Write with SQL in the editor.
- An export reads 100,000 rows per query, and each query is billed. For a very large table, `UNLOAD` in the editor is cheaper.
- `read_only = true` is checked by manydb. An IAM policy without write access is the stronger guard.
- No transactions, indexes, triggers, process list, user management or backup.
