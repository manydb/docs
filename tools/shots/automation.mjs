// The pictures of the MCP server, whose client is ../env/variants/mcp/beside.py: one entry per picture.
import { connect } from './lib.mjs'
const sheet = (page) => page.getByRole('dialog').filter({ hasText: 'MCP client wants to run a statement' })

const SHOTS = {
  'automation-mcp-approval': (p) => sheet(p).waitFor({ timeout: 30000 }),
  'automation-mcp-activity': async (p) => {
    await sheet(p).waitFor({ timeout: 30000 }); await p.waitForTimeout(1200); await sheet(p).getByRole('button', { name: 'Deny' }).click(); await sheet(p).waitFor({ state: 'hidden' })
    await p.locator('button:has-text("Shop (Postgres)")').first().click(); await p.getByText('MCP activity').click(); await p.getByText('denied by the user').first().waitFor()
  },
}

export default async (page, { name }) => { await connect(page); await SHOTS[name](page); await page.waitForTimeout(900) }
