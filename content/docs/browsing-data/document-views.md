---
title: Document views
description: The Json and Tree views for MongoDB, Redis, DynamoDB and Elasticsearch, how Redis key types are shown, and what the grid means for Cassandra.
weight: 110
---

Engines without fixed columns get two extra views of a collection, key or item set next to the grid: {{< key "C-d J" >}} (`show_json`) shows each record as JSON, {{< key "C-d T" >}} (`show_tree`) as a collapsible tree. The browser has the same two buttons in the tab's toolbar. Both views are for reading: edit in the grid ({{< key "C-d (" >}}, `show_data`).

**MongoDB**: a collection is paged as documents; the grid flattens the top-level fields into columns and nested fields show as JSON cells. The filter bar accepts field conditions or a raw filter document, which is parsed as a document (never evaluated); `$where`, `$function` and `$accumulator` are refused. Edits become update documents keyed by `_id`.

**Redis**: the sidebar folds keys on `:` into folders. Each key type has its own shape: strings are one value, hashes become field/value rows, lists and sets one element per row, sorted sets score/member rows, and streams are paged by entry id. The key's TTL is shown beside its name in the sidebar; no edit in the grid sets it, use `EXPIRE` in an editor tab. Deleting list elements is done by index, and every write checks the key type first before running inside `MULTI`.

**DynamoDB**: a table is read a page at a time, with a `Query` when a filter pins the partition key and a `Scan` otherwise. Items show as JSON with their attribute types, and edits become [PartiQL statements](../../engines/dynamodb/#how-edits-become-statements) on the item's key. The Json and Tree views apply here as on MongoDB.

**Elasticsearch**: the documents of an index are the rows, the top-level fields of its mapping the columns. The Json and Tree views show the whole document, with fields the mapping does not know. An edit sends only the changed fields and is refused when someone else changed the document first.

**Cassandra**: tables are relational enough for the ordinary grid; the sidebar is organised by keyspace and the preview shows CQL. On Cassandra, DynamoDB and Elasticsearch, which have no subqueries, [**Load more**](../../sql-editor/results/#load-more) runs the statement again to get further rows of a query result.

Engine specifics are collected under [Engines](../../engines/).
