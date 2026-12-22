---
title: libSQL and Turso
description: What manydb supports on a libSQL server and on Turso, its hosted service, and how to sign in with a token.
weight: 107
---

libSQL is SQLite behind a server; Turso is libSQL as a hosted service. manydb talks to both over HTTP (the "Hrana" protocol), with two driver names: `libsql` for a server of your own and `turso` for the service. What the [SQLite](../sqlite/) page says about types, columns and SQL holds here too.

```toml
[[connection]]
name = "local sqld"
driver = "libsql"
host = "127.0.0.1"        # port 8080 on this machine, 443 elsewhere, unless you set one

[[connection]]
name = "shop on Turso"
driver = "turso"
host = "shop-myorg.turso.io"
password_cmd = "turso db tokens create shop"
```

As a URL: `libsql://127.0.0.1:8080`, `turso://:TOKEN@shop-myorg.turso.io`. The URL that `turso db show` prints (`libsql://shop-myorg.turso.io`) is recognised as Turso, and an `authToken=` in a URL goes to the password.

- **Password** is the token. A libSQL server that asks for none needs none; Turso always does.
- `turso` uses `https`. So does `libsql`, on port 443, because the token travels with every request. Only a server on this machine (`localhost`, `127.0.0.1`), **SSL mode** `disable` (`?tls=0` in a URL) or an `http://` in the host means plain HTTP, on port 8080.

## What works

- Tables, views, indexes, triggers and foreign keys, the structure editor, clone, rename, truncate and drop, import and export, as on SQLite.
- Editing rows. The changes of one commit are sent as one batch that the server applies or rolls back as a whole.
- 64-bit integers, blobs and NULL arrive exactly as stored.
- **Explain** shows the plan tree.
- Cancelling a query closes the request; the server stops the statement.

## Details and limits

- **Turso is tested against a recorded protocol, not a live account.** The libSQL driver is tested against a real server.
- **No open transactions.** `BEGIN`, `COMMIT`, `ROLLBACK` and `SAVEPOINT` in the editor are refused: the server drops an idle connection after a few seconds and would roll your work back without a word. Commits from the grid are atomic all the same.
- A connection is one database: there is no database to switch to, create or drop. Make databases with the `turso` command.
- `read_only = true` is checked by manydb. On Turso, a token made with `--read-only` makes the server refuse writes as well.
- No process list, user management, backup or restore.
