---
title: Schema diff
description: Compare two schemas, of one connection or of two connections with the same SQL dialect, and get the CREATE, ALTER and DROP statements that turn the first into the second, as an editor tab, a plan you preview and send, or a pair of up and down migration files.
weight: 60
---

Schema diff compares the structure of two schemas and writes the SQL that makes the first (FROM) look like the
second (TO): new tables, changed columns, indexes, keys and `CHECK` constraints, enum types, and tables to drop. Other objects that differ are named. Use it to bring a staging
schema in line with production, or to see what a migration would have to do. Nothing is sent until you run or send
the statements yourself. The same comparison can be saved as [migration files](#migration-files): an up and a down script.

{{< ui tui="tools-schema-diff" web="tools-schema-diff" >}}Comparing `docs_tools_v1` with `docs_tools_v2` on the demo database.{{< /ui >}}

## How to open it

Schema diff has no default key binding.

| What | Terminal | Web |
| --- | --- | --- |
| Open it | {{< key "C-d p" >}} → **Schema diff** | {{< key "C-d p" >}} → **Schema diff** |
| Bind a key | add `schema_diff = "…"` under `[keys]` in `config.toml` ([key bindings](../../configuration/key-bindings/)) | the same binding applies |

It is for SQL engines; on MongoDB and Redis both UIs say `schema diff is for SQL engines`, on
InfluxDB, Athena and Elasticsearch `manydb cannot change tables on InfluxDB`.

## The form

| Terminal field | Web field | Meaning |
| --- | --- | --- |
| **FROM schema (the SQL runs here)** | **Change schema** | the schema that the statements change; prefilled with the current schema. On an engine without schemas it is the current database. |
| **TO is in** | **to look like** | `this connection`, or another saved connection of the same SQL family (PostgreSQL / CockroachDB, MySQL / MariaDB, or the same driver). The web leaves the choice out when there is no such connection, and does not list connections that ask for their password. |
| **TO schema** | **schema** (**to look like** without other connections) | the schema to copy; empty means the schema the other connection opens in |
| **Include DROP TABLE for tables missing in TO** | **Drop the tables that only the first schema has** | off by default. Off, an editor tab has the drops as comments, and migration files leave those tables alone. The web app's **Plan changes** always has them. |
| **Write** | the buttons **Plan changes**, **Open in editor** and **Migration files…** | what to make of the diff: an editor tab or migration files (both), or a plan to send (web) |

MySQL and MariaDB have no schemas inside a database, so there you compare with another connection, for example
`Shop (MySQL)` with `Shop (MariaDB)`.

Errors you may meet:

- `pick a schema or a connection to compare with`: terminal, same schema on the same connection (or no schemas and
  no other connection).
- `Shop (MariaDB) is not the same SQL dialect as Shop (Postgres)`: the other connection speaks another dialect.
- `pick two different schemas to compare`: web.
- `schema "x" does not exist`: a mistyped schema is refused, because it would look like a schema without tables.
- `timed out after 10 minutes reading the schemas`: terminal, reading both sides took longer than 10 minutes.

## What is compared

For each table on both sides the diff reads the columns (name, type, collation, nullability, default, primary key), the
indexes, the foreign keys, the `CHECK` constraints and, on PostgreSQL, MySQL and MariaDB, the partitions (on PostgreSQL inheritance too), then plans the change through the same planner the
[structure editor](../../structure/structure-editor/) uses:

- tables only in TO are created (a table referenced by another is created first);
- tables in both are altered: added, dropped and changed columns, primary key, indexes, foreign keys;
- tables only in FROM are dropped (a referencing table is dropped before the table it references).

Tables are matched by name. Enum types on PostgreSQL and CockroachDB are compared and planned too, before the tables that need them.

The settings of a table (its comment, storage options, engine, compression, row security) are compared and changed in place where the engine
has a safe statement for it, and so are sequences, domains and other types on PostgreSQL. Views, functions, procedures, triggers and rules are compared,
but no statements are made for them. What differs and is not planned is [named](#what-cannot-be-planned). When nothing differs, the message says what was not compared at all, such as owners and grants.
On engines other than PostgreSQL, CockroachDB, MySQL, MariaDB, SQLite, SQL Server, DuckDB and [ClickHouse](#clickhouse) these objects are compared by name only,
and `CHECK` constraints and triggers not at all.

Foreign keys in
TO that point into TO's own schema are rewritten to point into FROM, so a created table references FROM's tables;
keys into a third schema are kept as they are.

### What cannot be planned

A change that the engine has no safe statement for is left out, and the rest of the schema is still compared. Each one is
named with its reason: in the terminal as a comment above the statements (`-- NOT PLANNED, still to do by hand: orders: …`),
in the web app above the plan (`Not in this plan: orders: …`), in migration files at the top of both. When there is nothing
else to do, the reasons are shown as a message and nothing is planned. A table with a foreign key that needs such a change is left out too.

These are compared and named, and never planned:

| Engine | What | Why |
|---|---|---|
| PostgreSQL | `UNLOGGED` and the access method of a partitioned table | the partitions hold the rows, and each has its own |
| PostgreSQL | the replica identity of a partition, when it uses an index | the server chooses the names of a partition's indexes |
| PostgreSQL | a range or composite type that differs, a domain on another type, a new rule for a domain that an array, a composite type or a range is made of | the server does not change it while a column uses it |
| PostgreSQL | a new range type with a `CANONICAL` function | the function needs the type first |
| PostgreSQL, CockroachDB | sequences, domains and types that only FROM has | something outside of the schema can use them |
| CockroachDB | row security and policies | the server changes them only outside of a transaction, so a plan that stopped halfway could show rows to everybody |
| CockroachDB | the parameters of a row-level TTL | the server deletes rows as soon as it is set |
| MySQL, MariaDB | another storage engine than InnoDB, MyISAM or Aria on a table that is there | rows or keys can be lost |
| MySQL, MariaDB | encryption | its keys are set up on the server |
| MariaDB | a `KEY_BLOCK_SIZE` that is taken back or changed | the server leaves the old one in every index |
| SQL Server | `CLUSTERED` and `IGNORE_DUP_KEY` of a primary key or a `UNIQUE` constraint that is there, `DESC` of a primary key, and a disabled one | the key would have to be dropped, and with it the foreign keys of other tables |
| SQL Server | system-versioned and memory-optimized tables, filegroups, column store, XML and spatial indexes, disabled or unchecked constraints | each needs decisions about rows or files |
| DuckDB | `CHECK` constraints and generated columns of a table that is there, `USING COMPRESSION` | `ALTER TABLE` has no statement for it |
| ClickHouse | the engine and the keys of a table that is there, `index_granularity`, the storage policy | the table would have to be made again |
| all | views, routines and triggers | they are named only |

{{< callout type="info" >}}
Engines that lack index or foreign-key metadata skip them on both sides rather than planning a drop for every one:
Redshift has no indexes, SingleStore no foreign keys (nor ClickHouse). Their diff covers tables and columns, and keys
where they exist.
{{< /callout >}}

## The result

{{< ui tui="tools-schema-diff-result" web="tools-schema-diff-result" >}}The statements that turn `docs_tools_v1` into `docs_tools_v2`: the terminal writes them to a new editor tab, the web opens them in the send dialog.{{< /ui >}}

**Terminal.** The statements open in a new SQL editor tab, nothing is sent. The first line is a header:

```sql
-- schema diff: 8 statements; 2 DROP TABLEs are commented out below (tables only in FROM): remove the leading -- to drop them
```

Then the creates and alters, each ending with `;`, then the drops: commented out (`-- DROP TABLE …;`) unless you
ticked **Include DROP TABLE…**, in which case the header says `plus 2 DROP TABLEs: they DELETE DATA` and the drops are
live. Run the tab like any other ({{< key "C-d M-Enter" >}} runs all statements), edit it first, or pick [migration files](#migration-files) for an up and a down script. The status line counts the drops too, commented or not (`schema diff: 10 statements written to a
new editor tab` for the header above), or says `the schemas are the same`, with a window that names what was not compared.

**Web.** **Plan changes** returns the plan and opens the usual **Send n statements?** dialog (`Send 10 statements?`
for the same two schemas). The drops are part of the plan, as live statements at the end. **Send changes** asks you to type the number of statements when tables are dropped or the plan has more than 100 statements, then runs them against FROM through [safe mode](../../safety/); **Open in window** shows them in a
larger view; **Cancel** sends nothing. The plan is sent as a whole. To change a statement or leave one out, take **Open in editor** in
the form instead: it writes the same text to an editor tab as the terminal does. When nothing differs the dialog says
`No differences: the two schemas have the same structure.` and what was not compared.

{{< callout type="warning" >}}
The web plan includes `DROP TABLE` for every table that exists only in the first schema, with its data. Read the plan
before **Send changes**; the terminal comments these out unless you ask for them.
{{< /callout >}}

## Migration files

Pick **migration files** under **Write** (terminal) or press **Migration files…** (web) to get two scripts instead of
one: **up** makes the first schema look like the second, **down** turns the result back. Both open in a preview first.
Nothing is sent to the database, and nothing is written until you save.

| | Terminal | Web |
| --- | --- | --- |
| Preview | both scripts in one window, up first | the tabs **Up script** and **Down script** |
| Save | {{< key "s" >}}, then folder, name and numbering | name and numbering under the preview, then **Save files** |
| Folder | any folder you type | the folder from the setting below; the browser cannot choose one |

The files are named `000001_add_country.up.sql` and `000001_add_country.down.sql`. The numbering is a number, which goes
on after the highest one in the folder and keeps its width, or the date and time in UTC (`20261222185356_…`). The form
starts with the style the folder already uses. A file that exists is never replaced. manydb only writes the files: run
them with your migration tool or in the editor.

### Marks

A comment above a statement says what it costs. The preview counts them at the top.

| Mark | Meaning |
| --- | --- |
| `LOSES DATA` | a table or column goes with its values |
| `MAY LOSE DATA` | a type gets narrower, or an enum loses a value |
| `CANNOT BE UNDONE` | the down script cannot bring the old state back |
| `COMES BACK EMPTY` | the down script creates the table or column again, without its data |
| `MAY FAIL` | rows that are there can stop the statement: `NOT NULL` without a default, a new unique index, a type that does not convert |
| `NOTE` | something to check. A renamed column or table looks like a drop and an add; use a rename in both scripts instead, which keeps the values. |

{{< callout type="warning" >}}
The down script brings the structure back, not the data. Take a [backup](../../import-export/backup-restore/) before you run
an up script with `LOSES DATA` in it.
{{< /callout >}}

### Settings

`[general] migrations_dir` sets the folder for every connection. Without it each connection has its own,
`migrations/<connection>/` in the [data folder](../../configuration/files-and-folders/).

## Progress and cancelling

The terminal runs the diff as a background job and reports `schema diff: reading FROM, table 3 of 9` while it reads;
it is listed in the jobs centre ({{< key "C-d M-J" >}}) and {{< key "C-d ." >}} or **Stop** cancels it between two
tables. The other connection is opened for the diff and closed when it ends. The web plans the diff in one request
(no progress, no cancel).

## Details and limits

- Drops in the generated SQL quote identifiers for the engine (`"x"` on PostgreSQL, `` `x` `` on MySQL).
- A table renamed between the two schemas shows up as one drop and one create.
- Columns are matched by name, so a renamed column shows up as a drop and an add.
- The order of columns, the names of primary keys, and whether a unique index belongs to a constraint are not compared.
  After up and down, a column that was dropped sits at the end of its table, and on CockroachDB a unique constraint that
  the up script dropped has become a unique index. A changed primary key keeps its name.
- A `CHECK` constraint that says the same under another name is not a difference. A different one is dropped and added again,
  which the server refuses when a row breaks it.
- Migration files name at the top what was not compared.
- MySQL commits each statement by itself, so a script that fails halfway stays half applied.

### PostgreSQL

- **Enum types.** A missing type is created, a missing value is added at its place (`ALTER TYPE … ADD VALUE`), and a type that only
  FROM has is dropped after the tables. PostgreSQL cannot remove a value or change the order: both are named. When a value
  seems to have a new name only, the reason holds the `RENAME VALUE` statement, and tables that need the new name are left out.
  A new value can be used only after it is committed, so the web app commits such values before the rest of the plan. In a
  migration file a `NOTE` marks them: run them first, by themselves. The down script leaves a new value in place.
- **Sequences, domains, composite types and range types** that only TO has are made before the tables that need them, with all their options, and the
  down script drops them again. Tables whose defaults call the same sequence go on sharing it. One that needs a function that FROM does not have is named.
- A sequence without an owner that differs is changed with `ALTER SEQUENCE`; the number it is at stays. A domain that differs in its default, `NOT NULL`
  or `CHECK` constraints is changed with `ALTER DOMAIN`, which the server refuses while a column holds a value that breaks the new rule.
- A table that needs a function, a range type or a collation that FROM does not have is left out, and the reason names it.
- An exclusion constraint, a unique constraint and a primary key are made as constraints, with `INCLUDE`, `WITH`, `WHERE`,
  `NULLS NOT DISTINCT` and `DEFERRABLE`. A difference in one of them drops the constraint and adds it again, which writes its
  index anew. CockroachDB has no exclusion constraints and no `DEFERRABLE` ones: a table that needs one is named in the answer
  and left as it is.
- An identity column, a serial column and a plain one are changed into each other in place: `ADD GENERATED … AS IDENTITY`,
  `SET GENERATED`, `DROP IDENTITY`, or a sequence of its own. The numbers go on after the largest one in the table
  (`SELECT setval(…)`). The sequence of a serial column that is no longer serial is dropped.
  The name of a sequence that belongs to a column is not compared: it stays the old one when the table is renamed. A column that
  becomes serial gets `<table>_<column>_seq`, or the same with a number behind it when that name is taken.
- **A sequence that belongs to a column** is made as part of `serial` when the column's default is only a call of that sequence and
  nothing else calls it. Every other one, such as the sequence behind `nextval('s') * 10` or one that a second table calls too, is made
  in three steps: `CREATE SEQUENCE` with all its options before the tables, then the tables, then `ALTER SEQUENCE … OWNED BY`. So two
  tables can take numbers from each other's sequence. A sequence that belongs to another column in TO, or to none, is given to that one.
  When something in FROM that is not a sequence has its name, the table is left out and the reason names the sequence.
- A stored generated column that becomes a plain one keeps its values (`DROP EXPRESSION`). Migration files leave it out, because
  the down script could not take it back.
- A generated column with another expression, or a plain column that becomes a generated one, is left out: drop the column and
  add it again by hand. The other columns of the table are compared.
- **Column properties.** The collation, the storage (`SET STORAGE`), the compression (`SET COMPRESSION`) and the comment of a column are
  compared and changed in place. Another collation writes the column's indexes anew. A column without a collation of its own
  sorts by that of its database, and two databases can differ in that: it is not compared. A collation that somebody made is not
  created by the diff, so create it first. A column of the partition key cannot get another collation; its table is left out.
- On CockroachDB a table with such a change of a column is left out, and partitions are not compared. Of the column properties only the
  collation is read: a new table gets it, and a table with another collation in a column is left out.
- **Table settings** are compared and changed in place: `UNLOGGED`, storage parameters (`fillfactor`, `autovacuum_…`, `toast.…`), the comment, `REPLICA IDENTITY`,
  the access method (`SET ACCESS METHOD`, from PostgreSQL 15 on), the statistics target and `n_distinct` of a column, extended statistics, and the options of the sequence behind an
  identity or serial column (`INCREMENT BY`, `START WITH`, limits, `CACHE`, `CYCLE`). The number a sequence is at stays; a new limit that it
  is outside of is refused by the server.
- `SET UNLOGGED`, `SET LOGGED` and `SET ACCESS METHOD` write the whole table anew, and nobody can read it meanwhile: a comment behind the statement says so. A logged table cannot reference
  an unlogged one, so the tables are changed in the order that allows it. Between two tables that reference each other, one foreign key is dropped before and added again after it.
- **Row security.** `ENABLE` and `FORCE ROW LEVEL SECURITY` and the policies are compared. Policies that go or change are dropped before all
  other changes and the new ones made after them, so run the plan in one transaction, as the web app does. The roles that a policy names must exist.
- **Partitions.** A partitioned table is made with its `PARTITION BY`, and each partition with `PARTITION OF` and its bounds, also
  a new partition of a table that is already there. Columns, keys and indexes of a partition follow its table, so a change of
  the table is planned once. What a partition has for itself is compared: a default, `NOT NULL`, an index, a foreign key.
  The names of the indexes that come from the table are chosen by the server and not compared.
- PostgreSQL cannot partition an ordinary table, change the partition key, or move a bound without moving rows. Such a table is left out, and so is
  one that has to be attached or detached; for these two the reason holds the statement (`ALTER TABLE … ATTACH PARTITION …`).
- A partitioned table that only FROM has is not dropped while one of its partitions stays, or while it has partitions in
  another schema: `DROP TABLE` would drop them too.
- **Inheritance.** A table with `INHERITS` is made with it. Its inherited columns follow the tables they come from, so a change
  there is planned once; a column, a default, `NOT NULL` or an index of its own is compared. A table that inherits from other
  tables than in TO is left out, and the reason holds the statement (`ALTER TABLE … INHERIT …` or `NO INHERIT …`). A table that
  only FROM has is not dropped while a table that stays inherits from it.

### MySQL and MariaDB

- Partitions are changed in place, with `ALTER TABLE … PARTITION BY …` or `REMOVE PARTITIONING`. The rows stay. The server copies the
  whole table for it, and refuses when a row belongs in none of the new partitions.
- The storage engine of a partition is left out; it is the table's.
- **Table settings.** The comment, the default collation, `ROW_FORMAT`, `KEY_BLOCK_SIZE`, compressed pages (`COMPRESSION`, `PAGE_COMPRESSED`), `MAX_ROWS`, `STATS_PERSISTENT` and the like are changed in place, and so is the
  storage engine between InnoDB, MyISAM and Aria. A new engine or row format writes the whole table anew; a comment behind the change says so.
  A table with another engine (`MEMORY`, `CSV`, …) is made with it, but one that is there is not changed to or from it, because rows or keys could be lost.
- Another default collation is planned with the columns that follow it: a default alone would change none of them. A table that has the
  collation of its database gets that of the changed database. Between MySQL and MariaDB the default collations are named, not planned.
- The next `AUTO_INCREMENT` number is not compared: it follows the rows.
- A column that gets `AUTO_INCREMENT` keeps [a 0 it holds](../../engines/mysql/#a-0-in-an-auto_increment-column): two `SET` lines stand around its `ALTER TABLE`,
  in the migration files too. Under a foreign key MySQL gets [two more](../../engines/mysql/#auto_increment-and-foreign-keys), and the key stays in place.
- Indexes keep their kind (`SPATIAL`, `FULLTEXT` with its parser, `USING HASH`), the length and direction of each part, also in the primary key,
  expressions, comments, and `INVISIBLE` or `IGNORED`.
- A generated column that goes from `STORED` to `VIRTUAL` or back is dropped and added in one `ALTER TABLE`, with its indexes; the server computes
  its values again. It is left out when another generated column, a check, a foreign key or the partitions use it.
- A `VIRTUAL` column that becomes an ordinary one, and an ordinary one that becomes generated, are left out, because values would be lost.
  A `STORED` column that becomes an ordinary one keeps its values; migration files leave it out, because the down script could not take it back.

### ClickHouse

On ClickHouse the diff works from the `CREATE` statement of each table, so the engine with its arguments, the keys, the TTL,
the settings, skip indexes, projections, constraints, comments, and `MATERIALIZED`, `ALIAS`, `EPHEMERAL`, codec and TTL of a column
are all compared.

- **A new table** is made as the other one was written. Where its definition names its own database (`Distributed`, `Buffer`,
  `Merge`, a local dictionary source, `dictGet`, the path of a replicated table), it names the changed one instead. Left out, with the reason: a table with a
  password in its definition, which ClickHouse does not show, and a replicated table whose path would make it one more replica of the first.
- **A table on both sides** is changed with `ALTER TABLE`: columns and everything they have, `MODIFY TTL`, `MODIFY SETTING`, indexes, projections,
  constraints, comments, and a sorting key that gets longer by new columns.
- **Left out**, because the table would have to be made again: another engine, partition key, primary key, sampling key or sorting key (the reason shows both definitions), another
  type of a key column, and settings that are fixed when the table is made (`index_granularity`, the storage policy). The rest of the table is
  still planned. Tables with other engines than the MergeTree family take fewer changes, `Log` only comments.
- **TTL.** The server deletes rows that are past a TTL as soon as it is set. The plan says how many there are, and leaves the TTL out when it is every row, or when the
  TTL goes by a column that the plan adds and that has no values yet.
- An index or a projection that is added is only filled for new rows; the comment behind the statement has the `MATERIALIZE` for the others.
- A dictionary that differs is replaced. Views are named when they differ, and not planned.
- A password that differs is not seen, because ClickHouse shows none.

### SQL Server

- The index of a `UNIQUE` constraint is made and dropped as a constraint. A constraint without a name of its own gets another one in
  every schema, so it is compared by its columns, a foreign key by its columns, the key it references and its `ON DELETE` and `ON UPDATE`,
  and a primary key as the primary key of its table.
- `CLUSTERED`, `INCLUDE` columns, `DESC`, the fill factor, `PAD_INDEX`, `IGNORE_DUP_KEY` and the compression of an index are compared; an index that differs in one is dropped and made again.
  A new clustered index, or the end of one, writes the whole table anew.
- The fill factor, `PAD_INDEX` and compression of the index behind a primary key or a `UNIQUE` constraint are changed with `ALTER INDEX … REBUILD`, and an index
  is disabled or filled again with `ALTER INDEX … DISABLE` and `REBUILD`.
- Row and page compression of a table (`ALTER TABLE … REBUILD`) and the descriptions (`MS_Description`) of tables and columns are changed in place.
- `PERSISTED` of a computed column is added or dropped in place.
- A new table, or a new primary key, is made with everything the key has: its name, `NONCLUSTERED`, `DESC` and its options.
  When another table has that name while the script runs, the key is named `PK_<table>` instead.
- A primary key or a `UNIQUE` constraint that is there keeps its kind: foreign keys that point at it keep it from being dropped, and a table has room for one
  clustered index. A new `CLUSTERED` one is made `NONCLUSTERED`, and named, when the table keeps the clustered index it has.

### CockroachDB

Types are written as the server reports them (`INT4`, `STRING(9)`, `GEOMETRY(POINT,4326)`). Compared with a PostgreSQL schema, the
same type under the other server's name is not a difference, and a plan has the names of the server it runs on. Rules, extended
statistics and collations are not read there; the answer names them.

The comment of a table, its storage parameters except those of a row-level TTL, the options of an identity column (`START`, `INCREMENT`, limits, `CACHE`) and
those of a sequence without an owner are changed in place. Against a PostgreSQL schema only the comment and
the identity options are compared.
When the step changes and the sequence has not reached its `START` yet, CockroachDB goes on at the `START`: numbers are left out, none comes twice.

The cache of a sequence is compared with its kind, `PER NODE CACHE` or `PER SESSION CACHE`. PostgreSQL has one kind only, so against a
PostgreSQL schema only the number counts. Of a sequence that you have no privilege on only the number is read, because the server does not show the kind.

### DuckDB

- The comments of tables and columns are compared and changed with `COMMENT ON`.
- `ALTER TABLE` there cannot add or drop a `CHECK` constraint. New tables get theirs; a difference in a table that is there is named.
- The collation of a column is compared and changed with `ALTER COLUMN … TYPE VARCHAR COLLATE …`. Upper and lower case of its name do not count.
- A new table gets its generated columns. In a table that is there DuckDB can only drop one: a generated column that is new, that has another
  expression, or that becomes an ordinary one or the other way round is named and left as it is.
- DuckDB changes no column of a table that has an index. The plan drops the table's indexes, makes the change and creates the indexes
  again; one on a column that goes is not created again. A column with an index on it or behind it is dropped, and one with an index gets another type,
  only with a new table in between: the old one is renamed to `"manydb_old_…"`, the table is made again with its rows, and the old one is dropped.
  Run a migration file with such statements in one transaction, with a tool that stops at the first error (`duckdb -bail`). A diff
  never drops a `manydb_old_…` table while the table it is named after is on one of the two sides.
- What DuckDB cannot do is named and left as it is: another type or collation for a column that a generated column, a key, or a `UNIQUE`, `CHECK`
  or foreign key constraint uses; dropping a column of a key or a foreign key, or one that stands before it in the table; and any change of a column while a foreign key of another
  table references this one or it has a trigger.

### SQLite

On SQLite, libSQL and Cloudflare D1 the diff works from the `CREATE` statements that the database keeps, so a new table
arrives as it was written, with its checks, collations, `STRICT` and `WITHOUT ROWID`.

- `ALTER TABLE` there can only add, rename and drop columns. For any other change of a table (a type, a default, `NOT NULL`,
  a key, a collation, a `CHECK`, `STRICT`, a dropped `UNIQUE`) the plan makes the table again: `CREATE TABLE "manydb_new_…"`, a copy of the rows, `DROP TABLE`,
  `ALTER TABLE … RENAME`, then its indexes and triggers. The web sends the plan in one transaction. When filling
  the copy fails in the editor, the statements after it are not run and the empty copy is dropped again, so the same tab can be run
  once the rows are in order. Run a migration file in one transaction, with a tool
  that stops at the first error (`sqlite3 -bail`).
- A run that was cut off (the program ended, the connection was lost) can leave the copy behind. The next diff drops it when it is
  the same table and has no rows. Any other table called `manydb_new_…` is never dropped by a diff while the table it is named after
  is on one of the two sides: it is left out, with the reason and the statement to run by hand.
- A column that becomes `UNIQUE` gets a unique index instead (`uq_<table>_<column>`).
- A table that cannot be made again safely is left out, with the reason: another table references it
  (dropping it would run the `ON DELETE` of that key), a view or a trigger of another table uses it, a view is broken, or
  its own trigger uses a column that goes. Virtual tables that differ are left out as well.
