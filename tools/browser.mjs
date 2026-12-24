// The browser of the tools: Playwright's own Chromium when installed, else an installed Chromium-based browser (Brave, Chrome, Edge).
import { chromium } from 'playwright'
export async function launch() {
  const candidates = [
    () => chromium.launch(),
    () => chromium.launch({ channel: 'chromium' }),
    () => chromium.launch({ channel: 'chrome' }),
    () => chromium.launch({ executablePath: '/Applications/Brave Browser.app/Contents/MacOS/Brave Browser' }),
    () => chromium.launch({ channel: 'msedge' }),
  ]
  let err
  for (const c of candidates) { try { return await c() } catch (e) { err = e } }
  throw err
}
