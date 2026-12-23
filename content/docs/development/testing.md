---
title: Testing
description: Unit, parity, driver, end-to-end and web tests; the Docker test databases with every port and credential; what CI runs.
weight: 20
---

There are five layers of tests (the fifth, browser tests of the web app, is at the end of this page). The first four are: Go unit tests that need nothing, parity tests that keep the two front ends identical (their own page: [Parity]({{< relref "parity" >}})), integration tests that need the Docker test databases, and TypeScript tests for the pure modules of the web app. This page lists the command for each, the databases behind `make up`, and what the CI workflows run.

## The commands

These run in the `engine` repository:

| Command | What it runs | Needs |
|---|---|---|
| `make test` | `go vet ./... && go test ./...` | Go. The integration tests are compiled but skip themselves. |
| `make parity` | The parity subset of the Go tests. See [Parity]({{< relref "parity" >}}). | Go, and the `web` repository cloned next to `engine` (or `MANYDB_WEB_SRC`) |
| `make up` | Starts the test databases (below) and seeds Redis. | Docker |
| `make smoke` | `MANYDB_INTEGRATION=1 go test -count=1 ./...`: every test, including the ones against the databases. | `make up` first |
| `make down` | `docker compose down -v`: stops the databases and deletes their volumes. | Docker |
| `go test -fuzz=FuzzSplit ./internal/db` | The fuzz tests (below). | Go |

These run in the `web` repository, after `npm ci`:

| Command | What it runs | Needs |
|---|---|---|
| `npm run typecheck` | `tsc --noEmit` | Node |
| `npm test` | the [unit tests](#web-tests-npm-test) | Node 22.18 or newer |
| `npm run test:e2e` | the [browser tests](#browser-tests-npm-run-teste2e) | Chromium for Playwright, `npm run build` done, and a built `../engine/manydb` |

`make test` takes about a minute on a laptop; `internal/ui` is the slowest package. Run one package with `go test ./internal/db/...`, one test with `-run TestName`.

## The test databases: `make up` and `make down`

`docker-compose.yml` defines the Compose project `manydb-test`. Every port is bound to `127.0.0.1` and uses a non-default host port, so the databases never clash with a real server and are not reachable from the network. The user, password and database are `manydb` everywhere unless the table says otherwise.

| Service | Image | Host port | Credentials | Seed |
|---|---|---|---|---|
| `postgres` | `postgres:16` | 55432 | user `manydb`, password `manydb`, database `manydb` | `testdata/seed/postgres.sql` (an `initdb.d` script) |
| `mysql` | `mysql:8.4` | 53306 | `manydb` / `manydb`, database `manydb`; root password `root` | `testdata/seed/mysql.sql` |
| `clickhouse` | `clickhouse/clickhouse-server:24.8` | 59000 (native), 58123 (HTTP) | `manydb` / `manydb`, database `manydb`, access management on | `testdata/seed/clickhouse.sql` |
| `redis` | `redis:7` | 56379 | password `manydb` (no user name) | `testdata/seed/redis.txt`, loaded by the one-shot `redis-seed` service |
| `mongo` | `mongo:7` | 57017 | `manydb` / `manydb`, `authSource=admin` | `testdata/seed/mongo.js` |
| `mariadb` | `mariadb:11.4` | 53307 | `manydb` / `manydb`, database `manydb`; root password `root` | `testdata/seed/mariadb.sql` |
| `cockroach` | `cockroachdb/cockroach:v26.4.2` | 56257 | `manydb` (insecure mode, no password, granted `admin`), database `manydb` | `testdata/seed/cockroach-admin.sql`, `testdata/seed/cockroach.sql` (the PostgreSQL seed with `serial_normalization = sql_sequence`) |
| `cassandra` | `cassandra:5.0` | 59042 | `manydb` / `manydb` (superuser role) | `testdata/seed/cassandra.cql`, applied by the Cassandra tests |
| `mssql` | `mcr.microsoft.com/mssql/server:2022-latest` | 51433 | `sa` / `Manydb_1234`; each test creates and drops its own database | none: the tests seed themselves |
| `oracle` | `gvenzl/oracle-free:23-slim` | 51521 | `manydb` / `manydb`, service `FREEPDB1` | none: the tests seed themselves |
| `bigquery` | `ghcr.io/goccy/bigquery-emulator:latest` | 59050 | none (an emulator), project `manydb`, dataset `main` | none |
| `libsql` | `ghcr.io/tursodatabase/libsql-server:latest` | 58080 | none | none: the tests seed themselves |
| `elasticsearch` | `docker.elastic.co/elasticsearch/elasticsearch:8.15.0` | 59200 | `elastic` / `manydb`, plain HTTP | none: the tests seed themselves |
| `influxdb` | `influxdb:1.8` | 58086 | `manydb` / `manydb`, database `manydb` | none: the tests seed themselves |
| `influxdb3` | `influxdb:3-core` | 58181 | none; kept in memory | none: the tests seed themselves |
| `dynamodb` | `amazon/dynamodb-local:latest` | 58000 | any key pair (DynamoDB Local does not check); the tests use `manydb` / `manydb`, region `us-east-1` | `testdata/seed/dynamodb.json`, created by the DynamoDB tests |

Details worth knowing:

- `make up` is `docker compose up -d --wait postgres mysql clickhouse redis mongo mariadb cassandra dynamodb cockroach mssql oracle bigquery libsql elasticsearch influxdb influxdb3 && docker compose run --rm redis-seed`. `--wait` blocks until every health check passes, so Cassandra (the slowest) can take a minute or two on a cold start.
- The `initdb.d` seeds for PostgreSQL, MySQL, ClickHouse, MariaDB, CockroachDB and MongoDB run only when the data directory is empty, which is why `make down` uses `-v`: bring them down and up again to get a pristine seed.
- `redis-seed` pipes `redis.txt` through `redis-cli`; its first line is `FLUSHALL`, so re-running it resets the data set.
- Cassandra is started with a patched `cassandra.yaml` (password authentication, user-defined functions and materialized views switched on). Its health check doubles as set-up: it logs in as the default superuser and creates the `manydb` role.
- DynamoDB Local runs `-inMemory -sharedDb`: restarting the container empties it.
- The Redis seed has keys of every type (strings, a hash, a list, a set, a sorted set, a stream, a JSON string); the SQL seeds define the tables the driver tests assert on.

The databases for the documentation screenshots (the demo "shop" data set) sit on the same containers and are loaded by `tools/seed.sh` in the docs repository; see [Documentation]({{< relref "documentation" >}}).

## `make smoke`: the integration tests

Setting `MANYDB_INTEGRATION=1` un-skips every test that talks to a real server. Each test connects to the URL in an environment variable and falls back to the Compose defaults:

| Variable | Default |
|---|---|
| `MANYDB_TEST_URL_POSTGRES` | `postgresql://manydb:manydb@127.0.0.1:55432/manydb` |
| `MANYDB_TEST_URL_MYSQL` | `mysql://manydb:manydb@127.0.0.1:53306/manydb` |
| `MANYDB_TEST_URL_MARIADB` | `mariadb://manydb:manydb@127.0.0.1:53307/manydb` |
| `MANYDB_TEST_URL_COCKROACH` | `cockroachdb://manydb@127.0.0.1:56257/manydb?sslmode=disable` |
| `MANYDB_TEST_URL_CLICKHOUSE` | `clickhouse://manydb:manydb@127.0.0.1:59000/manydb` |
| `MANYDB_TEST_URL_REDIS` | `redis://:manydb@127.0.0.1:56379/0` |
| `MANYDB_TEST_URL_MONGODB` | `mongodb://manydb:manydb@127.0.0.1:57017/manydb?authSource=admin` |
| `MANYDB_TEST_URL_CASSANDRA` | `cassandra://manydb:manydb@127.0.0.1:59042/manydb` |
| `MANYDB_TEST_URL_DYNAMODB` | `dynamodb://manydb:manydb@127.0.0.1:58000/?region=us-east-1` |
| `MANYDB_TEST_URL_MSSQL` | `sqlserver://sa:Manydb_1234@127.0.0.1:51433/master` |
| `MANYDB_TEST_URL_ORACLE` | `oracle://manydb:manydb@127.0.0.1:51521/FREEPDB1` |
| `MANYDB_TEST_URL_BIGQUERY` | `bigquery://127.0.0.1:59050/manydb?dataset=main` |
| `MANYDB_TEST_URL_LIBSQL` | `libsql://127.0.0.1:58080` |
| `MANYDB_TEST_URL_ELASTICSEARCH` | `elasticsearch://elastic:manydb@127.0.0.1:59200` |
| `MANYDB_TEST_URL_INFLUXDB` | `influxdb://manydb:manydb@127.0.0.1:58086/manydb` |
| `MANYDB_TEST_URL_INFLUXDB3` | `influxdb://127.0.0.1:58181/manydb` |
| `MANYDB_TEST_POSTGRES` | `postgres://manydb:manydb@127.0.0.1:55432/manydb` (the web server round trip only) |
| `MANYDB_TEST_CURSOR_URLS` | none: a comma-separated list of PostgreSQL, MySQL, MariaDB and SQL Server URLs for the open-result tests in `internal/db/all` (SQL Server: a database with `READ_COMMITTED_SNAPSHOT` on). Use `127.0.0.1`: the tests open `localhost` as the other program |

Point them at other servers to test your own instances; the tests create objects with throwaway names and drop them afterwards.

### Driver tests

One `*_integration_test.go` file per driver in `internal/db/<engine>/`. Between them they cover, per engine and as far as the engine supports it:

- opening a session, wrong passwords, bootstrap commands, unknown options, `UseDatabase`;
- the catalog: databases, schemas, objects, columns, indexes, triggers, foreign keys, DDL and the "Copy script as" texts, compared with the seed;
- reading rows (sorting, filters, paging, exact and estimated counts, big-table and stream paging) and running statements (`Exec` values, row limits, writes, cancel by context, concurrent use);
- `Plan` and `Apply` round trips: edit, insert, delete, atomicity of a batch, and that a failed DDL batch stops and reports what ran;
- `PlanTable` and `PlanAdmin`: structure edits, clone, rename, truncate, create and drop databases, schemas, sequences;
- process lists and kill, users (PostgreSQL and MySQL), `SetSchema` and transaction state on a pinned PostgreSQL connection;
- engine specifics: PostgreSQL timestamptz round trip and a connection dropped under the pool, MariaDB system-versioned tables, MongoDB raw filters staying inert and cursor types, Redis bounded loads and stream paging, Cassandra SAI filters and counters, DynamoDB PartiQL classification and paging, and that the lexer agrees with the server about where strings and comments end.

### End-to-end UI tests

`internal/ui/e2e_test.go` and its siblings drive the real terminal model (`NewApp`) with key presses, in process (no pseudo-terminal), against a real database. `e2eSQL` is run for PostgreSQL (`TestE2EPostgres`), MySQL (`TestE2EMySQL`) and MariaDB (`TestE2EMariaDB`); Cassandra and DynamoDB have their own variants because their SQL differs. Each run:

1. creates a table and fills it from the SQL editor (`prefix e`, then run all);
2. opens it from the sidebar, edits a cell, commits (`prefix s`) and checks the value on the server;
3. adds a row through the grid and commits;
4. deletes a row and commits;
5. adds a column in the structure editor and commits;
6. edits a query result in place (a plain single-table `SELECT` with its key is editable) and commits;
7. checks that the history holds both `editor` and `gui` statements.

The DynamoDB variant ends with the structure editor's refusal of what DynamoDB cannot do. The table names start with `manydb_e2e_` and are dropped on cleanup.

`internal/web/postgres_integration_test.go` (`TestPostgresRoundTrip`) is the web counterpart: a real server (`httptest`) and a real PostgreSQL, open a session, read rows, plan an edit, apply it, verify, and restore the original value. The browser-driven tests of the web app are described under "Browser tests" below.

## Unit tests without a database

- `internal/ui` uses a `harness` with a fake session (`fake_test.go`): it feeds key presses to the Bubble Tea model and asserts on the rendered screen, pending changes and the statements that reached the fake. Most behaviour of the terminal UI is tested this way.
- `internal/web` uses `newEnv`: a real `Server` behind `httptest` with a fake session, so every handler is called over HTTP with a bearer token.
- `main_test.go` and `commands_test.go` cover the command-line flags, completion scripts, `-mcp-config` snippets, `-bugreport` masking and `-check-update`.
- Packages such as `internal/db` (splitter, classifier, planner, filter SQL), `internal/importer`, `internal/export`, `internal/sqlfmt`, `internal/store`, `internal/config` and `internal/keymap` test their pure logic directly.

## Fuzz tests

`internal/db/fuzz_test.go` has two fuzz targets. In a normal `go test` run they only execute their seed corpus. To fuzz:

```sh
go test -fuzz=FuzzSplit -fuzztime=60s ./internal/db
go test -fuzz=FuzzIsReadOnly -fuzztime=60s ./internal/db
```

- `FuzzSplit` checks, for the PostgreSQL, MySQL, ClickHouse, MongoDB and Redis splitters, that every statement's `Start`/`End` match its text, that statements do not overlap, and that whatever the splitter leaves between statements is never code. A splitter that disagrees with the server about where a string or comment ends could hide a write from the safe-mode classifier, which is why this is fuzzed.
- `FuzzIsReadOnly` runs the safe-mode classifier on arbitrary text for every dialect and requires that it never panics.

## Web tests: `npm test`

`node --test tests/*.test.mjs` runs the files in `tests/` of the web repository (one per pure module: `keys`, `pending`, `grid`, `menus`, `completion`, `import`, `tabledef`, and so on). The files are listed with a glob because Node 22 does not accept a bare directory argument to `--test`. They import the `.ts` modules directly, so the Node you run them with has to strip TypeScript types by itself (Node 22.18 or newer, or 23.6 or newer; CI uses Node 22, which resolves to a release past 22.18; `engines` in `package.json` says the same). The tests do not need a browser or a running server. Run one file with `node --test tests/pending.test.mjs`, or `npm run test:keys` for the key-notation tests.

## CI

Each code repository has its own `.github/workflows/ci.yml`, with one job on `ubuntu-latest`.

**engine**, on every pull request, on pushes to `main` and `dev`, and on tags:

1. `make web && test -s internal/web/dist/index.html`: the pinned web app downloads and is not empty.
2. Check out the web source for the parity tests: on `main` and tags the pinned release, elsewhere the branch of the same name in `manydb/web` when there is one, else its `dev`.
3. `go vet ./... && test -z "$(gofmt -l .)"`: vet, and every file must be `gofmt`-clean.
4. `make parity`.
5. `go test -race ./...`: everything, with the race detector.
6. `go test ./internal/ui -run TestNoKeyWaitsForTheServer`: on its own, because it is too slow under the race detector.
7. `make up`, then `make smoke`: the integration and end-to-end tests against the Compose databases.
8. `make down`, also when a step failed.

**web**, on every pull request and on pushes to `main` and `dev`:

1. `npm ci`, `npm run typecheck`, `npm test`, `npm run build`.
2. Build the engine: the branch of the same name when there is one, else `dev`.
3. `make parity` in the engine, against this source.
4. The browser tests. The Playwright report is uploaded when they fail.

So a feature with a half in each repository uses the same branch name in both, and each CI run tests the two halves together.

Neither runs goreleaser or `make docker`. The docs repository has only `pages.yml`, which builds and publishes the site on pushes to `main`. Nothing checks a pull request there: build the site by hand before you open one (see [Documentation]({{< relref "documentation" >}})).

## Engines without a container

- **SQLite** needs nothing: its tests always run, against files in a temporary folder.
- **DuckDB** tests run when the `duckdb` command-line tool is on the PATH and skip themselves otherwise.
- **Snowflake** has no emulator. Its tests run against a fake SQL API server in the test process, written from Snowflake's documentation: they check the requests manydb sends and how it reads the documented answers, not Snowflake itself.
- **Turso**, **Cloudflare D1** and **Athena** have no free local server. Their tests run against a fake server that answers in the documented shapes (paging, errors, an expired token, a cancelled query, large integers). The same holds for **InfluxDB 2.x** and **OpenSearch**.
- **BigQuery** has both: a fake REST server for the cases an emulator cannot produce (paging, slow jobs, quota errors, credentials) and the emulator above for a real round trip.

## Browser tests: `npm run test:e2e`

`e2e/` in the web repository holds Playwright tests that drive the real web app in Chromium. The app comes from `dist/`, served by `vite preview` in front of a real engine: `e2e/server.mjs` starts `../engine/manydb --frontend` with a throwaway configuration (its own config and data folders, so nothing of yours is read or written) and four SQLite connections it seeds itself: plain, masked, alert mode and read-only. The specs cover the connections page, browsing, the sidebar over schemas of up to 20,000 tables, the SQL editor, staged edits (preview, discard, send with confirmation), safe mode, a read-only connection, masking, the prefix key, Parquet in the export dialog, scheduled queries, the audit log and notebook reports.

```sh
(cd ../engine && go build -o manydb .)   # the engine the tests start
npx playwright install chromium          # once
npm run build                            # the app under test
npm run test:e2e
```

`MANYDB_BIN` names another binary and `MANYDB_E2E_PORT` another port (default 7812). CI runs them after the parity step.

## Latency and load

`MANYDB_LATENCY=1 go test -run TestLatency -v .` times connect, object list, first page and count on every
engine against the test containers, prints a table, and fails a step that takes over three seconds.

A whole-table export reads the table in one go where the driver can (`db.RowStreamer`), else walks a table with one
integer key by key rather than by `OFFSET`, and the Excel format is streamed to a temp file.
`TestTablePagesHoldEveryRow`, `TestTableExportWhileWritten` and `TestTableExportThatIsHeldUp` count the different rows of
a big table without a key over all its pages and in its export, on every server a `MANYDB_TEST_URL_*` variable names. `TestExportWalksByKeyOnEveryEngine` (with `MANYDB_INTEGRATION=1`) checks the walk on
every SQL engine.
