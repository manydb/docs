---
title: InfluxDB
description: Read InfluxDB 1.x, 2.x and 3 with manydb, in InfluxQL or SQL, and write points with line protocol.
weight: 111
---

The `influxdb` driver reads InfluxDB over HTTP. It asks the server for its version and picks the language:

| Server | Language |
|---|---|
| InfluxDB 1.x | InfluxQL |
| InfluxDB 2.x | InfluxQL, through its 1.x compatibility API (a bucket needs a database mapping) |
| InfluxDB 3 | SQL |

```toml
[[connection]]
name = "metrics"
driver = "influxdb"
host = "127.0.0.1"        # port 8086 unless you set one; InfluxDB 3 listens on 8181
database = "telegraf"
user = "reader"
password = "ask"
```

As a URL: `influxdb://reader:PASSWORD@127.0.0.1:8086/telegraf`.

- With a **User**, manydb signs in with user and password. Without one, the password is a token.
- The option `version` (`1`, `2` or `3`) sets the version when a proxy hides it.

## What works

- Measurements (tables in InfluxDB 3) with their tags and fields as columns. Times keep all nine digits of the nanoseconds, in UTC.
- Browsing shows the newest points first. manydb asks for the last 7 days, then the last 180 days, then everything, and stops as soon as the page is full. A filter on `time` replaces that.
- Filters on time, tags and fields; InfluxQL searches text with regular expressions.
- The editor runs any InfluxQL or SQL statement. `INSERT` followed by line protocol writes a point, on every version:

  ```
  INSERT weather,city=Oslo temp=1.5,n=3i 1700000000000000000
  ```

- **Explain** shows the plan as text. Cancel closes the request.

## Details and limits

- **InfluxDB 2.x is tested against a recorded protocol.** 1.8 and 3 Core are tested against real servers.
- **Points are read only in the grid.** There is no cell editing, import, bulk update, fake data or structure editor.
- InfluxQL sorts by `time` only, and has no `NULL` test.
- InfluxQL counts the values of a field, not points. With more than one field manydb reads the points to count them, up to 100,000; past that it says so instead of guessing.
- Measurements are read from the default retention policy. Name another one in the editor: `SELECT * FROM "one_year"."weather"`.
- InfluxDB 3 Core refuses a query that would open too many files. Add a filter on `time`.
- Databases, measurements and retention policies are changed with statements in the editor (1.x) or InfluxDB's own command (3).
- No transactions, process list, user management or backup.
