---
title: Development
description: Run the web app against a live API with hot reload, build it into the binary, run its tests, and the design rules in brief.
weight: 60
---

The web app is the repository [manydb/web](https://github.com/manydb/web). The server that embeds and serves it is `internal/web/` in [manydb/engine](https://github.com/manydb/engine). Clone the two side by side, as `web` and `engine`. This page covers the web side; its commands run in `web/` unless they say otherwise. The Go side (engine, drivers, tests, the keymap) is in [Development](../../development/).

## The stack

| Piece | Used for |
|---|---|
| Vite and `@vitejs/plugin-react` | Dev server and production build. |
| React 19 and TypeScript | The components. |
| TanStack Router | The routes: `/`, `/s/$sessionId`, the deep links and `/sql` (`src/main.tsx`). |
| TanStack Query | Every API call and its cache. |
| TanStack Table and Virtual | The data grid and the object list of the sidebar (large results and schemas scroll without rendering every row). |
| CodeMirror 6 (`@uiw/react-codemirror`, `@codemirror/lang-sql`, `@replit/codemirror-vim`) | The SQL editor and read-only viewers. |
| Tailwind CSS v4 (`@tailwindcss/vite`) | Styling, as utility classes in the components. |
| Martian Mono, Bricolage Grotesque, simple-icons | Fonts and engine marks, bundled (nothing loads from a CDN). |

There is no component library and no state manager: pages talk to the API (`src/utils/api.ts`), and small pure modules under `src/utils/` hold the logic that is tested without a browser.

### Parts that load later

A page loads only the code it needs. The connections page comes without the workspace and the SQL editor; the workspace comes without the query builder, the diagram, the metrics boards, the assistant, the chart, the Vim keys and most of its dialogs. Each of those is a file of its own in the build and is fetched the first time it is opened.

`src/components/parts.tsx` lists them, all but the Vim keys, which load through `src/components/query/useVim.ts`. Import such a component from there, never from its own file: one static import puts it back into the code that every page loads (`tests/once.test.mjs` checks this). A part that takes longer than 200 ms shows "Loading…". One that cannot be loaded says so in its place and offers **Try again** and **Reload the page**; a reload is needed when manydb was updated while the page was open. The Vim keys are the exception: when they cannot be loaded they are switched off with a message, and the editor works without them.

## Run it with hot reload

Start a server with a token you know, then the dev server:

```sh
manydb --frontend --token dev          # the API on 127.0.0.1:7788
npm install && npm run dev            # the app on http://localhost:5173
```

Open `http://localhost:5173/#token=dev`. The dev server proxies `/api` to `http://127.0.0.1:7788`; `MANYDB_API` points it elsewhere:

```sh
MANYDB_API=http://127.0.0.1:7797 npm run dev
```

One setting in `vite.config.ts` is deliberate: `changeOrigin: false`. The proxy must not rewrite the `Host` header, because the API checks `Origin` against `Host`: the browser sends `Origin: http://localhost:5173`, the proxy keeps `Host: localhost:5173`, and the two match on a loopback address. With `changeOrigin: true` the `Host` becomes `127.0.0.1:7788` and every write is refused with `403 origin not allowed`.
If you open the dev server by another name (a LAN address, a container), the `Origin` is no longer loopback. Tell the API with `MANYDB_DEV_ORIGIN`, a comma-separated list of origins that may call it:

```sh
MANYDB_DEV_ORIGIN=http://192.168.1.20:5173 manydb --frontend --token dev
```

The server prints a warning at start while it is set. Unset it outside development. See [Behind a reverse proxy](../serving/#behind-a-reverse-proxy) for the rules.

## Build it into the binary

```sh
cd ../engine
make web build WEB_DIR=../web   # your checkout of the web app, then go build -o manydb .
```

With `WEB_DIR`, `make web` runs `npm ci && npm run build` in your checkout (a type error fails the build) and copies its `dist/` into `internal/web/dist`. Without it, `make web` downloads the release of the web app that `web.lock` names, which needs no Node.

`internal/web/server.go` embeds the folder with `//go:embed all:dist`; the files are git-ignored except `.gitkeep`, so a fresh checkout compiles without the app. A binary built that way works, but `/` answers `503 web app not built: run make web and rebuild` and the server says at start that the app is not built into this binary (the API still works). `go install` builds without the web app for the same reason.

A change reaches users when the web repository has a release and `web.lock` in the engine names it.

## Tests

```sh
npm run typecheck
npm test              # unit tests
npm run test:keys     # only the key state machine
npm run test:e2e      # browser tests, against ../engine/manydb
```

Node 22.18 or newer is needed. The tests in `tests/*.test.mjs` run under Node's own test runner against the pure modules (keys, links, workspaces, menus, pending changes, grid selection, imports, boards, and so on); they start no browser. The browser tests are described on [Testing](../../development/testing/). In the engine, `internal/web/*_test.go` covers the server side with a fake driver, and `make parity` checks that both front ends expose the same menus, actions and settings.

## Shortcuts and the browser

A new binding has to land in both UIs in the same change: the action table in `internal/keymap/action.go` of the engine, the global `switch` in `act.current` in `src/routes/Workspace.tsx` (or the tab that answers the `manydb:action` event), and the name in `SUPPORTED`, which decides what the help dialog greys out. `GET /api/meta` carries the resolved keymap, and `src/utils/keys.ts` runs the same state machine as `internal/keymap`.

## Design rules in brief

The full notes are in `DESIGN.md`. In short:

- **The connection's colour is the only accent** in a workspace. Edited cells are amber, deleted rows coral, new rows green, whatever the accent.
- **No cards, gradients or shadows inside the page.** Hairlines, 2 px corners, outline buttons. Dark is the default; light is cool slate.
- **Utilities on the element.** Do not add semantic classes to `styles.css`; it holds the palette tokens and a handful of shared utilities (`btn-primary`, `btn-ghost`, `btn-danger`, `btn-on`, `btn-icon`, `popover`, `menu-item`, `chip`, `toolbar`).
- **Every floating menu goes through `Layer`**; never write your own full-screen backdrop.
- **Plain words first.** A failure says what to check in one sentence and keeps the driver's text behind **Technical details**. Anything that loses work asks first.
- **Quality floor:** visible keyboard focus, reduced motion respected, usable at phone width, sentence case, no all-caps labels.

## See also

- [Development](../../development/): the Go side, the test databases and the release build.
- [HTTP API](../api/): what the app calls.
