# Documentation tooling

Everything here takes the screenshots in `docs/static/img` from the real program, against the compose test databases
(`make up` in the `engine` repository) plus the demo "shop" dataset.

```sh
(cd engine && make up)                    # test databases
docs/tools/seed.sh                        # demo data (re-runnable)
docs/tools/forward.py &                   # the databases on their usual ports, which the docs connections use
(cd engine && make web build)             # the binary the screenshots use (engine/manydb)
docs/tools/reshoot.sh --check             # takes every picture again and says which ones would change
docs/tools/reshoot.sh browsing-           # the same for some of them, and replaces those that changed
```

`reshoot.sh` runs the recorded steps of each picture (`shots.log`, one line per picture; `tools/shots/*.mjs` hold the longer ones)
against the program and compares the result with the committed file. Look at `docs/tools/.reshoot/diff` (old above new) before you
commit a changed picture. A picture must have a line there: `NO STEPS` in the output names one that has not.

A new picture, or new steps for an old one (both add their line to `shots.log`):

```sh
docs/tools/tui-shot.sh -o docs/static/img/tui/example.png -c "Shop (Postgres)" -- sleep:2 C-d e
docs/tools/serve.sh &                     # web UI on http://127.0.0.1:7797/#token=devtoken (docs config, not yours)
node docs/tools/web-shot.mjs --out docs/static/img/web/example.png --steps '[{"click":"text=Shop (Postgres)"},{"wait":1500}]'
```

## What it needs

`reshoot.sh` checks this before it starts and names everything that is missing:

- the program: `engine/manydb`, or the one that `MANYDB_BIN` names;
- Node with `npm install` run in this folder once (`npx playwright install chromium`), `ffmpeg` and Go;
- for the terminal pictures [`freeze`](https://github.com/charmbracelet/freeze) (`brew install charmbracelet/tap/freeze`), Python 3
  (`term.py` is the terminal; `tmux` is not needed any more) and the font JetBrains Mono or its Nerd Font build. The font is read
  from its file, in the usual font folders or in `MANYDB_FONT_DIR`, because Chromium does not find every installed font.

It does not check the databases: the compose ones must be up, seeded and forwarded as above. `DOCKER=podman` (or another tool
with the same commands) is used in place of `docker`. Cassandra is needed for `engines-cassandra` only (`engine/` must be cloned next to `docs/` for its seed), a local `redis-cli` for the
Redis backup pictures, and port 51003 must be free for `automation-mcp-*`.

The server must hold no other databases or tables for `workspace-database-picker` and `engines-dynamodb*`, which list them, and
the rows with the same count in `results-*` may come in another order after `seed.sh`: `changed` can be just that.

Every picture gets a home folder of its own, with copies of `env/config` and `env/data` and the state in `env/state.json` (the tables
opened last, an open query tab), so your own `~/.config/manydb` is never read or written. The docs config turns `auto_update` off.

## Variants

A line of `shots.log` that starts with `tui:NAME` or `web:NAME` is taken with `env/variants/NAME`, a folder with any of:

| File | What it does |
|---|---|
| `config.toml` | replaces the docs settings |
| `connections.toml`, `connections.sed` | adds connections, changes the docs ones |
| `state.json`, `data/` | changes the remembered state, adds files to the data folder (a history) |
| `env` | `NAME=VALUE` lines for the program |
| `database.sh` | makes what the pictures need in the databases (`up`), refreshes it before each picture (`each`), drops it (`down`) |
| `beside.py` | runs next to the program (the MCP client) |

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
