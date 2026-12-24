// The pictures of the workspace in the browser: one entry per picture, by its name.
import { connect, openTable, prefix } from './lib.mjs'
const cell = (page, row, col) => page.locator('[role=row]').nth(row).getByRole('gridcell').nth(col)
const button = (page, name) => page.getByRole('button', { name, exact: true }).first().click()
const orders = async (page, conn) => { await connect(page, conn); await openTable(page, 'orders') }
const tab = (page, name) => page.getByRole('tab', { name: new RegExp(name) }).last()

// On a phone the list of objects is behind a button.
const phone = async (page, table) => {
  await page.getByText('Shop (Postgres)', { exact: true }).first().tap(); await page.getByText('Objects', { exact: true }).waitFor(); await page.waitForTimeout(1200)
  if (!table) return
  await page.getByText('Objects', { exact: true }).tap(); await page.waitForTimeout(700)
  await page.getByRole('treeitem', { name: new RegExp('^' + table) }).first().tap(); await page.waitForTimeout(1800)
}

// The part of an address that the page keeps when the reader has no token.
const noToken = async (page, base, path) => { await page.evaluate(() => { sessionStorage.clear(); localStorage.clear() }); await page.goto('about:blank'); await page.goto(base + path, { waitUntil: 'networkidle' }) }

const SHOTS = {
  'web-ui-workspace': (p) => orders(p),
  'web-ui-light': (p) => orders(p),
  'web-ui-production': (p) => orders(p, 'Shop prod replica'),
  'web-ui-workspace-switcher': async (p) => { await orders(p); await p.locator('button:has-text("Shop (Postgres)")').first().click() },
  'web-ui-tab-menu': async (p) => { await orders(p); await tab(p, 'orders').click({ button: 'right' }) },
  'web-ui-deeplink-table': async (p, { withToken }) => {
    await connect(p); await p.goto(withToken(new URL(p.url()).pathname + '/t/public/orders?db=shop&filter=' + encodeURIComponent('{"Filters":[{"Column":"status","Op":"=","Value":"paid"}]}')), { waitUntil: 'networkidle' })
    await p.getByText('150', { exact: false }).first().waitFor(); await p.waitForTimeout(600); await tab(p, 'orders').click()
  },
  'web-ui-copy-link': async (p, helpers) => { await SHOTS['web-ui-deeplink-table'](p, helpers); await tab(p, 'orders').click({ button: 'right' }); await p.getByRole('menuitem', { name: 'Copy link' }).hover() },
  'web-ui-grid-menu': async (p) => { await orders(p); await cell(p, 3, 2).click({ button: 'right' }) },
  'web-ui-help': async (p) => { await orders(p); await cell(p, 3, 2).click(); await prefix(p, '?') },
  'web-ui-reconnect': async (p) => { await orders(p); await prefix(p, 'Shift+R') },
  'web-ui-changeset-tray': async (p) => {
    await orders(p); await cell(p, 1, 2).dblclick(); await p.waitForTimeout(500); await p.keyboard.press('ControlOrMeta+a'); await p.keyboard.type('shipped'); await p.keyboard.press('Control+Enter'); await p.waitForTimeout(400)
    await cell(p, 3, 2).click(); await prefix(p, 'Delete')
  },
  'web-ui-session-ended': async (p, { withToken }) => { await p.goto(withToken('/s/no-such-session'), { waitUntil: 'networkidle' }) },
  'web-ui-mobile-drawer': async (p) => { await phone(p); await p.getByText('Objects', { exact: true }).tap() },
  'web-ui-mobile-table': (p) => phone(p, 'orders'),
  'web-ui-mobile-editor': (p) => phone(p),
  'web-ui-mobile-menu': async (p) => { await phone(p); await p.getByRole('button', { name: 'Menu', exact: true }).tap() },
  'web-ui-login': (p) => p.getByPlaceholder('Password').waitFor(),
  'web-ui-login-wrong': async (p) => { await p.getByPlaceholder('Password').fill('not-the-password'); await p.keyboard.press('Enter'); await p.getByText('wrong password').waitFor() },
  'web-ui-token-needed': async (p, { base }) => { await connect(p); await noToken(p, base, new URL(p.url()).pathname + '/t/public/orders') },
  'web-ui-toolbar-custom': (p) => orders(p),
  'workspace-split-down': async (p) => {
    await connect(p); await button(p, 'New query'); await p.waitForTimeout(600); await p.locator('.cm-content').last().click(); await p.keyboard.insertText('select * from customers limit 5;')
    await button(p, 'Split down'); await p.waitForTimeout(500); await p.locator('.cm-content').last().click(); await p.keyboard.insertText('select count(*) from orders;')
  },
  'workspace-tab-close': async (p) => {
    await orders(p); await cell(p, 1, 2).dblclick(); await p.waitForTimeout(500); await p.keyboard.press('ControlOrMeta+a'); await p.keyboard.type('shipped'); await p.keyboard.press('Control+Enter'); await p.waitForTimeout(400)
    await prefix(p, 'w')
  },
}

export default async (page, helpers) => { await SHOTS[helpers.name](page, helpers); await page.waitForTimeout(800) }
