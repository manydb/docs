#!/usr/bin/env bash
# Writes a private copy of the docs config to a folder: docs/tools/shots/config-copy.sh DIR [VARIANT [DATADIR]]
# VARIANT is a folder of docs/tools/env/variants: its config.toml replaces the docs one, its connections.toml is added to
# the docs connections, and its connections.sed changes the docs connections. @VARIANT@ in either file becomes the path of that folder. Its state.json
# is merged into the state.json of DATADIR (a copy of docs/tools/env/data).
set -euo pipefail
tools="$(cd "$(dirname "$0")/.." && pwd)"; dir=${1:?folder}; variant=${2:-}; data=${3:-}
mkdir -p "$dir"; cp -R "$tools/env/config/." "$dir/"
[ -n "$variant" ] || exit 0
v="$tools/env/variants/$variant"; [ -d "$v" ] || { echo "no variant $variant in $tools/env/variants" >&2; exit 1; }
[ ! -f "$v/config.toml" ] || sed "s|@VARIANT@|$v|g" "$v/config.toml" > "$dir/manydb/config.toml"
[ ! -f "$v/connections.sed" ] || { c="$dir/manydb/connections.toml"; sed -f "$v/connections.sed" "$c" > "$c.new" && mv "$c.new" "$c"; }
[ ! -f "$v/connections.toml" ] || { echo; sed "s|@VARIANT@|$v|g" "$v/connections.toml"; } >> "$dir/manydb/connections.toml"
if [ -n "$data" ] && [ -f "$v/state.json" ]; then
  python3 - "$data/manydb/state.json" "$v/state.json" <<'PY'
import json, os, sys
state = json.load(open(sys.argv[1])) if os.path.exists(sys.argv[1]) else {}
state.update(json.load(open(sys.argv[2])))
json.dump(state, open(sys.argv[1], "w"))
PY
fi
