#!/usr/bin/env bash
# The ClickHouse database analytics: the demo tables only, because the engine's tests leave theirs in `manydb`.
set -euo pipefail
sql() { ${DOCKER:-docker} exec -i manydb-test-clickhouse-1 clickhouse-client -n; }
case $1 in
  up)
    { echo "DROP DATABASE IF EXISTS analytics; CREATE DATABASE analytics;"
      for t in customers events orders; do echo "CREATE TABLE analytics.$t AS manydb.$t; INSERT INTO analytics.$t SELECT * FROM manydb.$t;"; done
      echo "CREATE VIEW analytics.paid_orders AS SELECT * FROM analytics.orders WHERE status = 'paid';"; } | sql;;
  down) echo "DROP DATABASE IF EXISTS analytics" | sql;;
esac
