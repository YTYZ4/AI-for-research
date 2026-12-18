import { readFileSync, writeFileSync, mkdtempSync, copyFileSync, rmSync, renameSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { bundle, dist } from '../web/bundle.mjs';

const code = bundle();
if (/sk-[a-z0-9]{24,}|chatgpt\.site/i.test(code)) throw Error('Check deployment bundle');
const notices = ['fflate/LICENSE', 'katex/LICENSE', 'dompurify/LICENSE', 'marked/LICENSE.md'].map(file =>
  file + '\n' + readFileSync(new URL('../node_modules/' + file, import.meta.url), 'utf8')
);
const dir = mkdtempSync(join(fileURLToPath(dist), 'build-'));
try {
  writeFileSync(join(dir, 'classroom.mjs'), code);
  writeFileSync(join(dir, 'THIRD_PARTY.txt'), notices.join('\n\n'));
  for (const file of ['Dockerfile', 'server.mjs', 'README.md']) {
    copyFileSync(new URL(file, import.meta.url), join(dir, file));
  }
  execFileSync('zip', ['-q', '-X', 'server.zip', 'Dockerfile', 'server.mjs', 'classroom.mjs', 'README.md', 'THIRD_PARTY.txt'], {cwd: dir});
  renameSync(join(dir, 'server.zip'), new URL('server.zip', dist));
} finally {
  rmSync(dir, {recursive: true, force: true});
}
