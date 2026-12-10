// Exercise public scenarios without credentials or visitor data.
import assert from 'node:assert/strict';
import { mkdir, writeFile } from 'node:fs/promises';
import { chromium } from 'playwright';

const folder = 'evidence/sources';
const root = 'https://gsasr.github.io/';
const scenarios = {
  'people-analytics-ai-copilot': async (page) => {
    await page.locator('a[href="#copiloto"]').click();
    await page.locator('#question').fill('Quais unidades têm maior turnover voluntário?');
    await page.locator('#chat button[type=submit]').click();
    await page.waitForFunction(() => !document.querySelector('#answer').textContent.includes('Escolha um caso'));
    return (await page.locator('#answer h3').textContent()).trim();
  },
  'hr-onboarding-agent': async (page) => {
    await page.locator('[data-scenario=completo]').click();
    await page.locator('#run-btn').click();
    await page.locator('#export-btn:enabled').waitFor();
    return (await page.locator('#result-title').textContent()).trim();
  },
  'dio-lab-nora-nr1': async (page) => {
    await page.locator('#scenarios button').first().click();
    const result = page.locator('#result');
    const previous = await result.textContent();
    await page.locator('#run').click();
    await page.waitForFunction((before) => document.querySelector('#result').textContent !== before, previous);
    return (await result.textContent()).trim().slice(0, 95);
  },
  'voice-intake-lab': async (page) => {
    await page.locator('#scenarios button').first().click();
    const transcript = (await page.locator('#transcript').textContent()).trim();
    assert.ok(transcript.length > 15);
    await page.locator('#reviewed').check();
    await page.locator('#confirm').click();
    await page.locator('#export:enabled').waitFor();
    return (await page.locator('#status').textContent()).trim();
  },
};

await mkdir(folder, { recursive: true });
const browser = await chromium.launch({ executablePath: process.env.CHROME_PATH || undefined });
const summary = [];
try {
  for (const [key, scenario] of Object.entries(scenarios)) {
    for (const [format, viewport] of [['desktop', { width: 1440, height: 960 }], ['mobile', { width: 390, height: 844 }]]) {
      const context = await browser.newContext({ viewport, isMobile: format === 'mobile' });
      const page = await context.newPage();
      const url = root + key + '/';
      const failures = [];
      try {
        if (process.env.RELAY_PUBLIC_HTTP === '1') {
          await context.route(url + '**', async (route) => {
            try {
              const upstream = await fetch(route.request().url(), { redirect: 'error', signal: AbortSignal.timeout(16000) });
              await route.fulfill({
                status: upstream.status, contentType: upstream.headers.get('content-type') || undefined,
                body: Buffer.from(await upstream.arrayBuffer()),
              });
            } catch (error) {
              failures.push(error.message);
              await route.abort('failed');
            }
          });
        }
        page.on('pageerror', (error) => failures.push(error.message));
        page.on('response', (response) => {
          if (response.status() >= 400 && response.url().startsWith(url)) failures.push(`HTTP ${response.status()} ${response.url()}`);
        });
        const response = await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 20000 });
        assert.equal(response?.status(), 200);
        page.setDefaultTimeout(8000);
        const outcome = await scenario(page);
        const layout = await page.evaluate(() => ({ viewport: innerWidth, contentWidth: document.documentElement.scrollWidth }));
        await page.screenshot({ path: `${folder}/${key}-${format}-live.png` });
        summary.push({ key, format, outcome, ...layout, failures });
      } catch (error) {
        summary.push({ key, format, error: error.message.split('\n')[0], failures });
      } finally {
        await context.close();
      }
    }
  }
} finally {
  await browser.close();
}
await writeFile(`${folder}/demo-browser.json`, JSON.stringify({ browser: browser.version(), relayed: process.env.RELAY_PUBLIC_HTTP === '1', summary }, null, 2));
for (const row of summary) console.log(JSON.stringify(row));
if (summary.some(({ error, failures }) => error || failures.length)) process.exitCode = 1;
