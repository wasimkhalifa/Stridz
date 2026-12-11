// Dependency-free local development and preview server.
const http = require('http');
const fs = require('fs');
const path = require('path');
const root = path.resolve(__dirname, process.argv.includes('--dist') ? 'dist' : '.');
const portIndex = process.argv.indexOf('--port');
const port = Number(portIndex >= 0 ? process.argv[portIndex + 1] : process.env.PORT || 5174);
const types = {
  '.html': 'text/html; charset=utf-8', '.css': 'text/css; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8', '.mjs': 'text/javascript; charset=utf-8',
  '.json': 'application/json', '.webp': 'image/webp', '.avif': 'image/avif',
  '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.png': 'image/png', '.svg': 'image/svg+xml',
  '.woff2': 'font/woff2', '.woff': 'font/woff', '.mp4': 'video/mp4', '.ico': 'image/x-icon',
  '.pdf': 'application/pdf',
};
http.createServer(async (request, response) => {
  const url = new URL(request.url, 'http://localhost');
  const headers = {
    'X-Content-Type-Options': 'nosniff',
    'Referrer-Policy': 'strict-origin-when-cross-origin',
    // Enquiry data stays in the browser during this local preview.
    'Content-Security-Policy': "default-src 'self'; script-src 'self' 'unsafe-inline' 'unsafe-eval'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob: https://*.tile.openstreetmap.org; font-src 'self' data:; media-src 'self' blob:; connect-src 'self'; worker-src 'self' blob:; frame-src 'self'; form-action 'self'; base-uri 'self'",
  };
  if (url.pathname.startsWith('/api/')) {
    response.writeHead(404, { ...headers, 'Content-Type': 'application/json' });
    response.end(JSON.stringify({ error: 'Enquiry delivery is not connected in this local preview.' }));
    return;
  }
  let pathname;
  try { pathname = decodeURIComponent(url.pathname).replace(/\/+$/, '') || '/'; }
  catch { response.writeHead(400, headers); response.end('Invalid path'); return; }
  let file = pathname === '/' ? path.join(root, 'index.html')
    : path.extname(pathname) ? path.join(root, pathname)
    : path.join(root, 'pages', pathname + '.html');
  if (!file.startsWith(root + path.sep) || /(?:^|\/)\./.test(pathname)) {
    response.writeHead(403, headers); response.end('Forbidden'); return;
  }
  let status = pathname === '/404' ? 404 : 200;
  if (!fs.existsSync(file) || fs.statSync(file).isDirectory()) {
    status = 404;
    file = path.join(root, 'pages', '404.html');
  }
  if (!fs.existsSync(file)) { response.writeHead(404, headers); response.end('Not found'); return; }
  response.writeHead(status, {
    ...headers, 'Content-Type': types[path.extname(file)] || 'application/octet-stream',
    'Cache-Control': ['.html', '.mjs', '.js', '.css'].includes(path.extname(file)) ? 'no-cache' : 'public, max-age=3600',
  });
  if (request.method === 'HEAD') response.end();
  else fs.createReadStream(file).pipe(response);
}).listen(port, '127.0.0.1', () => console.log(`Stridz Mobility is ready at http://localhost:${port}`));
