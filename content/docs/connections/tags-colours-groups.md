---
title: Tags, colours and groups
description: Mark a connection as production or development, give it a colour, sort connections into nested groups, and share connection files with a team through connection sources.
weight: 50
---

A tag says what kind of server a connection points at, a colour makes it recognisable at a glance, and a group is the folder it sits in. All three are optional fields of the [connection form](../connection-form/) and keys in `connections.toml`, and both UIs show them the same way.

{{< ui web="connections-groups-tags" >}}Groups, tags, colours, a read-only connection and one from a connection source.{{< /ui >}}

```toml
[[connection]]
name = "Shop prod replica"
driver = "postgres"
host = "db.example.com"
tag = "production"
color = "#f7768e"
group = "Shop/Reporting"
```

## Tags

Pick a tag in the **Tag** field. Five are built in: `local`, `testing`, `development`, `staging` and `production`. The list shows the tag as a badge, the terminal's top bar repeats it in capitals, and you can sort the list by it.

Add your own in `config.toml`, or give a built-in one another colour:

```toml
[[tag]]
name = "qa"
color = "#ff9e64"

[[tag]]
name = "production"
color = "#ff0000"
```

A `[[tag]]` needs a name, and the same name twice stops the program (`duplicate [[tag]] name "qa"`). Tags are not in the settings editor; edit the file. Without a `color` a built-in tag has the theme's colour for it (`tag.production` and so on, see [Themes](../../configuration/themes/)).

### Production and staging

A connection tagged `production` or `staging` is marked on the whole screen, not only in the list:

| | What changes |
|---|---|
| Terminal | every pane border takes the tag's colour (or the connection's own), and `safe mode off` in the top bar turns to the warning colour on `production` |
| Web | the line in the connection's colour across the top is thicker. Your own tags whose name starts with `prod`, `live` or `stage` get it too |

A tag never changes what manydb lets you do. To be asked before writes, set the connection's [safe mode](../../safety/safe-mode/); to refuse them, set `read_only = true`.

## Status colour

`color` is the connection's own colour. It wins over the tag's colour and is used for the connection badge, the switcher and, in the browser, the accent of the whole workspace.

| Where | Terminal | Web |
|---|---|---|
| Connection form | **Status color**: a code such as `#7aa2f7`, or one of the ten names below (saved as its code) | **Color**: a list of the same ten colours, **none**, and **Custom…** for a code or any CSS colour name (saved as its code) |
| While connected | {{< key "C-d M-K" >}} (`connection_details`), then {{< key "o" >}}: eight colours, **custom…** or **default** | **details** in the status line: swatches, a colour input, **Default**, **Save colour** |

The ten names are `red`, `orange`, `amber`, `green`, `teal`, `cyan`, `blue`, `purple`, `pink` and `grey`.

**default** clears the colour, so the tag's colour shows again.

## Groups

The **Group** field puts a connection under a header in the list. A `/` nests: `Shop/Reporting` belongs to `Shop`. Slashes and spaces at the ends are dropped. Connections without a group come first in the terminal.

A group exists as long as a connection names it; there is nothing to create first. In the browser you can also drag a connection onto a group header to move it there. Renaming and deleting a group act on its sub-groups too, and are described under [Connection list](../connection-list/#groups). An [export](../import-export-connections/) can be limited to one group and everything below it.

## Connection sources

A connection source is a folder of connection files that manydb reads besides `connections.toml`: a git checkout your team shares, for example. Name it in `config.toml`:

```toml
[[source]]
path = "~/work/team-connections"
```

- Every `*.toml` file directly in the folder is read, in the order of the file names. Each has the format of [`connections.toml`](../../configuration/connections-file/).
- `~/` and `$VARIABLES` in `path` are expanded. A folder that does not exist adds nothing and is not an error.
- Its connections are listed with the others and marked `source`.
- A name that exists in `connections.toml` or in an earlier file is skipped, so your own entry wins.
- A mistake in a source file stops the start with `source <file>: …`.

manydb never writes to a source file. You cannot edit, rename or delete such a connection from either UI, a new safe mode or a new colour lasts for the session, and an export leaves it out. Duplicate it to get an entry of your own.

{{< callout type="warning" >}}
A source file can hold a `password_cmd` and bootstrap statements, which run on your machine and on the server when you connect. Only add folders whose authors you trust. A `keychain` entry in a source file is ignored.
{{< /callout >}}

## connections.toml reload

| | When a change made elsewhere shows up |
|---|---|
| Terminal | with the next key, paste or click: it looks at `connections.toml` and the source files it has read, and reads the connections again when one changed. A new file in a source folder is found with the next change of one of the others. While a form or dialog is open on the connection list, the list stays as it is |
| Web | at once: the server looks at `connections.toml` and the files of every source each time it is asked for the list, and reads them again when one changed |

When a changed file no longer parses, both keep the last good list and show the error (in the terminal `the connections were changed and cannot be read, so the list stays as it was: …`). Connections that are already open keep the settings they were opened with, except that a stricter safe mode or read-only holds at once (see [Sessions and databases](../sessions-and-databases/)).

## Settings

| Setting | Effect |
|---|---|
| `[[tag]]` `name`, `color` | your own tags, or a new colour for a built-in one |
| `[[source]]` `path` | a folder of connection files |
| `[general] connection_sort` | `tag` lists by tag |
| `[theme.colors]` `tag.<name>` | the colour of a tag in the theme |

See the [configuration reference](../../configuration/settings-reference/).
