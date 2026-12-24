#!/usr/bin/env bash
# The database shop_tools: a copy of the demo data plus the two schemas of the diffs and the table of the imports. It is not
# shop itself because the terminal pictures of shop show every schema. up makes it, each empties the import table, down drops it.
set -euo pipefail
seed="$(cd "$(dirname "$0")/../../../seed" && pwd)"
sql() { ${DOCKER:-docker} exec -i manydb-test-postgres-1 psql -U manydb -d "$1" -v ON_ERROR_STOP=1 -q 2>&1 | { grep -v NOTICE || true; }; }
drop() { echo "DROP DATABASE IF EXISTS shop_tools WITH (FORCE)" | sql postgres; }
case $1 in
  up) drop; echo "CREATE DATABASE shop_tools" | sql postgres; cat "$seed/postgres-shop.sql" "$seed/tools-diff.sql" "$seed/io.sql" | sql shop_tools; echo "VACUUM ANALYZE" | sql shop_tools;;
  each) { cat "$seed/io.sql"; echo "DROP TABLE IF EXISTS docs_io_feed;"; } | sql shop_tools;;
  down) drop;;
esac
