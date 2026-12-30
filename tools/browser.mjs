import assert from 'node:assert/strict';
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import AxeBuilder from '@axe-core/playwright';
import { chromium } from 'playwright';
import { readRoute, serve } from './serve.mjs';

const live = process.env.PORTFOLIO_ORIGIN;
const isolate = !live && process.env.ISOLATE_LOCAL_HTTP === '1';
const relay = Boolean(live && process.env.RELAY_PUBLIC_HTTP === '1');
const server = live || isolate ? null : await serve();
const origin = live || server?.origin || 'http://portfolio.test';
const folder = process.env.EVIDENCE_DIR || (live ? 'evidence/public' : 'evidence/browser');
const catalog = JSON.parse(await readFile('catalog.json', 'utf8'));
const desktop = { width: 1440, height: 960 };
const mobile = { width: 390, height: 844 };
const browser = await chromium.launch({ executablePath: process.env.CHROME_PATH || undefined, args: ['--no-sandbox'] });
const findings = [];
const sizes = [['desktop', desktop], ['mobile', mobile], ['narrow', { width: 320, height: 720 }]];
await mkdir(folder, { recursive: true });

async function newContext(options) {
  const context = await browser.newContext(options);
  if (isolate) {
    await context.route(origin + '/**', async (route) => {
      await route.fulfill(await readRoute(route.request().url()));
    });
  } else if (relay) {
    await context.route(origin + '/**', async (route) => {
      try {
        const response = await fetch(route.request().url(), { signal: AbortSignal.timeout(20000), redirect: 'manual' });
        const headers = {};
        for (const key of ['content-type', 'content-security-policy', 'location', 'referrer-policy', 'set-cookie']) {
          if (response.headers.has(key)) headers[key] = response.headers.get(key);
        }
        await route.fulfill({ status: response.status, headers, body: Buffer.from(await response.arrayBuffer()) });
      } catch {
        await route.abort('failed');
      }
    });
  }
  return context;
}

try {
  for (const [format, viewport] of sizes) {
    const context = await newContext({ viewport, javaScriptEnabled: true, isMobile: format !== 'desktop', hasTouch: format !== 'desktop' });
    for (const language of ['pt', 'en']) {
      const prefix = language === 'pt' ? '/' : '/en/';
      const section = language === 'pt' ? 'projetos/' : 'projects/';
      const routes = [prefix, ...catalog.projects.map((project) => prefix + section + project.slug + '/')];
      for (const [index, route] of routes.entries()) {
        const page = await context.newPage();
        const failures = [];
        const network = [];
        page.on('pageerror', (error) => failures.push(error.message));
        page.on('console', (message) => {
          if (['error', 'warning'].includes(message.type())) failures.push(message.text());
        });
        page.on('requestfailed', (request) => failures.push(`${request.url()} ${request.failure()?.errorText}`));
        page.on('request', (request) => {
          const url = new URL(request.url());
          if (url.protocol === 'http:' || url.protocol === 'https:') network.push(url.origin);
        });
        page.on('response', (response) => {
          if (response.status() >= 400) failures.push(`${response.status()} ${response.url()}`);
        });
        const response = await page.goto(origin + route, { waitUntil: 'networkidle' });
        assert.equal(response?.status(), 200, route);
        assert.equal(await page.locator('html').getAttribute('lang'), language === 'pt' ? 'pt-BR' : 'en');
        assert.equal(await page.locator('h1').count(), 1, route);
        const measured = await page.evaluate(() => ({
          viewport: innerWidth, document: document.documentElement.scrollWidth,
          storage: [localStorage.length, sessionStorage.length], forms: document.forms.length,
          interactiveScripts: Array.from(document.scripts).filter((item) => item.type !== 'application/ld+json').length,
        }));
        assert.ok(measured.document <= measured.viewport, `${format} ${route}: horizontal overflow`);
        assert.deepEqual(measured.storage, [0, 0]);
        assert.equal(measured.forms, 0);
        assert.equal(measured.interactiveScripts, index === 0 ? 1 : 0, route);
        assert.equal((await context.cookies()).length, 0);
        const ax = await new AxeBuilder({ page })
          .withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'best-practice']).analyze();
        assert.deepEqual(ax.violations.map(({ id, nodes }) => ({ id, targets: nodes.map((node) => node.target) })), [], route);
        const main = index === 0 ? 'inicio' : 'main';
        await page.keyboard.press('Tab');
        assert.equal(await page.locator(':focus').getAttribute('href'), '#' + main, route);
        await page.keyboard.press('Enter');
        assert.equal(await page.locator(':focus').getAttribute('id'), main, route);
        await page.evaluate(() => { document.activeElement.blur(); window.scrollTo(0, 0); });
        if (index < 2 && format !== 'narrow') {
          const name = index === 0 ? 'home' : 'copilot';
          await page.screenshot({ path: resolve(folder, `${name}-${language}-${format}.png`), fullPage: true });
          if (language === 'pt') {
            await page.screenshot({ path: resolve(folder, `${name}-pt-${format}-viewport.png`) });
          }
        }
        if (index === 0) {
          await page.locator('#language').click();
          assert.equal(new URL(page.url()).pathname, language === 'pt' ? '/en/' : '/');
          await page.locator('#language').click();
          assert.equal(new URL(page.url()).pathname, prefix);
          if (format !== 'desktop') await page.locator('#hamb').click();
          const returnURL = page.url();
          await page.locator('.navcatalog').click();
          const studies = page.locator('#sheet[open] a.study');
          await studies.first().waitFor();
          const targets = await studies.evaluateAll(links => links.map(a => new URL(a.href).pathname));
          assert.deepEqual(targets.sort(), routes.slice(1).sort());
          await page.locator('#search').fill('NR-1');
          assert.equal(await studies.count(), 1);
          await page.locator('#close').click();
          await page.waitForURL(returnURL);
          await page.locator('.case-copy [data-open="0"]').click();
          await page.locator('#sheet [data-choice="2"]').click();
          assert.equal(await page.locator('#sheet table.compare').count(), 2);
          await page.keyboard.press('Escape');
          await page.locator('#sheet').waitFor({ state: 'hidden' });
        }
        assert.deepEqual(failures, [], route);
        assert.deepEqual(network.filter((domain) => domain !== origin), [], `${format} ${route}`);
        findings.push({ route, format, requests: network.length, consoleErrorsOrWarnings: failures.length,
          thirdPartyRequests: network.filter((domain) => domain !== origin).length,
          axeViolations: ax.violations.length, axeIncomplete: ax.incomplete.map(({ id }) => id),
          axePassed: ax.passes.length, keyboardSkipLink: true });
        await page.close();
      }
      const noScript = await newContext({ javaScriptEnabled: false, viewport });
      const page = await noScript.newPage();
      await page.goto(origin + prefix);
      await page.locator('a.language').click();
      const otherPrefix = language === 'pt' ? '/en/' : '/';
      assert.equal(new URL(page.url()).pathname, otherPrefix);
      await page.locator('a.language').click();
      const target = page.locator('a.study[href$="' + routes[1] + '"]');
      assert.equal(await target.count(), 1);
      const casePath = new URL(await target.getAttribute('href'), page.url()).pathname;
      await page.goto(origin + casePath);
      assert.equal(new URL(page.url()).pathname, routes[1]);
      await page.locator('a.language').click();
      assert.equal(new URL(page.url()).pathname.split('/').at(-2), routes[1].split('/').at(-2));
      await page.locator('a.back').click();
      assert.equal(new URL(page.url()).hash, '#projects');
      await noScript.close();
    }
    await context.close();
  }
  if (process.env.SKIP_VIDEO !== '1') {
    const context = await newContext({ viewport: { width: 1280, height: 800 },
      recordVideo: { dir: folder, size: { width: 1280, height: 800 } } });
    const page = await context.newPage();
    const video = page.video();
    await page.goto(origin + '/');
    await page.waitForTimeout(2200);
    await page.locator('.navcatalog').click();
    await page.waitForTimeout(1800);
    const study = await page.locator('a.study').first().getAttribute('href');
    await page.goto(origin + new URL(study).pathname);
    await page.waitForTimeout(1800);
    await page.locator('#validation').scrollIntoViewIfNeeded();
    await page.waitForTimeout(2200);
    await page.locator('a.language').click();
    await page.waitForTimeout(2000);
    await page.locator('a.back').click();
    await page.waitForTimeout(1800);
    await page.locator('#close').click();
    await page.locator('nav a[href="#contato"]').click();
    await page.waitForTimeout(2200);
    await context.close();
    const temporaryVideo = await video.path();
    await video.saveAs(resolve(folder, 'demonstracao.webm'));
    const { unlink } = await import('node:fs/promises');
    await unlink(temporaryVideo);
  }
  await writeFile(resolve(folder, 'browser.json'), JSON.stringify({ origin, chromium: browser.version(), isolatedLocalHttp: isolate, relayedPublicHttp: relay, findings }, null, 2));
  console.log(`${findings.length} page/viewport checks passed in Chromium ${browser.version()}. Evidence in ${folder}.`);
} finally {
  await browser.close();
  server?.stop();
}
