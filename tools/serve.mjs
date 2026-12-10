import { createServer } from 'node:http';
import { readFile } from 'node:fs/promises';
import { extname, resolve, sep } from 'node:path';

const mime = {
  '.html': 'text/html; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.jpg': 'image/jpeg',
  '.webp': 'image/webp',
  '.png': 'image/png',
  '.txt': 'text/plain; charset=utf-8',
  '.xml': 'application/xml',
};

export async function readRoute(address) {
  const root = resolve('dist');
  try {
    const url = new URL(address, 'http://localhost');
    const path = decodeURIComponent(url.pathname);
    const file = resolve(root, '.' + (path.endsWith('/') ? path + 'index.html' : path));
    if (!file.startsWith(root + sep)) return { status: 403 };
    return { status: 200, contentType: mime[extname(file)] || 'application/octet-stream', body: await readFile(file) };
  } catch {
    return { status: 404 };
  }
}

export async function serve() {
  const server = createServer(async (request, response) => {
    const file = await readRoute(request.url);
    response.writeHead(file.status, { 'Content-Type': file.contentType || 'text/plain' }).end(file.body);
  });
  await new Promise((done) => server.listen(0, '127.0.0.1', done));
  return { origin: `http://127.0.0.1:${server.address().port}`, stop: () => server.close() };
}
