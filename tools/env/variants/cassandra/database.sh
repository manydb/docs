#!/usr/bin/env bash
# The compose seed of Cassandra, which `make up` does not load (the engine's integration tests do). It can stay.
set -euo pipefail
[ "$1" != up ] || ${DOCKER:-docker} exec -i manydb-test-cassandra-1 cqlsh -u manydb -p manydb < "$(dirname "$0")/../../../../../engine/testdata/seed/cassandra.cql" 2>&1 | { grep -viE 'warning|^$|^Recommendation|^Materialized views are' || true; }
