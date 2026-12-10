import { mkdir, writeFile } from 'node:fs/promises';
import { createServer } from 'node:net';
import { resolve } from 'node:path';
import lighthouse, { desktopConfig } from 'lighthouse';
import { chromium } from 'playwright';
import { serve } from './serve.mjs';

const live = process.env.PORTFOLIO_ORIGIN;
const server = live ? null : await serve();
const origin = live || server.origin;
const folder = process.env.EVIDENCE_DIR || 'evidence/lighthouse';
const backgroundPattern = !live ? process.env.LIGHTHOUSE_BACKGROUND_PATTERN : undefined;
const reports = [];
const routes = [['pt-home', '/'], ['en-home', '/en/'],
  ['pt-copilot', '/projetos/people-analytics-ai-copilot/']];
await mkdir(folder, { recursive: true });

const socket = createServer();
await new Promise((done) => socket.listen(0, '127.0.0.1', done));
const { port } = socket.address();
await new Promise((done) => socket.close(done));
const browser = await chromium.launch({
  executablePath: process.env.CHROME_PATH || undefined,
  args: [`--remote-debugging-port=${port}`],
});
try {
  for (const [name, route] of routes) {
    for (const mode of ['desktop', 'mobile']) {
      const output = resolve(folder, `${name}-${mode}.json`);
      const result = await lighthouse(origin + route, {
        hostname: '127.0.0.1', port, logLevel: 'silent', output: 'json', maxWaitForLoad: 12000,
        onlyCategories: ['performance', 'accessibility', 'best-practices', 'seo'],
        blockedUrlPatterns: backgroundPattern ? [backgroundPattern] : undefined,
      }, mode === 'desktop' ? desktopConfig : undefined);
      if (!result || result.lhr.runtimeError) throw new Error(JSON.stringify(result?.lhr.runtimeError));
      const report = result.lhr;
      await writeFile(output, result.report);
      const categories = Object.fromEntries(Object.entries(report.categories).map(([key, category]) => [key, Math.round(category.score * 100)]));
      const metrics = Object.fromEntries(['first-contentful-paint', 'largest-contentful-paint', 'total-blocking-time',
        'cumulative-layout-shift', 'speed-index', 'total-byte-weight'].map((key) => [key, report.audits[key].numericValue]));
      const scoredFailures = Object.values(report.categories).flatMap((category) =>
        category.auditRefs.filter(({ id, weight }) => weight > 0 && report.audits[id].score < 1).map(({ id }) => id));
      const item = { route, mode, version: report.lighthouseVersion, categories, metrics, scoredFailures };
      reports.push(item);
      console.log(JSON.stringify(item));
    }
  }
  await writeFile(resolve(folder, 'summary.json'), JSON.stringify({ origin, backgroundPattern, reports }, null, 2));
} finally {
  await browser.close();
  server?.stop();
}
