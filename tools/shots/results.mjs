// The pictures of query tabs, results, charts, history and saved queries: one entry per picture, by its name.
import fs from 'node:fs'
import { fileURLToPath } from 'node:url'
import { connect, prefix } from './lib.mjs'
const file = (name) => fs.readFileSync(new URL('./files/' + name, import.meta.url), 'utf8').trimEnd()
const saved = (name) => fs.readFileSync(new URL('../env/data/manydb/queries/' + name, import.meta.url), 'utf8').trimEnd()
const button = (page, name, n = 0) => page.getByRole('button', { name, exact: true }).nth(n).click()

// A new query tab with the text, and everything in it run when `run` is set.
async function query(page, sql, run) {
  await button(page, 'New query'); await page.waitForTimeout(600)
  await page.locator('.cm-content').last().click()
  await page.keyboard.insertText(sql); await page.keyboard.press('Escape'); await page.waitForTimeout(300)
  if (run) { await button(page, 'Run all'); await page.waitForTimeout(1800) }
}
const cell = (page, text) => page.getByRole('gridcell', { name: text, exact: true }).first()

const SHOTS = {
  'editor-query-tab': (p) => query(p, file('two-queries.sql'), true),
  'results-tabs': async (p) => { await query(p, file('orders-report.sql'), true); await p.getByRole('tab', { name: /By status/ }).first().click() },
  'results-pinned': async (p) => {
    await query(p, file('orders-report.sql'), true); await p.getByRole('tab', { name: /By status/ }).first().click()
    await button(p, 'Pin result'); await p.waitForTimeout(300); await button(p, 'Run all'); await p.waitForTimeout(1800)
    await p.getByRole('tab', { name: /By status/ }).first().click()
  },
  'results-quick-look': async (p) => {
    await SHOTS['results-tabs'](p); await cell(p, '742.92').click(); await p.waitForTimeout(300); await p.keyboard.press('Enter')
  },
  'results-find': async (p) => {
    await query(p, file('orders-report.sql'), true); await p.getByRole('tab', { name: /SELECT country/ }).first().click(); await cell(p, 'AU').click()
    await p.keyboard.press('/'); await p.waitForTimeout(600); await p.keyboard.type('FR', { delay: 40 }); await p.keyboard.press('Enter')
  },
  'results-copy-as': async (p) => { await SHOTS['results-tabs'](p); await cell(p, '742.92').click(); await prefix(p, 'Alt+c') },
  'results-column-menu': async (p) => { await SHOTS['results-tabs'](p); await p.getByRole('columnheader', { name: 'orders' }).last().click({ button: 'right' }) },
  'results-export': async (p) => { await SHOTS['results-tabs'](p); await cell(p, 'delivered').click(); await prefix(p, 'Shift+E') },
  'results-load-more': (p) => query(p, file('all-orders.sql'), true),
  'results-message': async (p) => { await query(p, file('notice.sql'), true) },
  'results-error': (p) => query(p, file('typo.sql'), true),
  'results-chart-bar': async (p) => { await query(p, saved('reports/monthly-revenue.sql'), true); await button(p, 'Chart') },
  'results-chart-board': async (p) => { await SHOTS['results-chart-bar'](p); await button(p, 'Add to Metrics Board'); await p.waitForTimeout(500); await p.keyboard.type('Revenue') },
  'results-chart-multi': async (p) => { await query(p, file('monthly.sql'), true); await button(p, 'Chart') },
  'results-chart-pie': async (p) => { await query(p, file('status-pie.sql'), true); await button(p, 'Chart') },
  'results-explain': async (p) => { await query(p, saved('top-customers.sql')); await button(p, 'Explain') },
  'results-explain-mysql': async (p) => { await query(p, file('mysql-large-orders.sql')); await button(p, 'Explain') },
  'results-history': (p) => button(p, 'History'),
  'workspace-sidebar-history': (p) => button(p, 'History'),
  'results-history-menu': async (p) => { await button(p, 'History'); await p.waitForTimeout(800); await button(p, 'Actions for this statement') },
  'results-queries-menu': async (p) => { await button(p, 'Saved queries'); await p.waitForTimeout(800); await button(p, 'Actions for Monthly revenue') },
  'results-queries': (p) => button(p, 'Saved queries'),
  'results-queries-sort': async (p) => { await button(p, 'Saved queries'); await p.waitForTimeout(600); await p.getByText('Sort by name').first().click() },
  'results-queries-add': async (p) => {
    await query(p, saved('top-customers.sql').replace(/^--.*\n/gm, '')); await button(p, 'Save query'); await p.waitForTimeout(500)
    await p.keyboard.press('ControlOrMeta+a'); await p.keyboard.type('reports/Top customers by country')
  },
  'results-queries-keyword': async (p) => { await button(p, 'New query'); await p.waitForTimeout(600); await p.locator('.cm-content').last().click(); await p.keyboard.type('look', { delay: 80 }) },
}

export default async (page, { name }) => {
  if (name === 'results-files-viewer') {  // opened from the list of connections
    const chosen = page.waitForEvent('filechooser'); await button(page, 'Open file…')
    await (await chosen).setFiles(fileURLToPath(new URL('./files/orders-report.sql', import.meta.url))); await page.waitForTimeout(1200); return
  }
  await connect(page, name === 'results-explain-mysql' ? 'Shop (MySQL)' : 'Shop (Postgres)')
  await SHOTS[name](page); await page.waitForTimeout(900)
}
