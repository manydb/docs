---
title: Edit a table's structure
linkTitle: Structure editor
description: Add, rename, retype and drop columns, change the primary key, foreign keys and indexes, and review the ALTER statements before they run.
weight: 20
---

The Structure and Index views are also the table designer. You change cells the way you change data: every edit is
pending until you send it, and what is sent is a list of `ALTER TABLE` (and `CREATE INDEX` / `DROP INDEX`) statements
the engine plans from the difference between the table as it was loaded and the table as you left it. Nothing reaches
the server before you commit (terminal) or press **Send changes** (web), and safe mode applies as for any other change.

{{< ui tui="structure-editor-pending" web="structure-editor-pending" >}}Three pending changes on `orders`: `coupon` renamed to `coupon_code`, `total` widened to `numeric(12,2)`, and a new column `notes`. The terminal marks changed rows with `●` and new rows with `+`; the web keeps the draft in the inputs and says "Not sent to the database yet."{{< /ui >}}

## How to open it

Open the table's Structure view ({{< key "C-d )" >}}) or Index view ({{< key "C-d M-i" >}}); see
[Structure, Index and DDL views](../structure-view/). Only tables are editable. Views, materialized views, and the
collections and keys of MongoDB and Redis are shown read-only.

| Action | Terminal | Web |
|---|---|---|
| Edit a cell | {{< key "Enter" >}} or {{< key "e" >}} on a name, type or default cell; type; {{< key "Enter" >}} keeps it, {{< key "Esc" >}} drops it | click the input and type |
| Toggle `is_nullable`, `primary_key`, `is_unique` | {{< key "Enter" >}} on the cell | the checkbox |
| Pick a type or a default from a list | {{< key "C-d M-Enter" >}} (`set_value`) on the cell | the input offers the list as you type |
| Edit the whole column in a form | {{< key "Space" >}} on the row | {{< key "C-d Space" >}} (`toggle_row_detail`) on the row |
| Add a column (Structure) or index (Index) | {{< key "i" >}} or {{< key "C-d i" >}} (`add_row`) | **Add column**, **Add index**, **Add foreign key**, or {{< key "C-d i" >}} (adds to the section you last clicked in) |
| Drop a column or index | {{< key "Delete" >}}, {{< key "Backspace" >}} or {{< key "C-d Delete" >}} (`delete_rows`) | **Delete** at the end of the row, or {{< key "C-d Delete" >}}; **Keep** brings it back |
| Move a column (MySQL, MariaDB, SingleStore, ClickHouse, CockroachDB) | {{< key "M-Up" >}} / {{< key "M-Down" >}} | the ▲ ▼ buttons or drag the ⠿ handle |
| Row menu | {{< key "m" >}}, or right click a row | right click a row |
| Preview the statements | {{< key "C-d P" >}} (`preview`) | **Preview changes** or {{< key "C-d P" >}} |
| Send them | {{< key "C-d s" >}} (`commit`), or {{< key "Enter" >}} in the preview | {{< key "C-d s" >}} opens the preview dialog, **Send changes** there sends them |
| Throw the edits away | {{< key "C-d Backspace" >}} (`discard`) | **Discard** or {{< key "C-d Backspace" >}} |
| Undo, redo | {{< key "C-d z" >}}, {{< key "C-d Z" >}} | (undo the input itself with the browser's own undo) |

{{< callout type="info" >}}
The keys act on the view that is showing, in both UIs: row edits staged in the Data view stay as they are and are sent
from there. The web has no {{< key "C-d z" >}} for the structure draft; pressed here it says so and changes nothing.
{{< /callout >}}

### When the table changes under your edits

When a statement in a query tab, another tab or somebody else alters the table meanwhile, the edits stay and are not sent as they are:

- **Web:** the page says what is different (`The table was changed meanwhile: column zz is new`) as soon as it has read
  the table again, at the latest on **Preview changes**. **Carry my changes over** makes the same edits on the table as
  it is now. **Discard my changes** shows the table as it is now.
- **Terminal:** the line below the grid says `table changed meanwhile` after a write from another tab of the workspace.
  {{< key "C-d s" >}} and {{< key "C-d P" >}} read the table again, so a change made by another program is found too, and
  open a dialog that says what is different: {{< key "c" >}} carries your changes over, {{< key "d" >}} discards them,
  {{< key "Esc" >}} leaves the draft as it is.

Carrying over sends nothing. An edit of something that is gone (or has another name now) is dropped and named, and so is
a new index or foreign key on a column that is gone. Where you and the other side changed the same thing, your version
stays in the draft and is named.

## The terminal grid

The Structure grid has the columns `#`, `column_name`, `data_type`, `is_nullable`, `column_default`, `primary_key`,
`extra` and, on engines with foreign keys, `foreign_key`. A two-cell rail on the left marks each row so it does not
rely on colour alone:

| Mark | Means |
|---|---|
| `+` | a new column or index, not on the server yet |
| `✗` | marked for dropping (the row is struck through) |
| `●` | changed |
| `⚷` | part of the primary key |

The tab title gets a `●` and the status line `● unsaved` while anything is pending. The bottom edge lists the keys:
`↵ edit   C-d i add   Del remove   C-d s commit`. What it says about Enter follows the column: `edit`, `toggle`,
`foreign key` or `column form`, and nothing where Enter does nothing.

Keys inside the grid, without the prefix:

| Key | Does |
|---|---|
| {{< key "j" >}} {{< key "k" >}} {{< key "h" >}} {{< key "l" >}}, arrows | Move. With {{< key "S-Up" >}} / {{< key "S-Down" >}} / {{< key "S-Left" >}} / {{< key "S-Right" >}} extend a selection. |
| {{< key "PgDn" >}} / {{< key "PgUp" >}} | Page down / up. |
| {{< key "Esc" >}} | Clear the selection. |
| {{< key "Enter" >}} / {{< key "e" >}} | On `column_name`, `data_type`, `column_default` (Index view: `index_name`, `column_name`): edit the text. On `is_nullable`, `primary_key` (Index view: `is_unique`): toggle `YES` / `NO`. On `foreign_key`: open the foreign key form. |
| {{< key "Space" >}} | Open the structure-row form for the column. |
| {{< key "i" >}} | Add a column with the cursor on its name: behind the current one on MySQL, MariaDB, SingleStore and ClickHouse, else at the end. In the Index view, add an index. |
| {{< key "Delete" >}} / {{< key "Backspace" >}} | Mark the selected rows (or the row under the cursor) for dropping. A row added in this session is removed outright. |
| {{< key "M-Up" >}} / {{< key "M-Down" >}} | Move the column up or down where the engine can place columns; elsewhere the status line says `postgres cannot reorder columns`. |
| {{< key "c" >}} | Copy the selected cells as plain text. |
| {{< key "m" >}} | The row menu. |

The `extra` cell is not edited in place: change it in the structure-row form.

## Columns

### Add a column

A new column starts as `new_column`, the engine's first data type (`bigint` on PostgreSQL), nullable, not in the primary
key, no default. Give it a name and a type at least. In the terminal it goes behind the column under the cursor on
MySQL, MariaDB, SingleStore and ClickHouse, and to the end on the others, which add every column there. In the web it
goes to the end, and you can move it from there. On PostgreSQL a new column whose `extra` is `serial` is created as
`serial` / `bigserial` / `smallserial`, so it gets its own sequence.

### Rename a column

Change the name. The editor remembers the column's original name, so the plan renames it
(`ALTER TABLE … RENAME COLUMN coupon TO coupon_code` on PostgreSQL, `CHANGE COLUMN` on MySQL) instead of dropping and
adding it: the data stays.

### Change the type

Type the new type, or pick one:

- **Terminal**: {{< key "C-d M-Enter" >}} on `data_type` opens the **Data type** picker (type to filter). The list is the
  engine's own (`db.DataTypesOf`): for PostgreSQL `bigint`, `integer`, `smallint`, `serial`, `bigserial`, `text`,
  `varchar(255)`, `char(1)`, `boolean`, `numeric(10,2)`, `real`, `double precision`, `money`, `date`, `time`,
  `timestamp`, `timestamptz`, `interval`, `uuid`, `json`, `jsonb`, `bytea`, `inet`, `cidr`, `macaddr`, `xml`
  (CockroachDB has no `money`, `cidr`, `macaddr` and `xml`; Redshift and Vertica have
  [lists of their own](../../engines/profiles/)); MySQL and
  MariaDB from `bigint` to `set('a','b')`; ClickHouse from `UInt64` to `LowCardinality(String)`; Cassandra's CQL types
  including `list<text>` and `map<text,text>`; DynamoDB's `S`, `N`, `B`. The last entry, **Other…**, asks for any type
  (`e.g. varchar(64), numeric(12,4)`).
- **Web**: the Type input suggests the same list as you type; you can type anything else.

{{< ui tui="structure-editor-type-picker" >}}The Data type picker on `data_type`, filtered by typing; Other… takes any type.{{< /ui >}}

On PostgreSQL a type change is `ALTER COLUMN total TYPE numeric(12,2) USING total::numeric(12,2)`, so a conversion
the server can cast works in one step.

### Nullability

Toggle `is_nullable` (Null in the web). PostgreSQL gets `SET NOT NULL` / `DROP NOT NULL`; MySQL rewrites the column with
`MODIFY COLUMN`. Making a column `NOT NULL` fails on the server when it holds NULLs: fill them first (see
[Bulk update](../../editing-data/)).

### Default

Type an SQL expression, or pick one:

- **Terminal**: {{< key "C-d M-Enter" >}} on `column_default` opens **Default value**: `(none)`, `NULL`,
  `CURRENT_TIMESTAMP`, `0`, `''  (empty string)`, `true`, `false`; on PostgreSQL also `gen_random_uuid()`, `now()` and a
  `nextval('schema.sequence')` entry for every sequence in the sidebar; then **Advanced…**, which asks for any
  expression.
- **Web**: the Default input suggests `NULL`, `''`, `0`, `true`, `false`, `CURRENT_TIMESTAMP`, `now()`,
  `gen_random_uuid()` and `uuid()`; empty means no default (the placeholder says `none`).

{{< ui tui="structure-editor-default-picker" >}}The Default value picker, with PostgreSQL's functions and one entry per sequence.{{< /ui >}}

The default is an expression, not a value: write `'pending'` with quotes for a string. MySQL needs non-literal
defaults in parentheses; manydb adds them (`DEFAULT (uuid())`) and leaves literals, `NULL`, `CURRENT_TIMESTAMP` and
`now()` as they are. Removing a default is `DROP DEFAULT` (PostgreSQL) or `REMOVE DEFAULT` (ClickHouse).

### Primary key

Toggle `primary_key` on each column that belongs to the key (PK in the web). The key is the set of ticked columns in
table order. When it changes, the plan drops the old constraint (under its real name, read from the catalog) and adds
`PRIMARY KEY (…)` after the columns are altered. ClickHouse refuses with `ClickHouse sorting key cannot be altered`,
Cassandra and DynamoDB with their own messages (a key cannot change after creation there).

### Extra, identity and generated columns

`extra` carries what the engine adds after the type: `serial`, identity and generated clauses, MySQL's
`auto_increment`, `on update …` and `COMMENT '…'`. On MySQL and MariaDB the editor rebuilds a changed column from type,
nullability, default and extra, so its comment, its collation (part of the type when it differs from the table's) and
its generated expression survive a `MODIFY` or `CHANGE`. A column that gets `auto_increment` keeps
[a 0 it holds](../../engines/mysql/#a-0-in-an-auto_increment-column), and a [foreign key](../../engines/mysql/#auto_increment-and-foreign-keys)
that uses the column stays in place. On PostgreSQL an identity can be added, changed and dropped here
(`GENERATED BY DEFAULT AS IDENTITY`, `GENERATED ALWAYS AS IDENTITY` or nothing); its numbers go on after the largest one in the
table. A generated column cannot get another expression, and an existing column cannot become one. CockroachDB refuses all of
these: `column "id": editing identity/generated attributes is not supported`.

On SQL Server `extra` also shows a collation other than the database's (`COLLATE …`), `SPARSE` and a data mask
(`MASKED WITH (FUNCTION = '…')`). They stay when the type or NULL of the column changes, and can be edited there; an
identity cannot.

### Move a column

On engines that can place columns (MySQL, MariaDB, SingleStore, ClickHouse, CockroachDB; capability `ReorderColumns`) you can change the order:
{{< key "M-Up" >}} / {{< key "M-Down" >}} or **Move up** / **Move down** in the row menu in the terminal, the ▲ ▼ buttons
or the ⠿ drag handle in the web. Several moves and other edits are planned together; the plan adds `FIRST` or
`AFTER col` only to the columns whose position really changed. CockroachDB has no such clause, so there manydb
[rebuilds the table](../../engines/cockroachdb/) in the transaction, and the preview says so. Only moving a column that
exists does that: a new one is added at the end, also when you move it before you save. PostgreSQL and the other
engines cannot move columns, and the arrows are not offered there.

### Drop a column

Mark the row (terminal {{< key "Delete" >}}, web **Delete**). The plan drops it with `DROP COLUMN`, after dropping the
indexes, keys and constraints that depend on it, so the order is valid.

Some things go with a column without a statement of their own. The preview names them in a comment behind the
`DROP COLUMN`: on PostgreSQL the indexes and constraints the server drops along with it
(`/* the server drops with it: index orders_note_idx */`), on MySQL and MariaDB the indexes it is taken out of. There an
index on `(a, b)` stays as one on `(b)` when `a` is dropped. A unique key gets stricter that way on MySQL; on MariaDB the
plan is refused until you change or drop the key as well.

{{< callout type="warning" >}}
Dropping a column deletes its data. Preview the plan and keep a backup ([Backup](../../import-export/)) before you send it
on anything that matters.
{{< /callout >}}

## The structure-row form

Edit every attribute of one column in a dialog instead of cell by cell.

{{< ui tui="structure-editor-row-form" web="structure-editor-row-form" >}}The structure-row form on `total`: the terminal form edits the row as pending cells; the web dialog previews one ALTER right away.{{< /ui >}}

| | Terminal ({{< key "Space" >}} on a row) | Web ({{< key "C-d Space" >}} on a row, or a double click on a row of the read-only page) |
|---|---|---|
| Title | `Column total` | `Column total` |
| Fields | Name, Data type, Nullable, Default (`empty: none`), Primary key, Extra | Name, Type, Nullable (`Allows NULL`), Default (`none; an SQL expression`) |
| Primary key and extra | editable | shown as a note (`Primary key. Extra: serial. These are not changed here.`) |
| Result | the grid cells change and stay pending with the rest of your edits | **Preview statement** plans this one change and opens the send dialog |
| Validation | `a column needs a name and a data type` | the button stays disabled until name and type are set and something changed |

The terminal form's hint reminds you that the foreign key is edited with {{< key "Enter" >}} on its cell. In the web,
{{< key "C-d Space" >}} without a selected column says `Click a column in the structure first`.

## Foreign keys

{{< ui tui="structure-editor-fk-form" web="structure-editor-fk" >}}The foreign key of `orders.customer_id`: referenced table and columns, ON UPDATE and ON DELETE.{{< /ui >}}

**Terminal**: {{< key "Enter" >}} (or {{< key "C-d M-Enter" >}}) on the `foreign_key` cell opens **Foreign key on customer_id**:

| Field | Values |
|---|---|
| Referenced table | the tables of the current schema; a referenced table elsewhere is kept in the list |
| Referenced columns | comma-separated, `id` by default |
| On update, On delete | `NO ACTION`, `RESTRICT`, `CASCADE`, `SET NULL`, `SET DEFAULT` |
| Delete this key | shown when the column already has a key; ticked, the key is dropped |

A column can be part of several keys. The cell then starts with their number (`2 keys: …`) and {{< key "Enter" >}} asks
which one to edit, or whether to add a new one. Only the key you choose changes.

A new key covers the one column the cursor is on. Editing an existing multi-column key keeps its columns and name. An
empty referenced column list is refused with `name the referenced column(s)`. The cell then shows
`→ customers(id)  upd:NO ACTION del:CASCADE` and the change is pending.

**Web**: the **Foreign keys** section lists every key with Name, Columns, References (suggests the tables of the
schema; write `schema.table` for one elsewhere), Ref. columns, On update and On delete, and **Add foreign key**.
Multi-column keys are typed as `a, b`; a column name that holds a comma goes in double quotes or backticks. Before
planning, the web checks that every key has columns, a referenced table and referenced columns
(`Every foreign key needs columns, a referenced table and referenced columns`), that the counts match
(`Foreign key fk_x: 2 column(s) cannot reference 1`) and that the columns exist
(`Foreign key fk_x names a column that is not in the table`). A key without a name gets one from the server.

PostgreSQL's `ON DELETE SET NULL (column)`, which clears only some columns of the key, is kept when the key is edited.

A changed key is dropped and added again, on MySQL and MariaDB in
[two `ALTER TABLE` statements](#from-edits-to-a-plan). You can also add a key by dragging between tables in the
[ER diagram](../../tools/er-diagram/).

{{< callout type="info" >}}
The foreign-key editor exists only where the engine has foreign keys (capability `ForeignKeys`). SingleStore documents
no enforced foreign keys, so its Structure view has no `foreign_key` column and no Foreign keys section, and the
terminal says `this engine has no foreign keys`. ClickHouse, Cassandra, DynamoDB, MongoDB and Redis have none either.
Redshift keeps its (informational) foreign keys but has no indexes, so it has no Index view.
{{< /callout >}}

## Indexes

In the Index view (terminal) or the Indexes section (web):

- **Add**: {{< key "i" >}} in the terminal adds `orders_idx3` (the table name, `_idx` and the row number), not unique; the
  web's **Add index** adds an empty row. Give it a name and the columns, comma separated.
- **Unique**: toggle `is_unique` / the Unique checkbox.
- **Method and condition**: the `algorithm` cell in the terminal, Algorithm in the web (empty: the server's default,
  `btree` on PostgreSQL), and the `condition` of a partial index, without the word `WHERE`.
- **Drop**: mark the row; the plan uses `DROP INDEX`, or `DROP CONSTRAINT` for an index behind a `UNIQUE` or `EXCLUDE`
  constraint.
- **Change**: a changed index is dropped and created again.

Engine notes: on PostgreSQL an entry that is not a column of the table is an expression and is written as is
(`lower(email)`). On MySQL the Algorithm `FULLTEXT` or `SPATIAL` makes a `FULLTEXT INDEX` / `SPATIAL INDEX`, and a column
may carry a prefix length or direction (`name(10)`, `placed_at DESC`) or be a functional part in parentheses. On
Cassandra an index covers exactly one column (`KEYS(m)` and `VALUES(m)` work for collections) and Algorithm `SAI` makes
a storage-attached index (`SASI indexes are not offered: use SAI`). On DynamoDB the Algorithm is `GSI` (default) or
`LSI`, the Condition is the projection (`ALL`, `KEYS_ONLY`, `INCLUDE a, b`), and an index cannot be unique; local
indexes exist only from table creation. ClickHouse indexes are not edited here.

The web refuses an index that names a column the table does not have (`Index x names a column that is not in the
table`), except for entries that are expressions and rows you did not touch.

## Rename the table

**Web**: change the **Name** at the top of the Structure view and preview. The rename is the last statement of the plan (everything before
it uses the old name). After it is sent the table's tab shows the table under its new name and the sidebar lists it.

**Terminal**: the Structure view has no name field; use **Rename…** from the sidebar menu
([Table operations](../table-operations/)), which closes the table's tabs.

## The row menu

{{< ui tui="structure-editor-menu" web="structure-editor-menu" >}}The structure row menu. Move up and Move down appear only on engines that can reorder columns.{{< /ui >}}

Both UIs build it from the same list (`menus.Structure`):

| Entry | Does |
|---|---|
| Add | `add_row`: a new column (or index). |
| Delete | `delete_rows`: mark the row for dropping. |
| Set value / toggle | `set_value`: in the terminal the type or default picker, the toggle, or the foreign key form, depending on the cell; in the web it toggles Null on a column row. |
| Move up, Move down | Only with `ReorderColumns` (MySQL, MariaDB, SingleStore, ClickHouse, CockroachDB). |
| Copy as… | Copy the definitions; see [Copy the structure](../structure-view/#copy-the-structure). |

## From edits to a plan

When you preview or commit, the edited grid becomes a whole-table definition (columns with their original names,
primary key, indexes, foreign keys). The engine's planner compares it with the table as it is and writes the
statements. In the web the draft is posted to `POST /api/sessions/{id}/structure/plan` as `{old, new}`; the server
re-reads the table from the catalog instead of trusting the browser's copy of "old", then plans with the same code
the terminal calls. When a column, an index or a foreign key was added, removed or given another type since the page
loaded the table, the server refuses the plan and names the difference, and the page keeps your edits: see
[When the table changes under your edits](#when-the-table-changes-under-your-edits).

In the web the inputs stay locked until the columns, indexes, keys and triggers have been read. When a part of them could
not be read, a message names it.

Before planning, both UIs check the draft:

| Message | Cause |
|---|---|
| `every column needs a name and a data type` | an empty name or type |
| `duplicate column name "x"` | two columns with exactly the same name; on a server that ignores case, `ID` next to `id` is refused by the server |
| `a table needs at least one column` | every column marked for dropping |
| `every index needs a name and at least one column` | an empty index row |
| `invalid data type "…" for column "…"` | web only: the text is more than one type, so it could carry other SQL. Nested and long types are accepted, with strings and quoted names in them: `timestamp(3) with time zone`, `Enum8('it\'s' = 1)`, `STRUCT<a INT64>`, `int[]`. Refused even where the engine would take them: any other clause (`NOT NULL`, `DEFAULT`, `NOT VISIBLE`), a line break or tab, a string that is not an argument or a collation (`JSON(SKIP REGEXP 'x')`), `\'` inside a string on engines other than ClickHouse, BigQuery and Snowflake (write `''`), `''` on BigQuery (write `\'`), and on MySQL a backslash right after a non-ASCII character. Use the SQL editor for those |
| `no structure changes` | nothing differs from the table as loaded |

On PostgreSQL the statements come in an order that is always valid: changed foreign keys, the primary key and changed
indexes are dropped first; then columns are dropped, renamed, altered and added; then the primary key, indexes and
foreign keys are added; the table rename comes last. MySQL and MariaDB get one `ALTER TABLE` with every clause. A changed
foreign key that keeps its name takes two: the first `ALTER TABLE` adds it as `<name>_manydb_new` and drops the old
one, the second gives it its own name, so that a key the server refuses leaves the old one in place. On a system-versioned MariaDB table each statement is prefixed with
`SET STATEMENT system_versioning_alter_history=KEEP FOR`, which MariaDB requires.

### Preview, safe mode and sending

{{< ui tui="structure-editor-preview" web="structure-editor-preview" >}}The planned statements before they are sent: `Preview: 3 statement(s)` in the terminal, `Send 3 statements?` in the web.{{< /ui >}}

- **Terminal**: {{< key "C-d P" >}} opens `Preview: N statement(s)` with every statement; {{< key "Enter" >}} commits from
  there. {{< key "C-d s" >}} commits without the preview: the safe-mode level decides whether it asks first (the
  confirmation lists the statements; levels that need the password ask for it). After success the status line says
  `structure of orders saved`, and the sidebar, structure and rows reload.
- **Web**: **Preview changes** always opens the send dialog (`Send 3 statements?`), with the statements, **Open in
  window**, the safe-mode fields when the level needs them, **Cancel** and **Send changes**. After success the draft
  reloads from the server. When only a part of a change was saved, or no answer came, the page reads the table again and your
  edits are gone from it. A note above the structure says so until you send the next change or press **Reload**:
  `Only a part of your last change may have been saved. This is the table as it is now: make the rest of the change again.`
  (or `It is not known whether your last change was saved.`), with the server's message.

Every statement is written to the console and to the connection's history. See [Safe mode](../../safety/).

{{< callout type="warning" >}}
**MySQL, MariaDB and SingleStore run DDL outside a transaction.** They commit implicitly around every `CREATE`,
`ALTER`, `DROP`, `RENAME` and `TRUNCATE`, so manydb sends a batch that holds DDL one statement at a time and stops at
the first error. The statements before it stay applied, and the error says so:
`statement 2 (…): … (1 of 3 statements were already applied and stay applied: mysql cannot roll back DDL)`. The
terminal's error dialog is titled `Statement failed (earlier statements in the batch may have been applied)`, the web
says `A part of the changes may have been saved`. When the server refuses the first statement, nothing was changed, and
both say that instead. Oracle and Snowflake commit DDL by themselves too.

A foreign key, a primary key or an index that a plan replaces is not lost when the server refuses the new one. On MySQL and
MariaDB one statement takes the old one away and adds the new one; a foreign key that keeps its name takes
[two statements](#from-edits-to-a-plan). On Oracle and CockroachDB manydb runs statements that put the old one back, and
the error says so: `(what was done before it is taken back: nothing was changed)`. When it cannot put something back, or
does not know what the server did (no answer came), the error lists the statements to run, on Snowflake always.

On PostgreSQL, SQLite, DuckDB and SQL Server a structure plan runs in one transaction: a failure leaves the table as it
was, both UIs say that nothing was saved, and the same plan can be sent again. The exceptions are statements that
cannot run in a transaction, such as `CREATE DATABASE` or, on PostgreSQL, `CREATE INDEX CONCURRENTLY`. For CockroachDB,
which finishes some schema changes after the commit, both UIs keep the warning unless the server refused before that or
everything was taken back. ClickHouse, Cassandra and DynamoDB have
no transactions; the web's send dialog warns there: `This database applies statements one at a time. If one fails, the ones before it stay applied.`
{{< /callout >}}

## Engine differences

{{< tabs >}}
{{< tab name="PostgreSQL" >}}
Everything on this page. Type changes use `USING col::type`. An identity can be added, changed and dropped; a generated
column cannot get another expression (see [Extra, identity and generated columns](#extra-identity-and-generated-columns)). A column
whose default is `nextval()` of a sequence it owns is shown with `extra` = `serial`. Greenplum and Vertica use the same
planner; Redshift too, without indexes.
{{< /tab >}}
{{< tab name="MySQL / MariaDB" >}}
One `ALTER TABLE` per plan, and a second one when a foreign key is changed and keeps its name; `CHANGE COLUMN` for renames, `MODIFY COLUMN` for other changes, `FIRST` / `AFTER` for
moves. Comments, collations, `on update`, generated expressions and, on MariaDB, a column's own `CHECK` are kept. DDL is not transactional (see the warning
above). SingleStore has no foreign keys.
{{< /tab >}}
{{< tab name="ClickHouse" >}}
Columns can be added, dropped, renamed, retyped, given or relieved of a default, and moved (`FIRST` / `AFTER`).
Nullable is the `Nullable(T)` wrapper: ticking Null writes `Nullable(String)`, unticking unwraps it (`Array`, `Map`,
`Tuple` and `LowCardinality` are never wrapped). The sorting key (primary key) cannot change, indexes are not edited
here, and there are no foreign keys. A table rename is `RENAME TABLE`.
{{< /tab >}}
{{< tab name="Cassandra" >}}
You can add and drop regular columns (with `STATIC` when `extra` says `static`) and rename primary key columns. A
column's type, its key role, NOT NULL and static setting cannot change; there are no defaults and no foreign keys; the
primary key and the table name are fixed. Each refusal names the alternative, for example
`column total: Cassandra cannot change a column's type (int to bigint): add a new column, copy the data, drop the old one`.
Indexes are dropped before and created after the column changes, because Cassandra refuses to drop an indexed column.
{{< /tab >}}
{{< tab name="DynamoDB" >}}
A DynamoDB table declares only its key attributes and index keys (types `S`, `N`, `B`). On an existing table you can add
or drop global secondary indexes, and add an attribute only as the key of a new index. Attributes cannot be renamed,
retyped or dropped, the primary key cannot change, and the table cannot be renamed; each refusal says why (`types
belong to the items, not the table`).
{{< /tab >}}
{{< /tabs >}}

MongoDB and Redis have no table structure to edit.
