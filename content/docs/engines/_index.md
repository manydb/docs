---
title: Engines
weight: 12
---

manydb talks to twenty databases with drivers of its own: PostgreSQL, MySQL, MariaDB, ClickHouse, Cassandra, DynamoDB, Redis, MongoDB, SQL Server, Oracle, Snowflake, BigQuery, libSQL, Turso, Cloudflare D1, Athena, Elasticsearch (and OpenSearch) and InfluxDB, and the local files of SQLite and DuckDB. Five more names are profiles, the same driver with the capabilities that engine really has: CockroachDB, Redshift, Greenplum and Vertica on the PostgreSQL driver, SingleStore on the MySQL driver. Both front ends use the same drivers. What a page says about an engine is true in the terminal and in the browser, unless it says otherwise.

Each page covers the connection fields and defaults, TLS, what the sidebar lists, how rows are paged and counted, how your edits become statements, what the SQL editor accepts, how safe mode reads statements, and the engine's limits.

{{< cards >}}
  {{< card link="capabilities" title="Capability matrix" subtitle="Every feature against every engine, on one page." >}}
  {{< card link="postgresql" title="PostgreSQL" subtitle="Schemas, sequences, types, pinned transactions, server-side read-only." >}}
  {{< card link="mysql" title="MySQL" subtitle="Implicit DDL commits, charset override, generated columns, DELIMITER." >}}
  {{< card link="mariadb" title="MariaDB" subtitle="The MySQL driver plus sequences, UUID and INET types, system-versioned tables." >}}
  {{< card link="clickhouse" title="ClickHouse" subtitle="Native protocol, mutations, USE, server-side BACKUP." >}}
  {{< card link="cassandra" title="Cassandra" subtitle="Keyspaces, partition and clustering keys, ALLOW FILTERING, logged batches." >}}
  {{< card link="dynamodb" title="DynamoDB" subtitle="Regions, Query or Scan, PartiQL, ExecuteTransaction, table specs." >}}
  {{< card link="redis" title="Redis" subtitle="Keys as tables, folders by colon, MULTI/EXEC, stream paging." >}}
  {{< card link="mongodb" title="MongoDB" subtitle="Collections, shell JavaScript, raw filter documents, update documents." >}}
  {{< card link="cockroachdb" title="CockroachDB" subtitle="The PostgreSQL driver with every feature: schema_locked tables, table rebuilds, SHOW CLUSTER QUERIES, server BACKUP." >}}
  {{< card link="sqlite" title="SQLite" subtitle="A local file, opened without a server; triggers, partial indexes, a query plan tree." >}}
  {{< card link="duckdb" title="DuckDB" subtitle="A local file through the duckdb command-line tool; Parquet and CSV files too." >}}
  {{< card link="sqlserver" title="SQL Server" subtitle="Schemas, procedures, GO batches, encryption modes, Azure SQL." >}}
  {{< card link="oracle" title="Oracle" subtitle="Service names and SIDs, PL/SQL blocks, no Oracle client needed." >}}
  {{< card link="snowflake" title="Snowflake" subtitle="The SQL API with an access token or a key pair, warehouses and roles." >}}
  {{< card link="bigquery" title="BigQuery" subtitle="Projects and datasets over the REST API, service accounts, no transactions." >}}
  {{< card link="libsql" title="libSQL and Turso" subtitle="SQLite behind a server, over HTTP with a token; atomic commits." >}}
  {{< card link="d1" title="Cloudflare D1" subtitle="SQLite on Cloudflare, over its REST API with an API token." >}}
  {{< card link="athena" title="Athena" subtitle="SQL over files in S3; workgroups, billed by data read, rows read only." >}}
  {{< card link="elasticsearch" title="Elasticsearch" subtitle="Indices as tables, Json and Tree views, SQL and raw requests; OpenSearch too." >}}
  {{< card link="influxdb" title="InfluxDB" subtitle="InfluxQL on 1.x and 2.x, SQL on 3; line protocol to write a point." >}}
  {{< card link="profiles" title="Profile drivers" subtitle="Redshift, Greenplum, Vertica and SingleStore: what is switched off and why." >}}
{{< /cards >}}
