---
title: Scheduled queries and notebooks
description: Running read-only queries on a timer with alerts, and turning a SQL file into a shareable report.
weight: 35
---

## Scheduled queries

```toml
[[schedule]]
name = "failed jobs"
connection = "prod"
query = "SELECT count(*) FROM jobs WHERE state = 'failed'"
every = "5m"            # 10s at the least
alert = "> 0"           # optional
targets = ["ops", "mail"]   # optional: where the alert is sent
notify = "terminal-notifier -message \"$MANYDB_MESSAGE\""   # optional: a command to run
```

Whichever front end is running (the terminal UI, or the web server) runs the schedules; when both run, one of them does and the other shows what it logged. **Open anything → Scheduled queries** lists each schedule with its state (not run yet, ok, ALERT, error), the last value and row count, and runs one on demand.

A schedule whose connection is not in the list (deleted since, or misspelled) is listed as an error, `unknown connection "prod"`, and does not run; the others do. Any other mistake in an entry, such as a bad `every`, is shown in place of the list and stops them all until it is corrected.

`alert` is a condition that is checked after every run:

| Alert | Fires when |
|---|---|
| `> 0`, `value <= 0.5`, `= 1`, `!= 0` | the first value of the first row compares so (a number, or true / false) |
| `rows > 100`, `rows = 0` | the row count compares so |
| `changed` | the first value differs from the previous successful run |

When an alert starts, and when it clears, both front ends show a message. `notify` is a shell command run when an alert starts; the alert is in its environment (`MANYDB_SCHEDULE`, `MANYDB_CONNECTION`, `MANYDB_VALUE`, `MANYDB_ROWS`, `MANYDB_ALERT`, `MANYDB_MESSAGE`), never spliced into the command line.

### Slack, webhook and email

An `[[alert_target]]` is a place an alert is sent without a script. Name it in the `targets` of any schedule:

```toml
[[alert_target]]
name = "ops"
type = "slack"
url_cmd = "security find-generic-password -s manydb -a ops-slack -w"   # a command that prints the webhook URL

[[alert_target]]
name = "pager"
type = "webhook"
keychain = true          # then: manydb -set-alert-secret pager

[[alert_target]]
name = "mail"
type = "email"
smtp = "smtp.example.com:587"
tls = "starttls"         # the default; "tls" for port 465
user = "alerts@example.com"
password_cmd = "pass show manydb/smtp"
from = "manydb <alerts@example.com>"
to = ["oncall@example.com"]
```

| Type | Sends |
|---|---|
| `slack` | the message, to a Slack incoming webhook |
| `webhook` | a JSON `POST`: `schedule`, `connection`, `alert` (the condition), `value`, `rows`, `message`, `time`, `test` |
| `email` | a plain text mail with the same facts |

**Secrets.** A webhook URL is a secret, as is an SMTP password: whoever has it can post. Give one of these per target:

- `keychain = true`: the secret is in the system keychain. `manydb -set-alert-secret NAME` asks for it without showing it (or reads it from a pipe).
- `url_cmd` / `password_cmd`: a command that prints it, run directly (no shell) each time an alert is sent.
- `url` / `password`: the secret itself, in the file. manydb then keeps `config.toml` readable by you only.

manydb never shows a webhook URL: not in a message, the log, the web API or `-bugreport`.

**Encryption.** A webhook URL must be `https://`, and mail is sent only after TLS has started and the server's certificate was checked. Plain `http://` and `tls = "none"` are accepted only for this machine (`localhost`). Redirects are not followed.

**When a delivery fails.** Each attempt has 10 seconds. A failure that may pass (no connection, a timeout, a 5xx or 429 answer, a temporary mail error) is tried three times in all, over a few seconds; the rest fail at once. The outcome of the latest delivery to each target, `notify` included, is listed under the schedule in both UIs, and a failed one also shows a message. A retry after a timeout can deliver an alert twice.

**Send a test alert** with {{< key "t" >}} in the terminal dialog or **Send test** in the web. It goes to every target of the schedule and its `notify` command, says that it is a test, and shows how each delivery went. Nothing but that key or button sends one.

Details and limits:

- A schedule **only reads**. A query that changes data (or is more than one statement) is refused every time it would run; nothing asks before an unattended statement.
- Each run opens the connection, runs the query (60 seconds at most, or the interval when shorter) and closes it. Masks, `read_only` and the audit log apply.
- A failed run says nothing about the condition: an alert that was on stays on until a run succeeds without it.
- Runs are appended to `schedule.log` in the data folder, with the outcome of each delivery. Schedules run only while manydb is running; for unattended monitoring keep `manydb --frontend` running.
- An alert is sent once, when it starts; that it cleared is only shown in the UIs.
- A mistake in a `[[schedule]]` or `[[alert_target]]` entry is reported in the dialog with the entry's name; the app still starts.

## Notebooks

A notebook is a SQL file. The comment above a statement is its note, a `-- name:` line is a heading, and a chart comment asks for a chart:

```sql
-- name: Signups by month
-- Counted from the events table; March includes the import.
-- barchart x: month, y: signups
SELECT strftime('%Y-%m', at) AS month, count(*) AS signups FROM events GROUP BY 1 ORDER BY 1;
```

**Open anything → Save a notebook report** runs the editor's text and saves one file: the notes, each statement, its result as a table and its chart. HTML is self-contained (no scripts, no outside requests, charts as inline SVG); Markdown has the tables and suits a pull request or a wiki. From a shell:

```sh
manydb -notebook report.sql -notebook-connection prod                    # writes report.html
manydb -notebook report.sql -notebook-connection prod -notebook-out report.md
```

Details and limits:

- A notebook **only reads**. A statement that changes data is not run, and the report says so in its place.
- Each result is cut at 200 rows and marked; a cell that fails shows its error and the cells after it still run.
- Everything from the database is escaped in the report; notes are shown as text with their `#` headings.
- Masks and the audit log apply, so a report from a masked connection has the masked values.
- **Open anything → Publish this notebook to a shared folder** gives the notebook itself (the SQL, not the report) to your team; see [Shared folders](../../sql-editor/saved-queries/#shared-folders).
