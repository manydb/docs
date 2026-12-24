// Rasterises SVGs (freeze output) with Chromium so system fonts and glyph fallback apply.
//   node docs/tools/svg2png.mjs in.svg out.png [in2.svg out2.png ...]
//   node docs/tools/svg2png.mjs                  only checks that the font is there
import { launch } from './browser.mjs'
import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'
// The pictures are set in JetBrains Mono, read from its file: Chromium does not see every font of the machine (a font in
// ~/Library/Fonts, the Nerd Font build under its other name) and would take Menlo, whose letters are not as wide as the cells.
const DIRS = [process.env.MANYDB_FONT_DIR, os.homedir() + '/Library/Fonts', '/Library/Fonts', os.homedir() + '/.local/share/fonts', os.homedir() + '/.fonts', '/usr/share/fonts', '/usr/local/share/fonts'].filter(Boolean)
const FILES = DIRS.filter((d) => fs.existsSync(d)).flatMap((d) => fs.readdirSync(d, { recursive: true }).map((f) => path.join(d, String(f))))
const file = (style) => {
  for (const name of [`JetBrainsMono-${style}.`, `JetBrainsMono${style === 'Italic' ? '-Italic' : ''}[wght].`, `JetBrainsMonoNerdFont-${style}.`, `JetBrainsMonoNerdFontMono-${style}.`]) {
    const f = FILES.find((f) => path.basename(f).startsWith(name) && /\.(ttf|otf|woff2)$/.test(f)); if (f) return f
  }
  console.error(`the font JetBrains Mono (${style}) is not installed: install it or its Nerd Font build, or name its folder in MANYDB_FONT_DIR`); process.exit(1)
}
const css = [['Regular', 400, 'normal'], ['Bold', 700, 'normal'], ['Italic', 400, 'italic']].map(([name, weight, style]) =>
  `@font-face{font-family:"JetBrains Mono";font-weight:${weight};font-style:${style};src:url(data:font/ttf;base64,${fs.readFileSync(file(name)).toString('base64')})}`).join('')
const files = process.argv.slice(2)
const browser = await launch()
for (let i = 0; i + 1 < files.length; i += 2) {
  const svg = fs.readFileSync(files[i], 'utf8')
  const w = +(svg.match(/<svg[^>]*\swidth="([\d.]+)/)?.[1] || 1200), h = +(svg.match(/<svg[^>]*\sheight="([\d.]+)/)?.[1] || 800)
  const page = await browser.newPage({ viewport: { width: Math.ceil(w), height: Math.ceil(h) }, deviceScaleFactor: 2 })
  await page.setContent(`<!doctype html><html><head><style>${css}html,body{margin:0;background:transparent}svg{display:block}</style></head><body>${svg}</body></html>`)
  await page.evaluate(() => Promise.all(['400 13px', '700 13px', 'italic 400 13px'].map((f) => document.fonts.load(f + ' "JetBrains Mono"'))))
  await page.waitForTimeout(100)
  fs.mkdirSync(path.dirname(files[i + 1]), { recursive: true })
  await page.screenshot({ path: files[i + 1], omitBackground: true, clip: { x: 0, y: 0, width: w, height: h } })
  await page.close()
}
await browser.close()
