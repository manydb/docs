---
title: Quick look
description: Open one value in a viewer with raw, tree, pretty, minified and hex modes, image, PDF and geometry previews, and save or load the bytes.
weight: 60
---

Quick look (`quick_look`) shows the full value of a cell in a scrollable pane instead of the truncated grid cell. It is in the cell menu of both UIs. In the terminal {{< key "Enter" >}} opens it on a cell you cannot edit; in the browser Ctrl+click or middle-click a cell.

Modes along the top of the viewer:

| Mode | Shows |
|---|---|
| Raw | the value as stored |
| Tree | a collapsible tree for JSON, arrays and documents |
| PRETTY / MINIFY | JSON re-indented or compacted (`[table] auto_pretty_json` does this in the grid itself) |
| Hex | bytes with offsets; binary cells can be edited here |

Binary values are sniffed: images are previewed when `[table] image_preview` is on, PDFs open in the browser's viewer, and geometries show their text and, in the browser, a small map when `[table] decode_spatial` is on. **Save** writes the bytes to a file and **Load** replaces them from one (a pending edit until committed).

Copy from quick look copies the whole value, not the truncated cell text.

## Large values

The browser loads a table page with only the first 1 KB of a binary value over 8 KB. The rest is read when you open, copy or duplicate it. Exports write the whole value. [Find](../find/) looks only at the start of such a value, and **Replace** leaves it alone.

A value of more than 256 KB opens as its start. The terminal says how long the value is, and {{< key "c" >}} copies all of it. The browser counts a binary value as hex, two characters for a byte, so for those the limit is 128 KB. It shows the type and size of the value, and a picture of up to 8 MB as the picture. These work without drawing the rest:

- **Save to file…** writes the whole value.
- **Load from file…** puts a file in its place: a text, or up to 8 MB of anything else.
- **Set NULL**, **Set DEFAULT** and **Set empty**.
- **Show all and edit** (**Show all** on a read-only cell) opens the whole value in the editor. It is offered up to 8 MB, which is 4 MB for a binary value, and takes a moment.
