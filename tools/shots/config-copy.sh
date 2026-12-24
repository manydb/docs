#!/usr/bin/env bash
# Writes a private copy of the docs config to a folder: docs/tools/shots/config-copy.sh DIR [VARIANT [DATADIR]]
# VARIANT is a folder of docs/tools/env/variants: its config.toml replaces the docs one, its connections.toml is added to
# the docs connections, and its connections.sed changes the docs connections. @VARIANT@ in either file becomes the path of that
# folder. DATADIR is a copy of docs/tools/env/data: it gets the state of the demo user (env/state.json: the tables opened last,
# the open query tabs), changed by the variant's state.json, and the files of the variant's data folder.
set -euo pipefail
tools="$(cd "$(dirname "$0")/.." && pwd)"; dir=${1:?folder}; variant=${2:-}; data=${3:-}; v="$tools/env/variants/$variant"
[ -d "$v" ] || { echo "no variant $variant in $tools/env/variants" >&2; exit 1; }
mkdir -p "$dir"; cp -R "$tools/env/config/." "$dir/"
if [ -n "$data" ]; then
  python3 - "$data/manydb/state.json" "$tools/env/state.json" "$v/state.json" <<'PY'
import json, os, sys
state = {}
for f in sys.argv[2:]:
    if os.path.exists(f): state.update(json.load(open(f)))
json.dump(state, open(sys.argv[1], "w"))
PY
fi
[ -n "$variant" ] || exit 0
[ -z "$data" ] || [ ! -d "$v/data" ] || cp -R "$v/data/." "$data/manydb/"
[ ! -f "$v/config.toml" ] || sed "s|@VARIANT@|$v|g" "$v/config.toml" > "$dir/manydb/config.toml"
[ ! -f "$v/connections.sed" ] || { c="$dir/manydb/connections.toml"; sed -f "$v/connections.sed" "$c" > "$c.new" && mv "$c.new" "$c"; }
[ ! -f "$v/connections.toml" ] || { echo; sed "s|@VARIANT@|$v|g" "$v/connections.toml"; } >> "$dir/manydb/connections.toml"
