const fs = require('fs');
const path = require('path');
const root = path.resolve(__dirname, '..');
let count = 0;
const missing = new Set();
function walk(dir) {
  return fs.readdirSync(dir, { withFileTypes: true }).flatMap(entry => {
    const file = path.join(dir, entry.name);
    return entry.isDirectory() ? walk(file) : [file];
  });
}
const files = ['index.html', ...walk(path.join(root, 'pages')), ...walk(path.join(root, 'vendor/framer')), ...walk(path.join(root, 'scripts')), ...walk(path.join(root, 'styles'))];
for (const file of files) {
  const source = fs.readFileSync(file, 'utf8');
  for (const match of source.matchAll(/(?:["'`(])((?:\/assets\/|\/vendor\/|\/styles\/|\/scripts\/)[^\s"'`<>),\\]+)/g)) {
    const local = match[1].split('?')[0];
    if (!fs.existsSync(path.join(root, local))) missing.add(local);
    count++;
  }
  if (file.endsWith('.mjs')) {
    for (const match of source.matchAll(/["'`](\.\/[^"'`]+\.mjs)(?:\?[^"'`]*)?["'`]/g)) {
      if (!fs.existsSync(path.resolve(path.dirname(file), match[1]))) missing.add(match[1]);
      count++;
    }
  }
}
if (missing.size) {
  console.error('Missing local resources:', [...missing].join('\n'));
  process.exitCode = 1;
} else console.log(`Checked ${count} resource references across ${files.length} files; all exist.`);
