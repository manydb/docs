#!/usr/bin/env bash
# Replays docs/tools/shots.log (the last recorded invocation per output file) to regenerate screenshots.
#   docs/tools/reshoot.sh                 # every screenshot
#   docs/tools/reshoot.sh browsing-       # only outputs whose name contains the text
# The web pictures need a running server; a throwaway one keeps what the shots change out of the docs data:
#   docs/tools/shots/serve-copy.sh 7798 &   then   MANYDB_WEB_PORT=7798 docs/tools/reshoot.sh static/img/web/
# Terminal pictures always run with private copies of the docs config and data in a home folder of their own.
# A line that starts with tui:NAME or web:NAME needs the config of docs/tools/env/variants/NAME: this script makes the copy
# and, for the web, starts a server of its own for it on the next port.
set -uo pipefail
here="$(cd "$(dirname "$0")" && pwd)"; root="$(cd "$here/../.." && pwd)"; cd "$root"
filter="${1:-}"
source "$here/env.sh"; export MANYDB_RESHOOT=1
# keep the last line per output path
python3 - "$here/shots.log" "$filter" <<'PY' > "$here/.reshoot-plan"
import sys, re, shlex
log, filt = sys.argv[1], sys.argv[2]
last = {}
for line in open(log):
    kind, _, args = line.rstrip("\n").partition("\t")
    toks = shlex.split(args)
    out = None
    if kind.split(":")[0] == "tui":
        for i, t in enumerate(toks):
            if t == "-o" and i + 1 < len(toks): out = toks[i + 1]
    else:
        for i, t in enumerate(toks):
            if t == "--out" and i + 1 < len(toks): out = toks[i + 1]
    if out and (not filt or filt in out): last[out] = (kind, args)
for out, (kind, args) in last.items(): print(f"{kind}\t{args}")
PY
n=0; fail=0; gone=0
while IFS=$'\t' read -r kind args; do
  n=$((n+1)); variant=""; case $kind in *:*) variant=${kind#*:}; kind=${kind%%:*};; esac
  if [ "$kind" = tui ]; then  # a home folder of its own, so that no shot sees what an earlier one left or shows a path of this machine
    d=$(mktemp -d); cp -R docs/tools/env/data "$d/data"; docs/tools/shots/config-copy.sh "$d/.config" "$variant" "$d/data"
    MANYDB_DOCS_HOME=$d MANYDB_DOCS_CONFIG=$d/.config MANYDB_DOCS_DATA=$d/data eval "docs/tools/tui-shot.sh $args" >/dev/null 2>&1 || { fail=$((fail+1)); echo "FAILED tui${variant:+:$variant} $args" >&2; }
    rm -rf "$d"
  elif script=$(sed -nE 's/.*--script ([^ ]+).*/\1/p' <<<"$args"); [ -n "$script" ] && [ ! -f "$script" ]; then
    gone=$((gone+1)); echo "NO STEPS (the script $(basename "$script") was not kept): $(sed -nE 's/.*--out ([^ ]+).*/\1/p' <<<"$args")" >&2
  elif [ -n "$variant" ]; then
    port=$((MANYDB_WEB_PORT+1)); env -u MANYDB_DOCS_CONFIG docs/tools/shots/serve-copy.sh $port "$variant" >/dev/null 2>&1 & pid=$!
    for _ in 1 2 3 4 5 6 7 8 9 10; do curl -fsS -o /dev/null "http://127.0.0.1:$port/" 2>/dev/null && break; sleep 0.5; done
    # kill -0: our server must be the one that answers, not another one on that port
    { kill -0 $pid 2>/dev/null && eval "node docs/tools/web-shot.mjs $args --base http://127.0.0.1:$port" >/dev/null 2>&1; } || { fail=$((fail+1)); echo "FAILED web:$variant $args" >&2; }
    kill $pid 2>/dev/null; wait $pid 2>/dev/null
  else
    # a table's filter bar and sort are remembered: without this a shot shows what an earlier one left
    for t in orders customers; do "$here/shots/reset.sh" "Shop (Postgres)" shop "public.$t" 2>/dev/null; done
    eval "node docs/tools/web-shot.mjs $args" >/dev/null 2>&1 || { fail=$((fail+1)); echo "FAILED web $args" >&2; }
  fi
done < "$here/.reshoot-plan"
rm -f "$here/.reshoot-plan"
echo "reshot $((n-gone)) screenshots, $fail failed; $gone have no steps"
