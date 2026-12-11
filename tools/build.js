const fs = require('fs');
const path = require('path');
const root = path.resolve(__dirname, '..');
const out = path.join(root, 'dist');
fs.mkdirSync(out, { recursive: true });
for (const name of ['index.html', 'assets', 'vendor', 'styles', 'scripts', 'pages']) {
  fs.cpSync(path.join(root, name), path.join(out, name), { recursive: true });
}
// Directory-index copies support conventional static hosting as well as server.js.
function copyPages(dir, prefix = '') {
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const source = path.join(dir, entry.name);
    const relative = path.join(prefix, entry.name);
    if (entry.isDirectory()) copyPages(source, relative);
    else if (entry.name.endsWith('.html')) {
      const destination = path.join(out, relative.slice(0, -5), 'index.html');
      fs.mkdirSync(path.dirname(destination), { recursive: true });
      fs.copyFileSync(source, destination);
    }
  }
}
copyPages(path.join(root, 'pages'));
console.log('Built Stridz Mobility in dist/ (all routes, fonts, images and effects).');
