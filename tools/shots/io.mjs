// The pictures of export, import, backup and restore that write nothing outside the database shop_tools: one entry per picture.
// The import ones need the table of ../seed/io.sql.
import { fileURLToPath } from 'node:url'
import { connect, openTable, prefix } from './lib.mjs'
const box = (page, name) => page.getByRole('dialog').last().getByRole('checkbox', { name })
const button = (page, name) => page.getByRole('dialog').last().getByRole('button', { name, exact: true }).click()

const importing = async (page, file) => {
  await page.getByRole('treeitem', { name: /^docs_io_suppliers/ }).first().click(); await page.getByText('This table has no rows yet.').waitFor(); await prefix(page, 'Shift+I'); await page.getByRole('dialog').waitFor()
  await page.locator('[role=dialog] input[type=file]').setInputFiles(fileURLToPath(new URL('./files/io/' + file, import.meta.url))); await page.getByText(/^Preview of/).waitFor()
}
const exporting = async (page) => { await openTable(page, 'orders'); await prefix(page, 'Shift+E'); await page.getByRole('dialog').waitFor() }

const SHOTS = {
  'io-import-dialog': (p) => importing(p, 'suppliers.csv'),
  'io-import-done': async (p) => { await importing(p, 'suppliers.csv'); await box(p, 'Empty is NULL').check(); await p.waitForTimeout(600); await button(p, 'Import'); await p.getByText(/^Done\./).waitFor() },
  'io-import-error': async (p) => { await importing(p, 'suppliers-bad.csv'); await button(p, 'Import'); await p.getByText(/^Not finished/).waitFor() },
  'io-import-create': async (p) => { await importing(p, 'feed.json'); await box(p, 'Create the table').check(); await p.getByLabel('New table').fill('docs_io_feed') },
  'io-import-sql': (p) => importing(p, 'notes-dump-pg.sql'),
  'io-export-dialog': exporting,
  'io-restore-dialog': async (p) => {
    await prefix(p, 'Shift+B'); await p.getByRole('dialog').waitFor(); await p.getByRole('dialog').getByRole('textbox').first().fill('shop.sql')
    await box(p, /Restore into a new database/).check(); await p.getByLabel('New database name').fill('shop_io_restored')
  },
}

export default async (page, { name }) => { await connect(page); await SHOTS[name](page); await page.waitForTimeout(900) }
