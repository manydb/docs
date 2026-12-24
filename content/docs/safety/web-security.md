---
title: Web security
description: "How manydb --frontend keeps the browser UI to you: loopback-only listening, origin checks, the optional access token and password login, TLS, Docker and deep links."
weight: 40
---

`manydb --frontend` serves the web UI and an HTTP API that can do everything the terminal can, with your
saved passwords. By default it listens on the loopback address, so only this machine reaches it, and it refuses
requests from other web sites. It does **not** ask for a login unless you turn one on. This page explains each
layer and what you must add before you expose it to a network. The terminal UI opens no port, so none of this
applies to it.

{{< callout type="warning" >}}
Without `--secure`, `--token` or a password, every program and every user account on this machine can use your
saved connections through the server. Turn one of them on when you share the computer.
{{< /callout >}}

{{< ui web="safety-web-login" >}}With `[web] password` set, the page asks for it first. A wrong password shows "wrong password".{{< /ui >}}

## The access token

`--secure` makes the server ask for a secret token on every API call. On start it prints one line:

```
manydb web UI: http://127.0.0.1:7788/#token=3f9c…
```

- The token is 32 random hex characters, new on every start. To fix it, use `--token <value>` or the environment
  variable `MANYDB_TOKEN` (the flag wins over the variable); either one turns `--secure` on.
- It sits after `#`, in the URL fragment. Browsers never send the fragment to a server, so it does not reach
  access logs or proxies.
- When the page loads it moves the token into the tab's `sessionStorage` (key `manydb-token`) and removes it
  from the address bar, so it is not in your history or in a screenshot of the URL. If storage is blocked
  (some private modes), the token lives in memory until you reload.
- Every API call sends it as `Authorization: Bearer <token>`. The server compares it in constant time.
- `--open` opens the printed address in your default browser.

### New tabs and windows

`sessionStorage` belongs to one browser tab, so a new tab starts without the token:

- **Copy link** in the tab menu copies a plain address without the token on purpose: the fragment would hand
  the API to whoever you paste the link to.
- **Open workspace in a new browser tab** in the tab menu hands the token to the new tab through `localStorage` (key
  `manydb-handoff`): it is written just before the tab opens, read and deleted by the new tab, and ignored if
  it is older than 15 seconds. The token never shows in that tab's URL. If storage is blocked, the address gets
  the `#token=` fragment instead.
- An address typed or pasted into a fresh tab without the token shows "This link needs the access token" with
  "Open the address that `manydb --frontend` printed, then open this link in the same browser."

{{< ui web="safety-web-no-token" >}}A deep link opened in a tab that has no token.{{< /ui >}}

### Deep links

The web UI has shareable addresses for a table (`/s/<session>/t/<schema>/<table>?filter=…`) and a saved query
(`/s/<session>/q/<path>`). They contain no secret: when the server uses a token, they work only in a browser tab that already has it, or
with the token added as a fragment. A `filter` that does not parse is ignored rather than breaking the page. See
[Deep links](../../web-ui/deep-links/).

## Password login

Set a password to put a sign-in page in front of the web UI. Unlike a random token, it never appears in the
start-up output, so it suits a shared terminal or a container log:

```toml
[web]
password = "a long passphrase"
```

or `MANYDB_PASSWORD=…` in the environment, which overrides `[web] password`. The settings screen never shows or
edits `web.password`.

- The page shows **Sign in** with a **Password** field. The button stays disabled until you type.
- A right password returns a login cookie, `manydb_session`: a random value the server keeps in memory, valid for
  12 hours, `HttpOnly` (scripts cannot read it), `SameSite=Strict` (other sites cannot send it), `Path=/`, and
  `Secure` when TLS is on. Browsers scope cookies by host name, not by port, so other local servers on the same
  host name receive it too; it is useless to them because only this server's memory knows the value.
- A new sign-in ends the earlier one: one browser is signed in at a time.
- With `--secure` or `--token` as well, the address with `#token=` signs in without the form.
- A wrong password answers "wrong password" after a 0.4 second pause.
- After 5 wrong passwords from one address within 10 minutes, logins from that address are refused for 60
  seconds with "too many failed logins; wait a minute", even with the right password. Behind a reverse proxy
  all visitors have the address of the proxy, so there it applies to everyone.
- Without a password set, `POST /api/login` answers "login is not enabled ([web] password is not set)".

**Log out** (on the Connections page, and in the connection switcher of a workspace) closes this tab's database sessions, expires the login cookie and forgets the token. It is shown only when there is something to sign out of: a `[web] password`, or a token (`--secure`, `--token`, `MANYDB_TOKEN`). Otherwise a session ends when:

- you close the browser tab (the token in `sessionStorage` goes with it; with a password, the cookie remains
  until it expires);
- 12 hours pass (the login cookie); an open page then asks for the password and keeps its tabs and unsent changes;
- the server restarts (the login cookie is forgotten, and a random token changes).

Separately, a database session that no browser has used for an hour is closed on the server.

## TLS

```toml
[web]
tls_cert = "/path/to/cert.pem"
tls_key  = "/path/to/key.pem"
```

With both set the server speaks HTTPS and prints an `https://` address. Setting only one stops the start with
"[web] tls_cert and tls_key must be set together". Use TLS whenever the server is reachable from another machine;
on plain HTTP the token, the login password and your data cross the network unencrypted.

## Where it listens

| `--listen` | Result |
|---|---|
| default `127.0.0.1:7788` | loopback only: only programs on this machine can connect |
| `localhost:…`, `[::1]:…`, any `127.x.x.x` | loopback, allowed |
| anything else (`0.0.0.0:7788`, a LAN address) | refused: `refusing to listen on "0.0.0.0:7788": not a loopback address (pass --insecure-listen to override; credentials will cross the network)` |

With `--insecure-listen` a non-loopback address is accepted, but only with authentication:
without `--secure`, `--token`, `MANYDB_TOKEN`, `[web] password` or `MANYDB_PASSWORD` the start fails with
`--insecure-listen without authentication: pass --secure, or set MANYDB_PASSWORD or MANYDB_TOKEN (or [web] password / --token), or MANYDB_INSECURE=1 to accept an open server`.
`MANYDB_INSECURE=1` starts it with no login at all: anyone who can reach the port can use every saved connection.
Without TLS on a non-loopback address the server also prints
"WARNING: serving plain HTTP on …; the token, any login password and your data cross the network unencrypted
(set [web] tls_cert and tls_key)".

`--listen`, `--open`, `--secure`, `--token` and `--insecure-listen` only make sense with `--frontend`; given alone they stop
with "… only works together with --frontend".

## Requests from other sites

A page you visit in the same browser could try to call `http://127.0.0.1:7788/api/…`. The server refuses such
requests before it looks at the token or the login:

- **Origin.** A request that carries an `Origin` header must come from the server itself. On a loopback listener
  the origin must use the same scheme and be the listen address, a loopback host (`localhost`, `127.0.0.1`,
  `::1`) on the listen port, or a loopback origin equal to the `Host` header. The check is made against the
  configured listen address, not only the `Host` header, so a DNS-rebinding attack (an evil name that resolves to
  127.0.0.1) does not pass. On a non-loopback listener the origin must be `https://` or the
  server's own scheme, followed by the `Host` header, so a proxy that ends TLS works when it passes `Host` on.
- **Sec-Fetch-Site.** A request the browser marks `cross-site` is refused.
- **Content type.** Request bodies must be `application/json`; a form post from another site gets "Content-Type
  must be application/json" (HTTP 415).
- **Frames.** The web UI cannot be shown inside another page: every answer carries `X-Frame-Options: DENY` and
  `Content-Security-Policy: frame-ancestors 'none'`, and a page load for a frame gets HTTP 403.

A refused origin gets HTTP 403 "origin not allowed (set MANYDB_DEV_ORIGIN=http://host:port to allow a dev front
end)". Without a token or a password, a loopback server also answers only requests sent to a loopback name
(`localhost`, `127.0.0.1`, `[::1]`). A missing or wrong token, or no login, gets HTTP 401 "unauthorized". API answers are sent with `Cache-Control: no-store`.

`MANYDB_DEV_ORIGIN` (comma-separated origins, such as `http://localhost:5173`) allows a front end served from
another port during development; a token or login that is set is still required, and the server prints a warning while it is set.
See [Development](../../web-ui/development/).

## Docker

The image runs `manydb --frontend --listen 0.0.0.0:7788 --insecure-listen`, because inside a container the
port must be reachable from outside. The rules above therefore make it refuse to start unless you pass
`MANYDB_PASSWORD` or `MANYDB_TOKEN` (or explicitly `MANYDB_INSECURE=1`):

```sh
docker run -p 127.0.0.1:7788:7788 -e MANYDB_PASSWORD=… --user "$(id -u):$(id -g)" \
  -v ~/.config/manydb:/home/nonroot/.config/manydb \
  -v ~/.local/share/manydb:/home/nonroot/.local/share/manydb \
  manydb
```

Publish the port on `127.0.0.1` as shown, so only your machine reaches it. The image serves plain HTTP; put TLS in
front of it, or mount a certificate and set `tls_cert` / `tls_key`, before you publish it anywhere else.

## Settings

| Setting | Where | Meaning |
|---|---|---|
| `password` | `[web]` in `config.toml`, or `MANYDB_PASSWORD` | sign-in page |
| `tls_cert`, `tls_key` | `[web]` | serve HTTPS |
| `--secure` | flag | ask for an access token, random at every start |
| `--token`, `MANYDB_TOKEN` | flag / environment | ask for this token instead of a random one |
| `--listen` | flag | address, default `127.0.0.1:7788` |
| `--insecure-listen`, `MANYDB_INSECURE=1` | flag / environment | allow a non-loopback address; accept it with no login at all |
| `MANYDB_DEV_ORIGIN` | environment | extra allowed origins for development |

`config.toml` is set to mode `0600` when it holds `[web] password`. See [Serving the web UI](../../web-ui/serving/)
and the [configuration reference](../../configuration/).

## Details and limits

- Safe mode is checked again on the server for every write, so a script calling the API meets the same
  confirmations and password prompts as the page (see [Safe mode](../safe-mode/)).
- Anyone who has the token has full access. With `--secure`, treat the printed line like a password: do not paste it into chats or
  tickets, and prefer `[web] password` when the start-up output is logged.
- With a passcode set, the server refuses API calls while it is locked; see [Passcode lock](../passcode-lock/).
