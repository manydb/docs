// The pictures of export, import, backup and restore: one entry per picture. They write only to the database shop_tools and the
// home folder of the run.
// The import ones need the table of ../seed/io.sql.
import fs from 'node:fs'
import { fileURLToPath } from 'node:url'
import { connect, openTable, pick, prefix } from './lib.mjs'
const box = (page, name) => page.getByRole('dialog').last().getByRole('checkbox', { name })
const button = (page, name) => page.getByRole('dialog').last().getByRole('button', { name, exact: true }).click()

const importing = async (page, file) => {
  await page.getByRole('treeitem', { name: /^docs_io_suppliers/ }).first().click(); await page.getByText('This table has no rows yet.').waitFor(); await prefix(page, 'Shift+I'); await page.getByRole('dialog').waitFor()
  await page.locator('[role=dialog] input[type=file]').setInputFiles(fileURLToPath(new URL('./files/io/' + file, import.meta.url))); await page.getByText(/^Preview of/).waitFor()
}
const exporting = async (page) => { await openTable(page, 'orders'); await prefix(page, 'Shift+E'); await page.getByRole('dialog').waitFor() }

// The form of a backup, filled in and reviewed.
const backup = async (page, file) => { await prefix(page, 'b'); await page.getByRole('dialog').waitFor(); await page.getByLabel('File', { exact: true }).or(page.getByPlaceholder('name of the backup file')).first().fill(file); await button(page, 'Review command'); await page.waitForTimeout(700) }
// The home folder of this run is a throwaway one with a name of its own: the picture shows it as /home/me.
const home = (page) => page.evaluate((dir) => {
  const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT)
  while (w.nextNode()) w.currentNode.data = w.currentNode.data.replaceAll('/private' + dir, dir).replaceAll(dir, '/home/me')
}, process.env.MANYDB_DOCS_HOME)

const SHOTS = {
  'io-backup-dialog': async (p) => { await backup(p, 'cache.rdb'); await p.getByText('This will run').waitFor(); await home(p) },
  'io-backup-run': async (p) => { await SHOTS['io-backup-dialog'](p); await button(p, 'Back up'); await p.getByText(/^Done\./).waitFor(); await home(p) },
  'io-jobs': async (p) => { await SHOTS['io-backup-run'](p); await p.keyboard.press('Escape'); await p.getByRole('dialog').waitFor({ state: 'hidden' }); await p.getByRole('button', { name: /^Jobs/ }).click(); await p.waitForTimeout(500); await home(p) },
  'io-backup-missing': (p) => backup(p, ''),
  'io-backup-readonly': async (p) => { await prefix(p, 'b'); await p.getByText('backup and restore are refused').waitFor() },
  'io-export-sql': async (p) => {
    await exporting(p); await pick(p, 'Format', 'SQL INSERTs'); await box(p, /table structure/).check(); await box(p, /Drop the table first/).check()
  },
  'io-export-result': async (p) => {
    await p.getByRole('button', { name: 'New query', exact: true }).first().click(); await p.waitForTimeout(600); await p.locator('.cm-content').last().click()
    await p.keyboard.insertText(fs.readFileSync(new URL('./files/orders-report.sql', import.meta.url), 'utf8').trimEnd()); await p.keyboard.press('Escape'); await p.getByRole('button', { name: 'Run all', exact: true }).click(); await p.waitForTimeout(1800)
    await p.getByRole('gridcell', { name: 'delivered', exact: true }).first().click(); await prefix(p, 'Shift+E'); await p.getByRole('dialog').waitFor()
  },
  'io-export-many': async (p) => { await p.getByRole('treeitem', { name: /^orders/ }).first().click({ button: 'right' }); await p.getByRole('menuitem', { name: /^Export & import/ }).click(); await p.getByRole('menuitem', { name: /^Export several tables/ }).click(); await p.getByRole('dialog').waitFor() },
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

const CONNECTION = { 'io-backup-dialog': 'Cache (Redis)', 'io-backup-run': 'Cache (Redis)', 'io-jobs': 'Cache (Redis)', 'io-backup-missing': 'Shop (MySQL)', 'io-backup-readonly': 'Shop prod replica' }

export default async (page, { name }) => { await connect(page, CONNECTION[name]); await SHOTS[name](page); await page.waitForTimeout(900) }
