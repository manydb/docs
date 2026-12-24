# Documentation tooling

Everything here regenerates the screenshots in `docs/static/img` against the compose test databases
(`make up` in the `engine` repository) plus the demo "shop" dataset.

```sh
(cd engine && make up)                    # test databases
docs/tools/seed.sh                        # demo data (re-runnable)
docs/tools/forward.py &                   # the databases on their usual ports, which the docs connections use
(cd engine && make web build)             # the binary the screenshots use (engine/manydb)
docs/tools/serve.sh &                     # web UI on http://127.0.0.1:7797/#token=devtoken (docs config, not yours)
docs/tools/tui-shot.sh -o docs/static/img/tui/example.png -c "Shop (Postgres)" -- sleep:2 C-d e
node docs/tools/web-shot.mjs --out docs/static/img/web/example.png --steps '[{"click":"text=Shop (Postgres)"},{"wait":1500}]'
```

The TUI script needs `tmux` and `freeze` (`brew install charmbracelet/tap/freeze`); the web script needs
`npm install` in this folder once (`npx playwright install chromium`). Both run with `XDG_CONFIG_HOME` and
`XDG_DATA_HOME` pointing at `docs/tools/env`, so your own `~/.config/manydb` is never read or written.

A few pictures need more than the demo data: the schema and data diffs a database `shop_tools` (`tools/seed/tools-diff.sql` says
how to make it), the process list a MySQL user (`tools/env/variants/process-list/connections.sed`), ClickHouse a database `analytics`
(`tools/env/variants/analytics/connections.sed`). Drop them afterwards. A
variant's `connections.sed` changes the docs connections for the pictures that name the variant in `shots.log`.

## Layout

This repository used to be the `docs` folder of the engine repository, and the tooling still writes its paths
from the folder above it. Clone the repositories side by side and run the commands from that folder:

```
manydb/
  engine/    github.com/manydb/engine (the binary, `make up` for the test databases)
  docs/      this repository, cloned as `docs`
  website/   github.com/manydb/website (its clips are recorded with these tools)
```

Set `MANYDB_BIN` to use a binary from somewhere else.
