---
title: Command line
description: Every manydb flag with an example - the connection or URL argument, --frontend, --mcp and -mcp-config, -keys, -theme, completion scripts, -bugreport, -check-update, -set-passcode, theme installs - plus the one-mode rule, environment variables and exit codes.
weight: 40
---

`manydb` with no argument opens the terminal UI on the connection list. Everything else is a flag or a
connection to open. Flags take one or two dashes (`-keys` and `--keys` are the same) and a value after a space or
`=` (`--listen 127.0.0.1:8080`, `--listen=127.0.0.1:8080`).

```text
usage: manydb [flags] [connection-name | URL | file]
       manydb --frontend [--listen addr] [--open]

  URL: postgresql:// mysql:// mariadb:// redshift:// greenplum:// vertica:// singlestore:// cockroachdb:// clickhouse:// cassandra:// dynamodb:// redis:// mongodb:// sqlite:// duckdb:// sqlserver:// oracle:// snowflake:// bigquery:// libsql:// turso:// d1:// athena:// elasticsearch:// opensearch:// influxdb://
  file: the path of a SQLite or DuckDB file that exists (a sqlite:// URL also creates one)
```

`manydb -help` prints this with the flag list and exits.

## Opening a connection

```console
$ manydb "Shop (Postgres)"                                   # a saved connection, by name
$ manydb postgresql://manydb:secret@127.0.0.1:5432/shop   # a URL, kept in memory only
$ manydb ./shop.db                                        # a SQLite or DuckDB file, the same way
```

Flags go before the connection: `manydb demo --config work.toml` is refused, and so is a second name or URL.

The argument is first looked up as a saved connection name (exact, case-sensitive). Otherwise, when it contains
`://`, it is parsed as a [connection URL](../../connections/connection-urls/): the connection opens without being
saved. A URL whose name (the `name=` option) matches a saved connection opens that connection with every part
the URL gives laid over it (host, port, user, password, database, SSL mode, tag, options, SSH…); the saved entry is
not changed. The path of a SQLite or DuckDB file that is there [opens that file](../../connections/connection-urls/#open-a-database-file).
Anything else fails: `no saved connection named "x" (and it is not a URL or the path of a SQLite or DuckDB file)`, or, for a
path to nothing, `no saved connection named "x.db", and there is no file …` with the URL that would create it.

## Modes

These flags each do one thing and exit (or, for `--frontend` and `--mcp`, serve until stopped). At most one may be
given, and none of them takes a connection argument:

```console
$ manydb --keys --version
manydb: --keys and --version cannot be combined; use only one of --frontend, --mcp, --keys, --theme, --man, --completion, --mcp-config, --list-connections, --version, --changelog, --bugreport, --check-update, --set-passcode, --set-alert-secret, --theme-install, --theme-update, --audit, --notebook
$ manydb --version "Shop (MySQL)"
manydb: --version takes no connection or URL argument
```

| Flag | Does | Example |
| --- | --- | --- |
| `-frontend` | serve the [web UI](../../web-ui/serving/) instead of the terminal UI | `manydb --frontend --open` |
| `-mcp` | serve the [MCP tools](../mcp-server/) over stdio until the input ends | `manydb --mcp` (run by the MCP client) |
| `-mcp-config client` | print the MCP server entry for `claude-code`, `codex`, `cursor` or `vscode`; the file it belongs in goes to standard error | `manydb -mcp-config vscode > .vscode/mcp.json` |
| `-keys` | print the key bindings after `[general] prefix`, `[keys]` and plugin shortcuts | `manydb -keys \| less` |
| `-theme` | print the resolved theme as `[theme.colors]` TOML, to paste into `config.toml` | `manydb -theme >> theme.toml` |
| `-man` | print the man page (roff) | `manydb -man > manydb.1 && man ./manydb.1` |
| `-completion shell` | print a completion script for `bash`, `zsh` or `fish` | see below |
| `-list-connections` | print the saved connection names, one per line (the completion scripts use it) | `manydb -list-connections` |
| `-version` | print the version | `manydb -version` → `manydb v1.4.0` |
| `-changelog` | open the release notes in the browser and print their URL (`https://github.com/manydb/engine/releases`); prints `could not open a browser: …` first when that fails | `manydb -changelog` |
| `-bugreport` | print version, OS, terminal, drivers in use and the config with secrets masked; sends nothing | `manydb -bugreport \| pbcopy` |
| `-check-update` | ask GitHub for the latest release (one request, 5 second limit; the automatic update at start is `[general] auto_update`) | `manydb -check-update` |
| `-set-passcode` | read a passcode twice without echo and print the `[security] passcode` lines | `manydb -set-passcode`, then paste the lines into `config.toml`. Append them with `>> ~/.config/manydb/config.toml` only when the file has no `[security]` table: a second one stops manydb at start |
| `-set-alert-secret name` | read the webhook URL or SMTP password of an [`[[alert_target]]`](../schedules-and-notebooks/#slack-webhook-and-email) without echo (or from a pipe) and keep it in the system keychain | `manydb -set-alert-secret ops` |
| `-audit` | print the [audit log](../../safety/audit-and-masking/), oldest first | `manydb -audit -audit-filter prod` |
| `-notebook file` | run a SQL file as a [notebook](../schedules-and-notebooks/) on `-notebook-connection`, write the report and exit. Statements that change data are not run | `manydb -notebook report.sql -notebook-connection prod` |
| `-theme-install url[@ref]` | `git clone --depth 1` a theme into the themes folder | `manydb -theme-install https://github.com/you/nord-manydb@v2` |
| `-theme-update` | `git pull --ff-only` every installed theme that is a git checkout | `manydb -theme-update` |

`-version`, `-man`, `-changelog`, `-bugreport`, `-check-update`, `-set-passcode`, `-theme-install`,
`-theme-update`, `-mcp-config` and `-completion` do not read `config.toml`, so they work when it is broken.

## Other flags

| Flag | Default | Does | Example |
| --- | --- | --- | --- |
| `-config path` | `~/.config/manydb/config.toml` | the config file to read; it has to exist. `connections.toml` is still read from the config directory | `manydb -config ./work.toml` |
| `-ssh-log path` | — | append an SSH tunnel debug log to the file (created 0600) | `manydb -ssh-log /tmp/ssh.log "Shop prod replica"` |
| `-listen addr` | `127.0.0.1:7788` | with `--frontend`: the address to serve on | `manydb --frontend --listen 127.0.0.1:8080` |
| `-open` | off | with `--frontend`: open the browser | `manydb --frontend --open` |
| `-audit-filter text` | — | with `-audit`: only entries whose connection, statement, user or error contains the text | `manydb -audit -audit-filter orders` |
| `-audit-last n` | `200` | with `-audit`: how many of the newest entries to print; `0` = all | `manydb -audit -audit-last 0` |
| `-notebook-connection name` | — | with `-notebook`: the saved connection to run on | see `-notebook` |
| `-notebook-out file` | the notebook's name with `.html` | with `-notebook`: the report; `.md` writes Markdown, anything else HTML | `manydb -notebook report.sql -notebook-connection prod -notebook-out report.md` |
| `-secure` | off | with `--frontend`: ask for an access token, random at every start and printed in the address | `manydb --frontend --secure` |
| `-token value` | none (or `MANYDB_TOKEN`) | with `--frontend`: ask for this access token instead of a random one | `manydb --frontend --token devtoken` |
| `-insecure-listen` | off | with `--frontend`: allow a non-loopback `--listen` address | `MANYDB_PASSWORD=… manydb --frontend --insecure-listen --listen 0.0.0.0:7788` |

`-listen`, `-open`, `-secure`, `-token` and `-insecure-listen` without `--frontend` fail:
`--listen only works together with --frontend`. The `-audit-…` and `-notebook-…`
flags without `-audit` and `-notebook` fail the same way. `--insecure-listen` with no token, no password and no
`MANYDB_INSECURE=1` fails: `--insecure-listen without authentication: pass --secure, or set MANYDB_PASSWORD or MANYDB_TOKEN (or [web] password / --token), or MANYDB_INSECURE=1 to accept an open server`.
See [Serving the web UI](../../web-ui/serving/) for the server's own rules.

### Messages of the one-shot commands

| Command | Says |
| --- | --- |
| `-check-update` | `a newer version is available: v1.5.0 (you have v1.4.0)` and the releases URL; `you are up to date (v1.4.0, latest v1.4.0)`; `latest release is v1.4.0; this build is "dev" and cannot be compared`; `No releases published yet.`; errors `check-update: …` |
| `-set-passcode` | prompts `New passcode:` and `Repeat it:` on standard error, then `Put this in ~/.config/manydb/config.toml:` and prints `[security]` / `passcode = "$2a$…"`. `the passcodes differ; nothing was changed`; without a terminal `set-passcode needs a terminal to read the passcode from` |
| `-theme-install` | `installed theme "nord-manydb"; set [theme] name = "nord-manydb"`. Refuses an installed name (`… is already installed (…); use -theme-update`) and a repository without a top-level `theme.toml` (nothing is kept). git runs without a credential prompt, for at most 2 minutes |
| `-theme-update` | one line per theme with git's output; `no git-installed themes in …` |
| `-completion tcsh` | `unknown shell "tcsh" (bash \| zsh \| fish)` |

### `-bugreport`

Paste it into an issue; nothing is sent anywhere. The config is decoded and printed again (comments are lost),
with the value of every key whose name contains `password`, `passcode`, `api_key`, `secret` or `token`, and every
`value`, `url` and `notify` key, replaced by `***`, at any depth. Keys ending in `_cmd` are commands, not secrets, and stay. The
password part of any URL becomes `:***@`. A config that does not parse is masked line by line instead. An
example (shortened; the config held an `[ai.providers.openai]` entry and an MCP token):

```text
$ manydb -bugreport
manydb v0.0.0-20261029061057-945f583041c5+dirty
os/arch: darwin/arm64
go: go1.27.3
TERM: xterm-256color
drivers in use: cassandra, clickhouse, dynamodb, mariadb, mongodb, mysql, postgres, redis

--- /Users/you/.config/manydb/config.toml (secrets masked)
[ai]
  model = "claude-opus-5-5"
  provider = "anthropic"
  [ai.providers]
    [ai.providers.openai]
      api_key_cmd = "security find-generic-password -s openai -w"
      model = "gpt-4.1"
      provider = "openai"

[general]
  prefix = "C-d"

[mcp]
  enabled = true
  port = 51193

  [[mcp.token]]
    connections = ["Shop (Postgres)"]
    name = "claude-code"
    scope = "read-write"
    value = "***"
```

Without a config file the last part is `(no config file)`.

## Shell completion

The scripts complete the flags, the values of `-mcp-config` and `-completion`, file names for `-config`,
`-ssh-log`, `-notebook` and `-notebook-out`, and saved connection names for the argument and for
`-notebook-connection` (by running `manydb -list-connections`).

{{< tabs >}}
{{< tab name="bash" >}}
```sh
# current shell; put the line in ~/.bashrc for every new one
eval "$(manydb -completion bash)"
# or, with the bash-completion package installed, a file it loads
manydb -completion bash > ~/.local/share/bash-completion/completions/manydb
```
The `eval` line also works in the bash 3.2 of macOS, where `source <(...)` does nothing. That bash runs as a login shell in
Terminal and reads `~/.bash_profile`, not `~/.bashrc`.

bash inserts a connection name that contains spaces without quotes; quote it by hand.
{{< /tab >}}
{{< tab name="zsh" >}}
```sh
# current shell, or in ~/.zshrc after compinit has run
source <(manydb -completion zsh)
# or a file in a folder on $fpath, before compinit runs
manydb -completion zsh > "${fpath[1]}/_manydb"
```
{{< /tab >}}
{{< tab name="fish" >}}
```sh
manydb -completion fish > ~/.config/fish/completions/manydb.fish
```
{{< /tab >}}
{{< /tabs >}}

## Environment variables

| Variable | Used for |
| --- | --- |
| `XDG_CONFIG_HOME` | config directory `$XDG_CONFIG_HOME/manydb` (`config.toml`, `connections.toml`, `plugins/`, `themes/`); default `~/.config`. Only an absolute path counts |
| `XDG_DATA_HOME` | data directory `$XDG_DATA_HOME/manydb` (history, saved queries, chats, boards, `state.json`); default `~/.local/share` |
| `HOME` | the defaults above; when it is unset and no absolute XDG path is set, manydb stops: `cannot find your home directory (HOME is unset); set HOME or XDG_CONFIG_HOME/XDG_DATA_HOME to absolute paths` |
| `MANYDB_TOKEN` | with `--frontend`: the access token when `--token` is not given (turns `--secure` on) |
| `MANYDB_PASSWORD` | with `--frontend`: the login password, over `[web] password` |
| `MANYDB_INSECURE` | `1` lets `--insecure-listen` run with no authentication |
| `MANYDB_DEV_ORIGIN` | comma separated origins (`http://localhost:5173`) the web API accepts besides its own, for front-end development |
| `MANYDB_COLORS` | `16` forces the 16-colour palette; any other value forbids it (default: guessed from `COLORTERM` and `TERM`) |
| `MANYDB_OSC52` | `1` lets the terminal UI copy through the terminal itself (an OSC 52 escape), which reaches your local clipboard from a remote shell; on by default over SSH (`SSH_TTY`, `SSH_CONNECTION` set) |
| `VISUAL`, `EDITOR` | the editor the settings screen opens `config.toml` in (default `vi`) |
| `SSH_AUTH_SOCK`, `USER` | the SSH agent for tunnels, and the default SSH user |
| `TERM`, `COLORTERM` | colour support; shown by `-bugreport` |

## Exit codes

| Code | When |
| --- | --- |
| `0` | success, including `-help` |
| `1` | any error; the message is printed as `manydb: …` on standard error |
| `2` | the command line is not valid and nothing was started: an unknown flag, a flag whose value is missing or not valid, flags that do not go together, a flag behind the connection name, a second name, or a `-config` file that does not exist |

At start manydb also prints warnings to standard error without stopping: a saved connection that cannot be
used (`manydb: connection "x" is unusable: …`), a `[keys]` entry that took another action's key, and a recovered
`state.json`.
