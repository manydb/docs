// The report after importing scratch/shop.wtdb (passphrase pw).
// Run it against a throwaway server (serve-copy.sh): the import adds connections.
export default async (page) => {
  await page.waitForTimeout(1000)
  await page.click('role=button[name="Import…"]')
  await page.waitForTimeout(300)
  await page.setInputFiles('input[type=file]', new URL('./scratch/shop.wtdb', import.meta.url).pathname)
  await page.fill('role=textbox[name="Passphrase"]', 'pw')
  await page.waitForTimeout(200)
  await page.click('role=button[name="Import"]')
  await page.waitForTimeout(1500)
}
