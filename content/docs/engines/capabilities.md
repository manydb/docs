---
title: Capability matrix
description: Which manydb features work on which database engine, in the terminal and in the browser, and why some are missing.
weight: 10
---

manydb runs one engine for both front ends, so a feature works the same in the terminal and in the browser. What varies is the database. Each driver declares a set of capabilities, and both UIs use them to hide what an engine cannot do: a sidebar group, a structure tab, a menu entry. This page lists them side by side. The engine pages explain each entry in detail.

Twenty-five drivers are compiled in. Twenty are written for their own database. Five are *profiles*: the PostgreSQL or MySQL driver under another name. Four of them switch some capabilities off (see [Profile drivers](../profiles/)); CockroachDB keeps all of them (see [CockroachDB](../cockroachdb/)).

The tables come in four parts: the first eight engines, the profiles, the engines reached over HTTP ([libSQL and Turso](../libsql/), [Cloudflare D1](../d1/), [Athena](../athena/), [Elasticsearch](../elasticsearch/), [InfluxDB](../influxdb/)), and six engines that share one session implementation: [SQLite](../sqlite/), [DuckDB](../duckdb/), [SQL Server](../sqlserver/), [Oracle](../oracle/), [Snowflake](../snowflake/) and [BigQuery](../bigquery/).

## Data and objects

✓ supported · – not offered · notes in brackets.

| Feature | PostgreSQL | MySQL | MariaDB | ClickHouse | Cassandra | DynamoDB | Redis | MongoDB |
|---|---|---|---|---|---|---|---|---|
| Browse rows in a grid | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ (Query or Scan) | ✓ (one key at a time) | ✓ |
| Edit rows (pending changes, preview, commit) | ✓ | ✓ | ✓ | ✓ (mutations) | ✓ (full key needed) | ✓ | ✓ (not streams or JSON keys) | ✓ |
| Json and Tree views ({{< key "C-d J" >}} {{< key "C-d T" >}}) | – | – | – | – | – | ✓ | ✓ | ✓ |
| Structure editor (columns) | ✓ | ✓ (reorder too) | ✓ (reorder too) | ✓ (reorder too) | ✓ (add, drop, rename key columns) | key attributes only | – | – |
| Index editor | ✓ | ✓ | ✓ | – | ✓ (one column, SAI) | ✓ (GSI; LSI at create) | – | read-only list |
| Foreign key editor | ✓ | ✓ | ✓ | – | – | – | – | – |
| Triggers | ✓ | ✓ | ✓ | – | ✓ (Java classes) | – | – | – |
| Views | ✓ | ✓ | ✓ | ✓ | – | – | – | ✓ |
| Materialized views | ✓ | – | – | ✓ | ✓ | – | – | – |
| Functions | ✓ | ✓ | ✓ | – | ✓ (and aggregates) | – | – | – |
| Procedures | ✓ | ✓ | ✓ | – | – | – | – | – |
| Sequences | ✓ | – | ✓ | – | – | – | – | – |
| Types | ✓ (enum, domain, composite) | – | – | – | ✓ (user types) | – | – | – |
| Schemas | ✓ | – | – | – | – | – | – | – |
| Switch database ({{< key "C-d k" >}}) | database | database | database | database | keyspace | region | db index | database |
| Create / drop database | ✓ / ✓ | ✓ / ✓ | ✓ / ✓ | ✓ / ✓ | ✓ / ✓ (keyspace) | – | – / FLUSHDB | ✓ / ✓ |
| Rename database | ✓ | – | – | ✓ (Atomic only) | – | – | – | – |

| Feature | Redshift | Greenplum | Vertica | SingleStore | CockroachDB |
|---|---|---|---|---|---|
| Based on | PostgreSQL | PostgreSQL | PostgreSQL | MySQL | PostgreSQL |
| Browse and edit rows | ✓ | ✓ | SQL editor only | ✓ | ✓ |
| Structure editor | ✓ | ✓ | create only | ✓ | ✓ (reorder too, by rebuilding the table) |
| Index editor and Index tab | – | ✓ | – | ✓ | ✓ |
| Foreign key editor | ✓ | ✓ | – | – | ✓ |
| Triggers | – | ✓ | – | – | ✓ (created after the commit) |
| Views / materialized views | ✓ / – | ✓ / ✓ | – / – | ✓ / – | ✓ / ✓ |
| Functions, procedures | ✓ | ✓ | – | ✓ | ✓ |
| Sequences, types | ✓ | ✓ | – | – | ✓ |
| Schemas | ✓ | ✓ | – | – | ✓ |

| Feature | SQLite | DuckDB | SQL Server | Oracle | Snowflake | BigQuery |
|---|---|---|---|---|---|---|
| Browse and edit rows | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Structure editor (columns) | ✓ (add, rename, drop) | ✓ | ✓ | ✓ | ✓ | ✓ |
| Index editor | ✓ | ✓ | ✓ | ✓ | – | – |
| Foreign keys | shown, set at create | shown, set at create | ✓ | ✓ | ✓ | ✓ (not enforced by BigQuery) |
| Triggers | ✓ | – | ✓ | ✓ | – | – |
| Views / materialized views | ✓ / – | ✓ / – | ✓ / – | ✓ / ✓ | ✓ / ✓ | ✓ / ✓ |
| Functions, procedures | – | – | ✓ | ✓ | – | – |
| Sequences | – | ✓ | ✓ | ✓ | ✓ | – |
| Schemas | – | ✓ | ✓ | ✓ (users) | ✓ | ✓ (datasets) |
| Rename database | – | – | ✓ | – | ✓ | – |

| Feature | libSQL, Turso | Cloudflare D1 | Athena | Elasticsearch | InfluxDB |
|---|---|---|---|---|---|
| Browse rows | ✓ | ✓ | ✓ | ✓ | ✓ (newest first) |
| Edit rows | ✓ | ✓ | – | ✓ (indices, not aliases) | – (`INSERT` line protocol) |
| Bulk update, fake data | ✓ | ✓ | – | fake data only | – |
| Json and Tree views | – | – | – | ✓ | – |
| Structure editor, table designer | ✓ (add, rename, drop) | ✓ (add, rename, drop) | – | – | – |
| Index editor, triggers | ✓ | ✓ | – | – | – |
| Foreign keys | shown, set at create | shown, set at create | – | – | – |
| Views | ✓ | ✓ | ✓ | aliases and data streams | – |
| Truncate, drop | ✓ | ✓ | – (SQL in the editor) | ✓ | – (InfluxQL in the editor) |
| Switch database | – | ✓ | ✓ | – | ✓ |
| Create / drop database | – | – | – | – | – |

## Tools

| Feature | PostgreSQL | MySQL | MariaDB | ClickHouse | Cassandra | DynamoDB | Redis | MongoDB |
|---|---|---|---|---|---|---|---|---|
| Process list ({{< key "C-d ." >}}) | ✓ | ✓ | ✓ | ✓ | – | – | ✓ (clients) | ✓ (currentOp) |
| User management ({{< key "C-d u" >}}) | ✓ | ✓ | ✓ | – | – | – | – | – |
| Backup ({{< key "C-d b" >}}) | `pg_dump` | `mysqldump` | `mariadb-dump` | server `BACKUP` | – | – | `redis-cli --rdb` | `mongodump` |
| Restore ({{< key "C-d B" >}}) | `pg_restore` / `psql` | `mysql` | `mariadb` | server `RESTORE` | – | – | – (copy the RDB file) | `mongorestore` |
| Explain ({{< key "C-d X" >}}) | JSON plan tree | JSON plan tree | JSON plan tree | text plan | – | – | – | – |
| Import | ✓ (on conflict update) | ✓ (on conflict update) | ✓ (on conflict update) | ✓ | ✓ | ✓ | ✓ | ✓ |
| Export | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Search in database ({{< key "C-d /" >}}) | ✓ (all schemas too) | ✓ | ✓ | ✓ | – (no any-column filter) | ✓ (Scan) | ✓ | ✓ |
| ER diagram ({{< key "C-d d" >}}) | ✓ with FK lines | ✓ with FK lines | ✓ with FK lines | tables only | tables only | tables only | every key as a table | collections only |
| Schema diff | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | – | – |

| Feature | Redshift | Greenplum | Vertica | SingleStore | CockroachDB |
|---|---|---|---|---|---|
| Process list | – | ✓ | – | ✓ | ✓ (`SHOW CLUSTER QUERIES`) |
| User management | ✓ | ✓ | – | ✓ | ✓ (no column grants) |
| Backup / restore | – | – | – | – | server `BACKUP` / `RESTORE` |
| Explain | text plan | JSON plan tree | text plan | text plan | plan tree |
| Import on conflict update | – | – | – | ✓ | ✓ |

| Feature | SQLite | DuckDB | SQL Server | Oracle | Snowflake | BigQuery |
|---|---|---|---|---|---|---|
| Process list | – | – | ✓ | – | – | – |
| User management | – | – | – | – | – | – |
| Backup / restore | – | – | – | – | – | – |
| Explain | plan tree | plan tree | – | – | text plan | – |

| Feature | libSQL, Turso | Cloudflare D1 | Athena | Elasticsearch | InfluxDB |
|---|---|---|---|---|---|
| Process list, user management, backup / restore | – | – | – | – | – |
| Explain | plan tree | plan tree | text plan | – | text plan |
| Import | ✓ | ✓ | – | ✓ | – |
| Export | ✓ | ✓ | ✓ (each 100,000 rows are a query) | ✓ | ✓ |
| Schema diff | ✓ | ✓ | – | – | – |

## Safety and transport

| Feature | PostgreSQL | MySQL / MariaDB | ClickHouse | Cassandra | DynamoDB | Redis | MongoDB |
|---|---|---|---|---|---|---|---|
| Commit is atomic | ✓ (one transaction) | ✓ (unless the batch has DDL) | – (one statement at a time) | logged batch for up to 100 DML statements | ✓ (ExecuteTransaction, up to 100) | ✓ (MULTI/EXEC under WATCH) | – (one statement at a time) |
| Pinned editor session (`BEGIN` carries over) | ✓ | ✓ | – | – | – | – | – |
| `read_only` enforced by the server | ✓ | ✓ | – | – | – | – | – |
| `read_only` checked by manydb | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Safe mode classifier | SQL | SQL (`/*! */` is code) | SQL | CQL allow-list | PartiQL: only `SELECT` | command allow-list | shell-method allow-list |
| `ssl_mode = prefer` | TLS if offered | TLS if offered, else plain | plain | TLS, no fallback | `https` custom endpoint | plain | plain |
| `verify-identity` | error | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| SSH tunnel and SOCKS5 proxy | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| AWS IAM auth (`iam_auth`) | ✓ | ✓ | – | – | AWS credentials | – | – |

| Feature | SQLite | DuckDB | SQL Server | Oracle | Snowflake | BigQuery |
|---|---|---|---|---|---|---|
| Commit is atomic | ✓ | ✓ | ✓ (unless it creates or drops a database) | ✓ (unless the batch has DDL) | ✓ | – (one statement at a time) |
| Pinned editor session (`BEGIN` carries over) | ✓ | – (one process per call) | ✓ | ✓ | – (one session per request) | – |
| `read_only` | file opened read-only, and checked by manydb | file opened read-only, and checked by manydb | checked by manydb | checked by manydb | checked by manydb | checked by manydb |
| `ssl_mode = prefer` | no network | no network | encrypts the login only | plain | always `https` for an account | always `https` for Google's API |
| SSH tunnel and SOCKS5 proxy | no network | no network | ✓ | ✓ | ✓ | ✓ |

| Feature | libSQL, Turso | Cloudflare D1 | Athena | Elasticsearch | InfluxDB |
|---|---|---|---|---|---|
| Commit is atomic | ✓ | – (one statement at a time) | – | – (one document at a time) | – |
| Pinned editor session (`BEGIN` carries over) | – | – | – | – | – |
| `read_only` | checked by manydb | checked by manydb | checked by manydb | checked by manydb | checked by manydb |
| Without `ssl_mode` | libSQL plain, Turso `https` | always `https` | always `https` for AWS | plain | plain |
| SSH tunnel and SOCKS5 proxy | ✓ | ✓ | ✓ | ✓ | ✓ |

The profile drivers inherit the transport column of their base driver. Vertica has no transactions, so its commits run statement by statement.

{{< callout type="warning" >}}
`read_only = true` is enforced in three layers. PostgreSQL and MySQL-family servers refuse writes themselves. The drivers refuse non-read-only statements before sending them; on ClickHouse, Cassandra, DynamoDB, Redis and MongoDB the session the terminal, the browser and MCP share does it instead. Both UIs also check every batch before asking for a confirmation. On those five engines the check is manydb's classifier alone, so use a database login that cannot write when a crafted statement is a concern.
{{< /callout >}}

## How the UIs use capabilities

- The sidebar shows a group (Views, Materialized views, Functions, Procedures, Sequences, Packages, Triggers, Types) only when the engine has it; `[sidebar] show_functions` (functions and procedures), `show_sequences` and `show_types` hide those on engines that have them. No setting hides packages and triggers.
- The table tab shows the **Index** view ({{< key "C-d M-i" >}}) and the structure editor's index and foreign key sections only where the engine has indexes and foreign keys.
- A context-menu entry with a `cap:` condition (for example **Rename database**) appears only where it holds. The menus come from one list shared by both UIs, so the terminal pickers and the web right-click menus always match.
- **User management** and **Explain** answer with a short message where the engine lacks them: "explain is not available for cassandra", "user management is not supported by redis".
- The "database" word changes with the engine: **keyspace** on Cassandra, **region** on DynamoDB, **db index** on Redis.

## Filter operators per engine

The filter bar ({{< key "C-d f" >}}) offers the operators the engine can run:

| Dialect | Operators |
|---|---|
| PostgreSQL family | `=` `<>` `<` `>` `<=` `>=` `IN` `NOT IN` `IS NULL` `IS NOT NULL` `BETWEEN` `NOT BETWEEN` `LIKE` `ILIKE` Contains, Not contains, Has prefix, Has suffix |
| DuckDB, Snowflake, InfluxDB 3 | the same |
| MySQL family, ClickHouse, MongoDB, SQLite, SQL Server, Oracle, BigQuery, libSQL, Turso, Cloudflare D1, Athena, Elasticsearch | the same without `ILIKE` |
| Redis | `=` `<>` `LIKE` Contains, Not contains, Has prefix, Has suffix: filters run in memory on text |
| Cassandra (CQL) | `=` `<` `>` `<=` `>=` `IN` `LIKE` |
| InfluxDB 1.x and 2.x (InfluxQL) | the MySQL list without `LIKE`, `IS NULL`, `IS NOT NULL` and `NOT BETWEEN`; Contains, Has prefix and Has suffix are regular expressions |
| DynamoDB (PartiQL) | everything except `LIKE`, `ILIKE` and Has suffix |

Contains, Has prefix and Has suffix are case-insensitive on the engines with `ILIKE` in this table, on Elasticsearch and on MongoDB (a case-insensitive regex). On MySQL they follow the column's collation. On ClickHouse and Redis they are case-sensitive.
