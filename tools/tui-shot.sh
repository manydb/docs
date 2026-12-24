#!/usr/bin/env bash
# Runs the terminal UI in a terminal of its own (term.py), sends keys, and renders the screen to PNG.
#
#   docs/tools/tui-shot.sh -o docs/static/img/tui/grid.png -c "Shop (Postgres)" -- sleep:2 j j C-d s
#
# Options
#   -o FILE        output PNG (required). The plain-text screen is printed to stdout so you can check it.
#   -c NAME        connection to open at start (passed as the argument to manydb); omit for the connection list
#   -a ARGS        extra arguments for manydb, one string (e.g. -a "-keys")
#   -s COLSxROWS   terminal size (default 150x42)
#   -b SECONDS     wait after start before the first key (default 2)
#   -d SECONDS     wait between keys (default 0.4)
#   -H             run in the home folder (with -a "--config .config/manydb/config.toml" no path of your machine is shown)
#   -t             also write the raw ANSI capture next to the PNG (FILE.ansi)
#   -S             write FILE.svg and no PNG (reshoot.py draws many at once)
# Keys: C-d, M-f, S-Tab, Enter, Escape, Tab, Up, Down, BSpace, F5, plain letters (term.py has the list).
# Special tokens:  sleep:N  (wait N seconds)   type:TEXT  (type TEXT literally, spaces allowed when quoted)
#                  wait:REGEX  (wait until the screen matches, 10 seconds at most)
set -euo pipefail
source "$(dirname "$0")/env.sh"
# Every invocation is appended to docs/tools/shots.log so a screenshot can be regenerated later (docs/tools/reshoot.sh, which replays it and adds no line).
[ -n "${MANYDB_RESHOOT:-}" ] || printf 'tui\t%s\n' "$(printf '%q ' "$@")" >> "$(dirname "$0")/shots.log"
out=""; conn=""; extra=""; size="150x42"; boot=2; delay=0.4; ansi=0; home=0; draw=1
while getopts "o:c:a:s:b:d:tHS" opt; do
  case $opt in
    o) out=$OPTARG;; c) conn=$OPTARG;; a) extra=$OPTARG;; s) size=$OPTARG;; b) boot=$OPTARG;; d) delay=$OPTARG;; t) ansi=1;; H) home=1;; S) draw=0;;
    *) exit 2;;
  esac
done
shift $((OPTIND-1))
[ -n "$out" ] || { echo "need -o out.png" >&2; exit 2; }
cmd="env ${MANYDB_DOCS_ENV:-} $MANYDB_BIN $extra"
[ -n "$conn" ] && cmd="$cmd \"$conn\""
[ $home = 1 ] && cmd="cd && $cmd"
[ -n "${MANYDB_DOCS_HOME:-}" ] && cmd="export HOME=\"$MANYDB_DOCS_HOME\"; $cmd"
mkdir -p "$(dirname "$out")"
svg="${out%.png}.svg"
raw="$out.ansi"  # beside the picture: freeze wants a file
trap 'rm -f "$raw"' EXIT
TERM_HIDE="${MANYDB_DOCS_HOME:-}" python3 "$(dirname "$0")/term.py" "$size" "$boot" "$delay" "$raw" "$cmd; rc=\$?; [ \$rc = 0 ] || { echo; echo \"[manydb exited with \$rc]\"; }; sleep 600" "$@"
freeze --language ansi --font.family "JetBrains Mono, Menlo, monospace" --font.size 13 --line-height 1.2 --window --padding "18,22,18,22" --margin 0 --background "#1a1b26" -o "$svg" "$raw" >/dev/null </dev/null
[ $ansi = 0 ] || trap - EXIT
[ $draw = 1 ] || exit 0
node "$(dirname "$0")/svg2png.mjs" "$svg" "$out"
rm -f "$svg"
echo "wrote $out" >&2
