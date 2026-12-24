// The pictures of the schema diff, data diff, users and process list: one entry per picture, by its name.
// The diffs need the database of ../seed/tools-diff.sql, the process list the user of ../env/variants/process-list.
import { connect, openTable, pick, prefix } from './lib.mjs'

const open = async (page, entry) => {
  await page.keyboard.press('Control+d'); await page.waitForTimeout(200); await page.keyboard.press('p'); await page.waitForTimeout(500)
  await page.keyboard.type(entry, { delay: 30 }); await page.waitForTimeout(500); await page.keyboard.press('Enter'); await page.getByRole('dialog').last().waitFor(); await page.waitForTimeout(1200)
}
const button = (page, name) => page.getByRole('button', { name, exact: true }).last().click()

const SHOTS = {
  'tools-schema-diff': async (p) => { await open(p, 'schema diff'); await pick(p, 'From schema', 'docs_tools_v1'); await pick(p, 'To schema', 'docs_tools_v2') },
  'tools-schema-diff-result': async (p) => { await SHOTS['tools-schema-diff'](p); await button(p, 'Plan changes'); await p.getByText(/^Send \d+ statements/).waitFor() },
  'tools-data-diff': async (p) => { await pick(p, 'Schema', 'docs_tools_v1'); await p.waitForTimeout(900); await open(p, 'data diff'); await pick(p, 'From table', 'customers'); await pick(p, 'To table', 'customers_import') },
  'tools-data-diff-preview': async (p) => { await SHOTS['tools-data-diff'](p); await button(p, 'Plan changes'); await p.getByText(/^Send \d+ statements/).waitFor() },
  'tools-board': async (p) => { await prefix(p, 'm'); await p.getByText('Latest orders').waitFor(); await p.waitForTimeout(1500) },
  'tools-diagram-fk': async (p) => {
    await prefix(p, 'd'); const box = (name) => p.locator(`[data-tbl$="${name}"]`); await box('reviews').waitFor(); await p.waitForTimeout(800)
    await box('reviews').locator('[data-link=customer_id]').hover(); await p.mouse.down(); const to = await box('customers').locator('[data-col=id]').boundingBox()
    await p.mouse.move(to.x + 60, to.y + 8, { steps: 8 }); await p.mouse.up(); await p.getByRole('dialog').waitFor()
  },
  'tools-users': (p) => open(p, 'user management'),
  'tools-users-grant': async (p) => {
    await open(p, 'user management'); await button(p, 'Grant: manydb@%'); await p.getByLabel('Object', { exact: true }).fill('shop.customers'); await p.getByLabel('Columns', { exact: true }).fill('email, city')
    for (const x of ['SELECT', 'UPDATE']) await p.getByRole('checkbox', { name: x, exact: true }).check()
  },
  'tools-users-preview': async (p) => { await SHOTS['tools-users-grant'](p); await button(p, 'Preview') },
  'tools-processes': async (p) => {
    await openTable(p, 'orders'); await openTable(p, 'customers'); await open(p, 'process list'); const row = p.getByRole('dialog').getByRole('row')
    await row.nth(2).getByRole('checkbox').check(); await row.nth(1).getByRole('checkbox').check(); await row.nth(2).click({ button: 'right', position: { x: 480, y: 16 } })
  },
}

export default async (page, { name }) => { await connect(page, /users|processes/.test(name) ? 'Shop (MySQL)' : 'Shop (Postgres)'); await SHOTS[name](page); await page.waitForTimeout(900) }
