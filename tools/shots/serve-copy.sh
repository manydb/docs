#!/usr/bin/env bash
# A throwaway web server for shots that must not touch (or be touched by) the shared docs server: it runs on its own port
# with private copies of the docs data and config (or MANYDB_DOCS_CONFIG if you point it at a prepared config folder).
#   nohup docs/tools/shots/serve-copy.sh 7798 >/dev/null 2>&1 &      then   node docs/tools/web-shot.mjs --base http://127.0.0.1:7798 ...
#   docs/tools/shots/serve-copy.sh 7799 jade-dark                    with a config of docs/tools/env/variants
# Stop it afterwards (kill the pid; it is a plain manydb --frontend process). The copy is in $TMPDIR/manydb-shots-<port>.
set -euo pipefail
cd "$(dirname "$0")/../../.."
port=${1:?port}
root="${TMPDIR:-/tmp}/manydb-shots-$port"; rm -rf "$root"; mkdir -p "$root"
cp -R docs/tools/env/data "$root/data"
if [ -z "${MANYDB_DOCS_CONFIG:-}" ]; then docs/tools/shots/config-copy.sh "$root/config" "${2:-}" "$root/data"; else cp -R "$MANYDB_DOCS_CONFIG" "$root/config"; fi
export MANYDB_DOCS_CONFIG="$root/config" MANYDB_DOCS_DATA="$root/data" MANYDB_WEB_PORT=$port
exec docs/tools/serve.sh
