---
title: Redis
description: What manydb supports on Redis, from db indexes, TLS and ACL users to keys as tables, folders by colon, stream paging, list deletes, MULTI/EXEC under WATCH and bounded replies.
weight: 80
---

Redis (`driver = "redis"`) uses go-redis. In manydb every **key is a table**. The sidebar lists keys, folded into folders at each `:`. Opening a key shows its elements as rows whose columns depend on the key's type, and your edits become Redis commands that run in one `MULTI`/`EXEC`. The "database" is the **db index**. The SQL editor takes Redis commands, one per statement.

{{< ui tui="engines-redis" web="engines-redis" >}}The hash `shop:product:1`, opened from the folders `shop` › `product`. A hash has the columns `field` and `value`; the sidebar shows each key's type and, for keys that expire, the time left in seconds (`ttl …`, cut where the sidebar is narrow).{{< /ui >}}

## Connecting

| Field | Default | Meaning on Redis |
|---|---|---|
| `host` / `port` | `127.0.0.1` / `6379` | The server. A single node: Cluster and Sentinel are not supported. |
| `user` | — | The ACL user name (Redis 6+). Leave it empty for `requirepass`. |
| `password` | — | `AUTH` password. |
| `database` | `0` | The db index, a number. Anything else fails with `redis database must be a db index, got "x"`. |
| `ssl_mode`, `ssl_ca`, `ssl_cert`, `ssl_key` | plain text | See below. |
| `bootstrap` | — | Commands sent on every new connection (`CLIENT SETNAME manydb`). `SELECT n` picks the database of the session. |
| `read_only` | off | Checked by manydb, not by the server; see the [capability matrix](../capabilities/#safety-and-transport). |
| `encoding`, `options` | — | Not used. |

The URL is `redis://user:password@host:6379/2` (db index 2) or `rediss://…`, which sets `ssl_mode = require`. The pool holds eight connections; a dial times out after five seconds and connecting gives up after ten (`no answer from host:6379 within 10s`).

{{< callout type="info" >}}
Redis has no opportunistic TLS: `ssl_mode = prefer` (and an empty `ssl_mode`) connect in **plain text**. Use `require` for TLS without certificate checks, `verify-ca` to check the chain against `ssl_ca`, `verify-full` or `verify-identity` to check the host name too.
{{< /callout >}}

## Db indexes

{{< key "C-d k" >}} lists the db indexes `0` to `databases - 1`, from `CONFIG GET databases`, or 16 when the server does not answer. Opening one reconnects to it. In the editor, `SELECT 3` switches the whole session and answers `OK, now using db 3`. Edits staged before that belong to the other db: the web drops them, and the terminal refuses to send them until you switch back (`these rows are from 0, but the connection is now on 3: switch back to send the changes`). **Drop…** in the menu of the open db index runs `FLUSHDB`, after you type its number: every key in it is deleted, and the db index stays open. The server empties only the db index you are in, so on another one the answer is `only the open db index can be emptied; open 3 first`.

## Sidebar: keys and folders

Keys are listed with `SCAN … COUNT 1000`, sorted by name, at most 10,000 of them, each with its `TYPE` and, when it expires, its TTL in seconds. A key whose type the ACL user may not read is listed as `no access`. Names are split at every `:` into folders (`shop:product:1` sits in `shop` › `product`, labelled `1`). A folder shows how many keys it holds. A folder with a single key inside is merged into one line (`events:stream`), and a name that is both a key and a folder prefix shows both.

With more than 10,000 keys the sidebar says how many it lists and how many there are (`10,000 of 500,006 keys`), and the count of a folder gets a `+`: the folder can hold more keys than the list shows. **The filter then searches the whole db**, not only the list. The same goes for Open Anything and for the completion in the editor. manydb asks the server with `SCAN … MATCH`, never with `KEYS`, in small steps that other clients can run between. A new letter stops the search for the text before it. A search shows at most 1,000 matches and ends after 10 seconds, and says so when it did; type more of the name then. What was found stays in the list until you reload it.

- Text without a `*` finds keys that contain it, in upper or lower case (`^text` and `text$` anchor it). `?`, `[` and `\` are ordinary characters.
- Text with a `*` is a pattern for the whole name, as `MATCH` reads it: `user:*:name`, `session:4?:*`, `log:[ab]*`. Upper and lower case are the same here, too. Patterns work on a short list as well.

In the terminal, `l` or Right opens a folder, `h` or Left closes it, Space toggles it and `Enter` opens a key. In the web, click a folder to open or close it.

## Key types as tables

| Type | Columns | Read with | Notes |
|---|---|---|---|
| `string` | `value` | `GET` | One row. |
| `hash` | `field`, `value` | `HSCAN` | |
| `list` | `index`, `value` | `LRANGE` | `index` is the element's position. |
| `set` | `member` | `SSCAN` | |
| `zset` | `member`, `score` | `ZRANGE … WITHSCORES` | Ordered by score. |
| `stream` | `id`, `fields` | `XRANGE` | `fields` is the entry as JSON, its fields in the order they were added. A field that was added more than once shows its values as a list (`XADD st * a 1 a 2` shows `{"a":["1","2"]}`), and bytes that are not text show as `\x…`. Read-only. |
| `ReJSON-RL` (RedisJSON) | `value` | `JSON.GET` | Read-only. |

Other types (`vectorset`, module types) fail with `unsupported redis type "x"`. A key that has gone says `key "x" does not exist`. Values that are not valid UTF-8 are kept as bytes and show as `\x` and their hex digits; editing one in that form writes bytes again. A key whose name is not valid UTF-8, or starts with a double quote, is listed quoted, as in a command (`"k\xff"`). The Json and Tree views ({{< key "C-d J" >}}, {{< key "C-d T" >}}) show each row as a document.

## Paging, filtering and counting

- Lists and sorted sets page by position (`LRANGE start stop`).
- Hashes and sets have no stable positions: each page scans from the start and skips what came before. A page cannot start deeper than 100,000 elements (`offset 200000 is too deep for a hash key (at most 100000): its elements have no stable positions, filter instead`).
- Streams page by entry ID. manydb remembers where the last pages started and ended, so the next page continues with `XRANGE key (lastid + COUNT n` instead of reading from the head again. The marks are dropped when the stream's first entry or (Redis 7) its max-deleted ID changes.
- Filters and sorts are applied in memory, on at most 100,000 elements of the key (the result is marked truncated beyond that). Supported operators: `=`, `<>`, `LIKE` (`%` and `_`), Contains, Not contains, Has prefix and Has suffix, all case-sensitive. The filter bar lists only these. Raw filters are refused (`raw filters are not supported for redis`). A sort compares numbers as numbers and anything else as text.
- The count is exact: `HLEN`, `LLEN`, `SCARD`, `ZCARD` or `XLEN`, 1 for a string, or the number of filtered elements.

## How edits become statements

Each change becomes one or more commands. **Preview** ({{< key "C-d P" >}}) shows them exactly as they will be sent:

| Type | Insert | Update | Delete |
|---|---|---|---|
| `string` | `SET key value` | `SET key value KEEPTTL` (the TTL stays) | `DEL key` |
| `hash` | `HSET key field value` | `HSET key field value`; a renamed field is `HSET key new value` + `HDEL key old` | `HDEL key field` |
| `list` | `RPUSH key value` | `LSET key index value` (the index itself cannot change) | `LSET key index <marker>` + `LREM key 1 <marker>` |
| `set` | `SADD key member` | `SADD key new` + `SREM key old` | `SREM key member` |
| `zset` | `ZADD key score member` (score 0 when empty) | `ZADD key score member`; a renamed member is `ZADD` + `ZREM`, keeping its score | `ZREM key member` |

A new or renamed field or member that already exists is refused (`field "a" already exists`), and so is a second row in a string key. A key goes with its last element, and its TTL with it, so a commit writes first and removes last: a key whose elements are all replaced, in the grid or by [Data diff](/docs/tools/data-diff/), keeps its TTL. A row that is deleted and added again in the same commit is one write (`SET key value KEEPTTL` for a string). For a list, the removals (`LREM`) also come last because each one moves the elements after it. A list index is only a place, so an edit holds the element it was made on: when another element has that place by now, the edit is refused (`the list changed since it was loaded: element 3 is not the one shown; reload it`), also after a reconnect. The browser reads the rows again at a reconnect, keeps the staged changes whose element is still in its place and drops the others with a message.

When the key has become one of another type since you opened it, nothing is sent: `key "k" is now a string, not a hash: reload it; nothing was sent`.

Redis has no NULL and no DEFAULT. Setting a cell to either fails with `redis has no NULL` / `redis has no DEFAULT`. Editing a stream or a JSON key fails with `a stream key is read-only`.

{{< ui tui="engines-redis-list-delete" web="engines-redis-list-delete" >}}Deleting the element at index 1 of a list. `LREM` removes by value and would hit the first duplicate, so the chosen index is first overwritten with a unique marker, and the marker is removed.{{< /ui >}}

### Commit: MULTI/EXEC under WATCH

A commit sends every command in one `MULTI`/`EXEC`, under `WATCH` of every key it touches. First it checks that each key still has the type the plan assumed and that what the edit touches is as it was at the preview. `MULTI` only aborts on errors found while queueing, so a wrong type would otherwise fail halfway.

Other fields and elements of the key can change as often as they like. `WATCH` aborts on any write to a key, so manydb tries again for half a second, and then does the checks and the writes in one script (`EVAL`), with nothing in between. These refuse a commit:

- A key whose type changed: `key "k" is now a list, not a hash; nothing was applied`.
- A value or score that you edit, rename or delete and that someone else changed after the preview: `"a" was changed by someone else since the preview; look at it and commit again`. A change between opening the key and the preview does not refuse it: your value replaces the newer one.
- A new name that someone else took after the preview: `"n" was added by someone else since the preview; reload the key`.
- A user who may not run `EVAL`, on a key that is written to all the time: `other clients write to the key all the time, …; nothing was applied: commit again`.
- A key, field or member that an edit or a delete names and that is not there any more, because its TTL ran out or another client removed it: `no row matches the key: it was changed or deleted by someone else; reload the table`. Nothing is applied, so an expired key does not come back without its TTL. The preview checks this too.
- A command that fails inside `EXEC` (Redis runs the others anyway): `statement 2 (…): …; statements 1, 3 were applied and cannot be rolled back`.

## Key operations

| Operation | Command |
|---|---|
| Rename | `RENAME old new`. Refused when `new` exists (`key "new" already exists`), since `RENAME` would overwrite it. |
| Clone | `COPY key new` (Redis 6.2+); always with data: `redis cannot clone a key without its data`. |
| Drop, Truncate | `DEL key` |
| **DDL** | `TYPE`, `TTL`, `ENCODING` (`OBJECT ENCODING`) and `MEMORY … bytes` (`MEMORY USAGE`) |
| Create script | The commands that recreate the key (`HSET key f1 v1 f2 v2 …`, `RPUSH`, `SADD`, `ZADD`, one `XADD` per entry, `JSON.SET`) plus `EXPIRE` when it has a TTL. A key with more than 100,000 elements is `too large to script`. |
| Select script | `HSCAN key 0 COUNT 100`, `LRANGE key 0 99`, `SSCAN`, `ZRANGE key 0 99 WITHSCORES`, `XRANGE key - + COUNT 100`, `JSON.GET` or `GET` |

Redis keys have no structure to edit: the structure editor answers `redis keys have no table structure to edit`.

## Command editor

Each statement is one command line, split like `redis-cli` does: `"double quotes"` with `\n`, `\t` and `\xHH` escapes, `'single quotes'` taken literally, and a closing quote must be followed by a space (`closing quote must be followed by a space`). Command names are highlighted.

Every command runs on its own single-connection client. Cancel ({{< key "C-d ." >}}) closes it, which is the only way to stop a blocking command such as `BLPOP` or `SUBSCRIBE`. For the same reason `MULTI`, `EXEC`, `DISCARD`, `WATCH` and `UNWATCH` are refused: they could not hold for the next command. Use `EVAL` to run several commands in one step. A command is sent once and never retried. Replies are rendered by shape:

- `OK` and nil (`(nil)`) as a message;
- a string as one `value` row;
- an array as `index`/`value` rows, a map as `key`/`value` rows sorted by key, nested replies as JSON text;
- empty replies as `(empty array)` or `(empty map)`.

Replies are bounded: an array or map longer than the row limit ({{< key "C-d L" >}}) stops there and is marked truncated, so `KEYS *` or `HGETALL` on a huge key does not flood the UI.

## Safe mode

Redis commands are classified with an allow-list of read commands: `GET`, `MGET`, `GETRANGE`, `STRLEN`, `EXISTS`, `TYPE`, `TTL`, `PTTL`, `EXPIRETIME`, `KEYS`, `SCAN`, `RANDOMKEY`, `DBSIZE`, the `H*`, `L*`, `S*` and `Z*` readers (`HGETALL`, `LRANGE`, `SMEMBERS`, `ZRANGE`, `ZSCORE`, …), `XLEN`, `XRANGE`, `XREVRANGE`, `XINFO`, `PING`, `INFO`, `TIME`, `ECHO`, `BITCOUNT`, `BITPOS`, `GETBIT`, `PFCOUNT`, `GEODIST`, `GEOPOS`, `GEOSEARCH`, `JSON.GET`, `LASTSAVE`, `SELECT`, `DUMP`, `XREAD`, `XPENDING`, `COMMAND`, `PUBSUB`, `ROLE` and the `_RO` forms (`SORT_RO`, `EVAL_RO`, …). `CONFIG`, `CLIENT`, `MEMORY`, `OBJECT`, `SLOWLOG`, `LATENCY` and `ACL` count as reads only with a reading subcommand (`CONFIG GET`, `CLIENT LIST`, `MEMORY USAGE`, `OBJECT ENCODING`, `SLOWLOG GET`, `ACL WHOAMI`, …). Every other command asks under Alert Mode 2 and Safe Mode 2.

## Tools

- **Process list** ({{< key "C-d ." >}}): `CLIENT LIST`, with address and name as the state and the last command as the query. Kill sends `CLIENT KILL ID <id>`.
- **Backup** ({{< key "C-d b" >}}): `redis-cli --rdb <file>` with the password in `REDISCLI_AUTH` and `--tls` when `ssl_mode` is `require` or one of the `verify` modes. **Restore** is refused: `redis restore: stop the server and copy the RDB file into its data directory`.
- No user management, explain, triggers or indexes.

## Limits

- The sidebar lists 10,000 keys, in the order `SCAN` returns them; the filter finds the others (see [Sidebar](#sidebar-keys-and-folders)). On a very large db a search can end after 10 seconds before it has seen every key; the whole name of a key is always found. **Search in database** looks into the listed keys and into those you name.
- Filtering, sorting and the create script load at most 100,000 elements of one key. An export has no such limit, also with a filter: it reads the whole key.
- An export of a hash, a set or a sorted set is in the order of its fields or members up to 100,000 elements, and in the order the server returns them (`HSCAN`, `SSCAN`, `ZSCAN`) above that. A list and a stream keep their own order. A list of more than 100,000 elements is read in several steps: when others take elements from its head or add some there meanwhile, the export ends with an error, because it would repeat or leave out elements. So does an export whose key expires.
- On Redis 6, deleting an entry in the middle of a stream (`XDEL`) is not noticed by the stream marks. Reloading from the first page resets them.
- `json:doc` in the demo data is a plain `string` because the test server has no RedisJSON module; JSON keys need the module loaded.
