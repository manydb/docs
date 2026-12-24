---
title: Elasticsearch
description: Browse and edit Elasticsearch and OpenSearch indices with manydb, in the grid, as JSON or as a tree, and run SQL or raw requests.
weight: 110
---

The `elasticsearch` driver works with Elasticsearch 7.10 and later, and with OpenSearch. It uses the HTTP API.

```toml
[[connection]]
name = "search"
driver = "elasticsearch"
host = "search.example.com"   # port 9200 unless you set one
user = "elastic"
password = "ask"
ssl_mode = "verify-full"
```

As a URL: `elasticsearch://elastic:PASSWORD@search.example.com:9200?sslmode=verify-full`. `opensearch://` means the same driver.

- With a **User**, manydb signs in with user and password.
- Without a user, the password is an **API key**: either the encoded form or `id:api_key`.
- `ssl_mode` empty means plain HTTP. A host written as `https://…` turns TLS on.

## Indices as tables

An index is a table; an alias or a data stream is a view. Each document is a row: `_id` is the key, the top-level fields of the mapping are the columns, and an object or a list sits in its cell as JSON. Hidden indices are left out.

- {{< key "C-d J" >}} and {{< key "C-d T" >}} show the page as documents, in the [Json and Tree views](../../browsing-data/document-views/).
- Paging reads one point in time, so it can go past 10,000 documents and does not skip or repeat any.
- `text` fields are filtered by phrase, or exactly through their `keyword` sub-field. They can be sorted only when they have one.
- A `keyword` field, or sub-field, does not index a text longer than its `ignore_above` (256 characters in the default mapping). Filters on a column find those documents all the same: manydb reads the text from the document, with a runtime field. See the limits below.
- A **Raw** filter takes the query string syntax: `status:paid AND total:>100`.
- The objects in a field of type `nested` are searched too, at any depth: by **Any column**, by Search in database, and by `=`, Contains, Not contains, Has prefix and Has suffix on the column itself.
- A **Raw** filter on a `nested` field holds only fields of that one field, without NOT: `items.city:Oslo AND items.qty:>2` finds the documents with one object that has both. Put other conditions in a filter of their own. A raw word without a field name does not look into nested fields, and the result message says so.

## Editing

An edit sends only the fields you changed. manydb adds the version of the row you edited (`if_seq_no` and `if_primary_term`), so a document that someone else changed since that row was loaded is not overwritten: the commit stops and says so, also when the document is gone. The same table read again in another tab or by an export does not change that. An undo or a data comparison reads the versions when it is planned. Clear a field with `DEFAULT` to remove it from the document; `NULL` stores a null.

There are no transactions. When one change of a commit fails, the error says how many were already applied.

## The editor

SQL and raw requests both work:

```
SELECT name, total FROM orders WHERE total > 100 ORDER BY total DESC;

GET /orders/_mapping

POST /orders/_search
{"query": {"match": {"note": "urgent"}}, "size": 5}
```

A request is a method and a path on one line, with a JSON body below it. The path starts with a slash. `POST /_query` runs ES|QL and shows its result as a table.

[Safe mode](../../safety/safe-mode/) and `read_only` treat SQL as SQL. Of the requests, `GET`, `HEAD` and `POST` to the search and query endpoints are reads. Everything else is a write.

## Details and limits

- **OpenSearch and API keys with restricted rights are tested against a recorded protocol**; Elasticsearch 8 is tested against a real server.
- Aliases and data streams are read only in the grid. Edit the index behind them.
- Fields that are not in the mapping are not columns; you see them in the Json view.
- A text that is itself a JSON list, such as `[1,2]`, is stored as a list when it is typed into a cell. Use a raw request or a JSON import to store it as text.
- A JSON [export](../../import-export/export/) holds whole documents, and the [import](../../import-export/import/) reads them back, with fields the mapping does not have yet.
- On a connection with masked columns a raw search shows its documents only, without aggregations, suggestions or highlights, and other answers that could show a masked value under another name are refused. For an alias, a data stream or a pattern a rule counts by its column name alone, whatever table it names.
- Texts longer than `ignore_above`:
  - OpenSearch, Elasticsearch before 7.11 and clusters that allow no scripts cannot read them for a filter. **Contains** then finds whole words in a `text` field, the other filters miss these documents, and the result message says how many there are. Counts and exports do not say so.
  - A text of more than 1,000,000 characters, and those after the first 100 long ones in one list, are not looked into on any server.
  - Sorting puts these documents where the ones without a value go, and **Any column** and Search in database find the long texts of a `text` field by single words only.
- `IS NULL` and `IS NOT NULL` are refused on a `binary` field without `doc_values`: its index does not say which documents have a value.
- Mappings and indices are changed with raw requests. There is no structure editor, bulk update, schema diff, explain, process list, user management or backup.
