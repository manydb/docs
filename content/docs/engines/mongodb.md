---
title: MongoDB
description: What manydb supports on MongoDB, from authSource and TLS to collections as tables, sampled columns, raw filter documents, update documents, the shell evaluator and its safe-mode allow-list.
weight: 90
---

MongoDB (`driver = "mongodb"`) uses the official Go driver. In manydb a **collection is a table** and a document is a row. Its columns are the fields found in a sample of the collection, and nested documents and arrays show as JSON, with Json and Tree views for whole documents. The editor runs MongoDB shell JavaScript (`db.orders.find({...})`) or raw command documents. Your edits become `insertOne`, `updateOne` and `deleteOne` calls.

{{< ui tui="engines-mongodb" web="engines-mongodb" >}}The `customers` collection of the demo `shop` database. `_id` is the key; `tags` (an array) and `address` (a document) show as JSON. The web sidebar calls the group **Collections**; the dimmed numbers are estimated document counts.{{< /ui >}}

## Connecting

| Field | Default | Meaning on MongoDB |
|---|---|---|
| `host` / `port` | `127.0.0.1` / `27017` | One server, connected directly (no replica-set discovery). `mongodb+srv://` URLs are refused: `mongodb+srv:// is not supported (DNS seed lists); use mongodb://host:port`. |
| `user` / `password` | — | SCRAM login. Without a user, manydb still checks that the server lets you list collections, so a server that needs a login fails at connect, not later. |
| `database` | `test` | The database to open. Switch with {{< key "C-d k" >}}, or `use shop` in the editor. |
| `options.authSource` | `admin` | The database the user is defined in. It is the only option the driver reads. |
| `ssl_mode`, `ssl_ca`, `ssl_cert`, `ssl_key` | plain text | `require` encrypts without checking the certificate, `verify-ca` checks the chain, `verify-full` or `verify-identity` the host name too. |
| `bootstrap` | — | Shell statements run once after connecting. |
| `read_only` | off | Checked by manydb, not by the server; see the [capability matrix](../capabilities/#safety-and-transport). |

The pool holds eight connections and server selection times out after 10 seconds. A URL may carry `?authSource=admin&tls=true` (`ssl=true` works too).

{{< callout type="info" >}}
MongoDB has no opportunistic TLS: `ssl_mode = prefer` and an empty `ssl_mode` connect in **plain text**.
{{< /callout >}}

## Sidebar

Collections and views of the current database, sorted by name, without `system.*`. A user whose role covers single collections sees those. Each collection shows `estimatedDocumentCount()`, fetched eight at a time. {{< key "C-d k" >}} lists the databases you are authorised for.

## Columns, values and paging

The columns come from a sample of the first 100 documents: `_id` first, then every field in the order it was first seen. Each field gets the type it had in the sample (`string`, `int`, `double`, `objectId`, `date`, …), or `mixed` when documents disagree. A field that appears only in later documents is a column on the pages that hold such a document, and not on the others.

Rows come from `find(filter).sort(…).skip(offset).limit(n)`. A sort that no index can serve gets `_id` as its last key, so documents with equal values keep their place from page to page. A field whose name has a dot or starts with `$` is sorted through an aggregation, without an index. With an index on the sort field the sort stays as it is, with or without a filter, so the server can walk the index ([one case](../../reference/known-limits/) where ties can still move). The footer count is `estimatedDocumentCount()`. **Count exactly**, and any filtered count, run `countDocuments(filter)`.

{{< ui tui="engines-mongodb-json" web="engines-mongodb-json" >}}The Json view ({{< key "C-d J" >}}) shows every document whole, in extended JSON: a date is `{"$date": "2023-02-11T00:00:00Z"}`.{{< /ui >}}

## Filters

The filter bar builds a query document. Values are converted to the field's sampled type: `5` against an `int` field is the number 5. On a `mixed` field a value matches everything the grid shows as that text: a number both the number and the string (`{"$in": [5, "5"]}`), and likewise dates, booleans and `ObjectId`s. A field that the sample does not know, because it first appears in a later document, gets its type from the documents that have it. Binary data matches whatever its subtype.

| Operator | Query |
|---|---|
| `=`, `<>`, `<`, `>`, `<=`, `>=` | `$eq`, `$ne`, `$lt`, `$gt`, `$lte`, `$gte` |
| `IN`, `NOT IN` | `$in`, `$nin` (comma-separated; quote a value with a comma, `'a,b', 'c'`) |
| `IS NULL`, `IS NOT NULL` | `{field: null}`, `{"$ne": null}`; an array that holds a null is not NULL |
| `BETWEEN a AND b` | `{"$gte": a, "$lte": b}` (`$not` for NOT BETWEEN) |
| `LIKE` | an anchored regex from `%` and `_` |
| Contains, Not contains, Has prefix, Has suffix | case-insensitive regexes |

The text operators match numbers, dates, booleans and `ObjectId`s by the text the grid shows; the server converts them, so no index helps. That needs MongoDB 4.2, and a field whose name has a dot or starts with `$` needs 5.0. On a document or an array they look at every value inside, down to 12 levels, and not at the field names. On an array, `=` matches one element or the whole array written as JSON. Contains does not look into binary values, UUIDs included. `=` on a document takes its JSON and matches it exactly.

The **Any column** filter joins one condition per sampled field with `$or`. For negative operators (Not contains, `<>`, `NOT IN`, NOT BETWEEN) it uses `$and`, so "no field contains x". The text operators, `=` and `<>` also look at the values inside documents and arrays, and at fields that the sample does not have. That reads every document.

The **raw filter** takes a query document. Extended JSON (`{"total": {"$gt": 100}}`) and shell style (`{total: {$gt: 100}, _id: ObjectId("…")}`) both work. Shell-style text is parsed as a document literal and must contain nothing executable. Only values and the BSON helpers `ObjectId`, `ISODate`, `NumberLong`, `NumberInt`, `NumberDecimal`, `Date`, `RegExp`, `UUID`, `BinData`, `Timestamp`, `MinKey`, `MaxKey`, `Long`, `Int32`, `Double` and `Decimal128`, and the numbers `NaN` and `Infinity`, are allowed. Anything else is refused with `not a plain document: only values and BSON helpers like ObjectId() are allowed here`. Operators that run JavaScript on the server are refused too: `$where, $function and $accumulator are not allowed in a filter`.

## How edits become statements

Edits are previewed as shell statements. The commit sends their values to the server as they are, without running the text as JavaScript, so odd field names and the order of fields survive:

- Insert: `db.customers.insertOne({"_id": ObjectId("…"), "email": "…", …})`. A new `_id` is generated when you leave it empty.
- Update: `db.customers.updateOne({"_id": …}, {"$set": {"country": "CA"}})`. A cell set to DEFAULT goes into `$unset` instead.
- Delete: `db.customers.deleteOne({"_id": …})`.

Before planning an update or a delete, manydb reads the documents by `_id`, so the statement carries the stored `_id` (`1` and `"1"` are different documents) and a changed value keeps the type it has in that document: an int64 stays an int64, a string of digits stays a string, binary data keeps its subtype. Only a field the document does not have yet takes the sampled type. The text of a nested document or a list has to stay valid JSON (`field n: not valid JSON: …`); a text in its place goes in double quotes. A document that is gone is refused (`customers has no document with _id 7 any more: reload the table`), also when it goes between the preview and the commit. A duplicated document keeps the types of the original too, nested values included. A UUID shows and is typed as `00112233-4455-6677-8899-aabbccddeeff`. A field whose name has a dot or starts with `$` is written with `$setField` (MongoDB 5.0 or later). A collection whose name is not a plain identifier, or clashes with a `db` method, is written `db.getCollection("name")`.

{{< ui tui="engines-mongodb-preview" web="engines-mongodb-preview" >}}One edited field becomes an `updateOne` with `$set`. The web dialog adds that MongoDB applies statements one at a time.{{< /ui >}}

MongoDB commits are **not atomic**: statements run one after another, and the first failure stops the commit with the earlier ones applied. When the server refuses the first one, nothing is saved and the message says so; after a cancel or a lost connection the commit is reported as not confirmed. New documents that follow each other go in one `insertMany`, which stops at the first refused document in the same way.

## Collection operations

| Operation | Statement |
|---|---|
| Drop | `db.c.drop()` |
| Truncate | `db.c.deleteMany({})` |
| Rename | `db.c.renameCollection("new")` |
| Clone with data | `db.createCollection("new", {…})` with the options of the original when it has any, `db.c.aggregate([{"$match": {}}, {"$out": "new"}])`, then one `createIndex` for each index |
| Clone without data | the same without the `aggregate`: an empty collection with the options and indexes |
| Create database | `db.getSiblingDB("d").createCollection("first")`, since MongoDB creates databases lazily: give the first collection's name |
| Drop database | `db.getSiblingDB("d").dropDatabase()` |

A clone has the validation, the collation, the capped size, the time series settings and all indexes of the original (unique, partial, text, expiry). Two things are not copied, and the dialog says so: a shard key and Atlas Search indexes. A capped collection is copied with `$merge`, because the server refuses `$out` into one, and documents that are older than the validator and break it are copied too (`bypassDocumentValidation`). The documents of a time series collection can be copied from MongoDB 7.0.3 on; an older server refuses that step, and the clone stays empty.

Rename and clone refuse an existing target (`collection "new" already exists`), since `$out` would silently replace it. **DDL** prints the collection's options and `createIndex` calls for each index except `_id_`; a view prints `db.createView(name, source, pipeline)`. The **Index** view lists the indexes. Collections have no fixed structure, so the structure editor answers `MongoDB collections have no fixed structure to edit`.

## Shell editor

The editor evaluates MongoDB shell JavaScript in an embedded JavaScript engine (goja), bound to the current database:

- `db.<collection>` and `db.getCollection("name")`, `db.getSiblingDB("other")`, `db.getCollectionNames()`, `db.createCollection()`, `db.createView()`, `db.dropDatabase()`, `db.runCommand({...})`, `db.adminCommand({...})`.
- On a collection: `find`, `findOne`, `aggregate`, `countDocuments` (also `count`), `estimatedDocumentCount`, `distinct`, `insertOne`, `insertMany` (also `insert`), `updateOne`, `updateMany`, `replaceOne`, `deleteOne`, `deleteMany` (also `remove`), `createIndex`, `dropIndex`, `getIndexes`, `drop`, `renameCollection`.
- On a cursor: `sort`, `limit`, `skip`, `project`/`projection`, `pretty`, `toArray`, `forEach`, `map`, `hasNext`, `next`, `itcount`, `count`.
- `use db`, `show dbs`, `show databases`, `show collections` and `show tables`, as in `mongosh`.
- The delete, update and replace methods need a filter, as in `mongosh`: `deleteMany()` is refused, `deleteMany({})` deletes every document. `remove(filter, true)` and `remove(filter, {justOne: true})` delete one document.
- Options are passed on: `collation`, `hint`, `let`, `comment` and `maxTimeMS` on the reads, updates and deletes that know them, `upsert`, `arrayFilters` and `sort` (MongoDB 8.0) on updates, `ordered` on `insertMany`, and `sort`, `skip`, `limit` and `projection` as the third argument of `find`. An option that manydb does not pass on, such as `writeConcern`, is refused by name and nothing runs. `mongosh` leaves out an option it does not know.
- `updateOne` and `updateMany` need update operators (`$set`, …) or a pipeline, and `replaceOne` refuses them, as in `mongosh`.
- `Long("…")`, `Int32()`, `Double()` and `Decimal128("…")` work as well as `NumberLong`, `NumberInt` and `NumberDecimal`. An int64 beyond 2^53 reaches a script as `{"$numberLong": "…"}`, so it is not rounded; smaller ones are plain numbers.
- `NaN`, `Infinity` and `-0` are sent as those doubles. `undefined` is sent as `null`, as in `mongosh`, so `deleteMany({_id: undefined})` does not match every document. A function, a `Map`, a `Set` or an invalid date in an argument is refused.
- A `;` inside brackets or a function body does not end the statement. A statement that does not parse is sent as a whole and fails as a whole, together with what follows it: close its brackets first. Each statement runs on its own: a variable set in one is not there in the next.
- Other methods answer with their name and what to use instead, usually `db.runCommand({...})`.
- On a connection with [masked columns](../../safety/audit-and-masking/#column-masking) the result and the `print()` output of a script are hidden, because the fields cannot be followed through JavaScript.
- `print()` output is shown. A raw command document, `{"listCollections": 1}`, is sent as `runCommand`, and the cursor's further batches are read up to the row limit and then closed on the server.

Completion offers these methods after `db.<collection>.` and after a closing `)`: `find`, `findOne`, `aggregate`, `count`, `insertOne`, `insertMany`, `updateOne`, `updateMany`, `deleteOne`, `deleteMany`, `sort`, `limit`, `skip` and `project`. Write results read like `insertedId: …`, `inserted 3 documents`, `matched 1, modified 1` or `deleted 2`.

## Safe mode

manydb parses a shell statement with the engine that runs it. It counts as read-only only when it is a chain of allowed methods on `db` and every argument is literal data (values, arithmetic on them, and the BSON helpers). The allowed methods are `find`, `findOne`, `countDocuments`, `count`, `estimatedDocumentCount`, `distinct`, `aggregate`, `getIndexes`, `getCollectionNames`, `getCollectionInfos`, `getCollection`, `getSiblingDB`, `getName`, `stats`, the cursor methods (`sort`, `limit`, `skip`, `project`, `toArray`, `explain`, `hint`, `batchSize`, …), and `runCommand` or `adminCommand` with a command document that is a read. The allow-list fails safe: `forEach` with a function, `deleteMany`, a variable, a template string, member access by string (`db.c["deleteMany"]()`), a computed key, and a document with a `$out`, `$merge`, `$where`, `$function` or `$accumulator` key all ask first. `use db` and `show …` are reads. A command document is read-only when its first key is `find`, `aggregate`, `count`, `distinct`, `listCollections`, `listDatabases`, `ping`, `buildInfo`, `serverStatus`, `dbStats`, `collStats`, `listIndexes`, `hello` or `isMaster`.

## Tools

- **Process list**: `currentOp`, with the op type as state and the command as JSON. Kill runs `killOp` with the numeric id, or the `shard:123` string on mongos.
- **Backup / restore**: `mongodump` and `mongorestore` (archive files).
- No user management, explain or triggers.

## Limits

- `toArray()` and `forEach()` stop at 50,000 documents.
- Columns come from the first 100 documents. A field that appears only later is a column [only on the pages that hold it](#columns-values-and-paging), can be filtered by name and shows in the Json view. An export of the whole collection has them.
- A cancelled `updateMany` or `deleteMany` stops, but the documents it had changed by then stay changed.
- A commit is not a transaction.
