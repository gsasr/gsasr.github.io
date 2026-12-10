import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { extname } from 'node:path';
import { chromium } from 'playwright';

const catalog = JSON.parse(await readFile('catalog.json', 'utf8'));
const browser = await chromium.launch({
  executablePath: process.env.CHROME_PATH || undefined,
  args: ['--no-sandbox'],
});
try {
  const page = await browser.newPage({ viewport: { width: 1200, height: 630 } });
  await mkdir('assets', { recursive: true });
  await mkdir('evidence/sources', { recursive: true });
  for (const project of catalog.projects) {
    const asset = project.evidence.desktop;
    const source = `https://raw.githubusercontent.com/gsasr/${project.slug}/main/${asset}`;
    const original = `evidence/sources/${project.slug}-original${extname(asset)}`;
    let bytes;
    try {
      bytes = await readFile(original);
    } catch (error) {
      if (error.code !== 'ENOENT') throw error;
      const response = await fetch(source);
      if (!response.ok) throw new Error(`HTTP ${response.status} ${source}`);
      bytes = Buffer.from(await response.arrayBuffer());
      await writeFile(original, bytes);
    }
    const mime = asset.endsWith('.png') ? 'image/png' : 'image/jpeg';
    const encoded = await page.evaluate(async ({ mime, data }) => {
      const image = new Image();
      image.src = `data:${mime};base64,${data}`;
      await image.decode();
      const canvas = document.createElement('canvas');
      canvas.width = 960;
      canvas.height = 540;
      const scale = Math.min(canvas.width / image.width, canvas.height / image.height);
      const width = image.width * scale;
      const height = image.height * scale;
      const context = canvas.getContext('2d');
      context.fillStyle = '#101d31';
      context.fillRect(0, 0, canvas.width, canvas.height);
      context.drawImage(image, (canvas.width - width) / 2, (canvas.height - height) / 2, width, height);
      return canvas.toDataURL('image/webp', 0.84).split(',')[1];
    }, { mime, data: bytes.toString('base64') });
    await writeFile(`assets/${project.slug}.webp`, Buffer.from(encoded, 'base64'));
  }
  await page.setContent('<!doctype html><style>body{margin:0;background:#101d31;color:#f4f7ff;font-family:Segoe UI,Arial,sans-serif}main{height:630px;padding:130px 90px;box-sizing:border-box;background:radial-gradient(ellipse at 92% 30%,#284d70,transparent 65%)}p{font-size:28px;color:#a7d4ff;margin:0}h1{font-size:78px;letter-spacing:-4px;line-height:1.06;margin:30px 0}strong{display:inline-grid;place-items:center;border:1px solid #7197bf;width:66px;height:66px;color:#a7d4ff;font-size:27px}</style><main><strong>GS</strong><h1>Gabriel Santa Rosa</h1><p>HR Executive, ValoraLab Founder &amp; Applied AI Builder</p></main>');
  await page.screenshot({ path: 'assets/social.jpg', quality: 88 });
  await page.setViewportSize({ width: 64, height: 64 });
  await page.setContent('<!doctype html><style>body{margin:0;background:#101d31;color:#a7d4ff;display:grid;place-items:center;height:64px;font:bold 27px Segoe UI,Arial,sans-serif}span{display:grid;place-items:center;width:54px;height:54px;border:1px solid #7197bf}</style><span>GS</span>');
  await page.screenshot({ path: 'assets/icon.png' });
} finally {
  await browser.close();
}
