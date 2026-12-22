---
title: Export and import connections
description: Move saved connections to another machine or a colleague in a passphrase-protected file, and what manydb leaves out of a file on import.
weight: 60
---

An export writes your saved connections to one file, encrypted with a passphrase if you give one. Import adds the connections of such a file to `connections.toml`. Use it to set up a second machine, to back up the list before you delete a group, or to hand a set of connections to a colleague.

## How to open it

| | Export | Import |
|---|---|---|
| Terminal, on the connection list | {{< key "x" >}} | {{< key "I" >}} |
| Web, on the start page | **Export…** | **Import…** |

## Export

{{< ui web="connections-export" >}}Exporting every connection with its passwords, under a passphrase.{{< /ui >}}

| Field (terminal / web) | Meaning |
|---|---|
| **What** / **Which** | all connections, or one group with its sub-groups |
| **File** | terminal only, `connections.wtdb` unless you change it. The browser downloads `connections.wtdb` |
| **Passphrase** | encrypts the file. Empty writes plain, readable TOML |
| **Include passwords** | off by default, and only possible with a passphrase (`include passwords needs a passphrase`) |

Without **Include passwords** the database and SSH passwords are left out. `password = "ask"` stays, so the imported connection still prompts, and so does `password_cmd`, which is a command and not a secret. With it, passwords from the [system keychain](../../safety/secrets-and-files/#the-system-keychain) are read and written into the file too.

The encryption is AES-256-GCM with a key derived from the passphrase by scrypt. There is no way to recover a file whose passphrase is lost.

Connections that come from a [connection source](../tags-colours-groups/#connection-sources) are left out: they live in their own files. The terminal says how many after the export, the browser in the dialog before it.

## Import

Choose the file and give the passphrase if it has one. A plain TOML file works as well, so you can import any file in the `connections.toml` format.

An import never overwrites a connection. When a name is taken, also by a connection from a source, the new one is added as `<name> (imported)`. Afterwards both UIs list the renamed connections and [what was left out](#what-import-leaves-out).

{{< ui web="connections-import-result" >}}The three names in the file existed already, so the new connections were renamed.{{< /ui >}}

Every connection is checked before anything is saved. One bad entry stops the whole import and nothing changes.

### What import leaves out

A file from someone else must not be able to run a program on your machine or use your keys, so import always removes these fields and tells you which connections had them:

- `password_cmd`
- `bootstrap`
- the paths under `[connection.tools]`
- `ssh.key` and `ssh.password`
- `keychain`

{{< callout type="warning" >}}
This also applies to your own export. After moving to another machine, set the SSH key, password command and bootstrap statements again, or copy `connections.toml` itself, which holds them all.
{{< /callout >}}

## Messages

| Message | Cause |
|---|---|
| `this file is encrypted: a passphrase is needed` | the Passphrase field is empty |
| `wrong passphrase or corrupt file` | the passphrase does not fit, or the file was changed |
| `encrypted file is truncated` | the file is incomplete |
| `passwords can only be exported under a passphrase` | web: passwords without a passphrase |
| `import: …` | the TOML does not parse, or a connection in it is not valid |

To move a single connection, [copy it as a URL](../connection-urls/#copy-as-url). To share connections that keep changing, use a [connection source](../tags-colours-groups/#connection-sources).
