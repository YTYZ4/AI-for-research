// The hosted and local front ends share styles, plots, icons and dependencies.
import { readFileSync, readdirSync, mkdirSync } from 'node:fs';
import { extname } from 'node:path';

const root = new URL('../', import.meta.url);
const read = (file, encoding = 'utf8') => readFileSync(new URL(file, root), encoding);
const mime = {
  '.js': 'text/javascript', '.css': 'text/css', '.html': 'text/html',
  '.woff2': 'font/woff2', '.png': 'image/png', '.ico': 'image/x-icon', '.svg': 'image/svg+xml'
};

export const dist = new URL('dist/', root);
mkdirSync(dist, { recursive: true });

export function bundle(entry = read('web/entry.mjs')) {
  const assets = {};
  function add(path, file) {
    const type = mime[extname(path === '/' ? file : path)];
    const binary = !type.startsWith('text/');
    assets[path] = [type, binary, read(file, binary ? 'base64' : 'utf8')];
  }
  for (const file of ['app.js', 'guide.js', 'study.js', 'experiments.js', 'files.js']) add('/'+file,'web/'+file);
  add('/fflate.js','node_modules/fflate/esm/browser.js');
  for (const file of ['plots.js', 'style.css', 'favicon.ico', 'modeling.svg', 'modeling-32.png', 'modeling-180.png']) {
    add('/' + file, 'static/' + file);
  }
  add('/', 'web/index.html');
  add('/marked.js', 'node_modules/marked/lib/marked.esm.js');
  add('/purify.js', 'node_modules/dompurify/dist/purify.es.mjs');
  add('/katex.js', 'node_modules/katex/dist/katex.mjs');
  add('/katex.css', 'node_modules/katex/dist/katex.min.css');
  const fonts = 'node_modules/katex/dist/fonts/';
  for (const file of readdirSync(new URL(fonts, root)).sort()) {
    if (file.endsWith('.woff2')) add('/fonts/' + file, fonts + file);
  }
  const lessons = JSON.parse(read('web/lessons.json'));
  return 'const assets=' + JSON.stringify(assets) + ';\nconst lessons=' + JSON.stringify(lessons) + ';\n' + entry;
}
