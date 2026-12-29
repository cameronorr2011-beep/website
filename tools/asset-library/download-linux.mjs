#!/usr/bin/env node
// Linux/Node port of download.ps1: downloads one manifest tier with size + MD5 checks.
// Usage: node tools/asset-library/download-linux.mjs --tier 3 --dest .assets [--only hdri,sfx]
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf('--' + k); return i >= 0 ? args[i + 1] : d; };
const tier = Number(opt('tier', '3'));
const dest = path.resolve(opt('dest', '.assets'));
const only = (opt('only', '') || '').split(',').filter(Boolean);
const manifest = JSON.parse(fs.readFileSync(opt('manifest', path.join(here, 'manifest.json')), 'utf8'));
const selected = manifest.files.filter(f => (f.level === 0 || f.level === tier) && (!only.length || only.includes(f.category)));
const total = selected.reduce((a, f) => a + f.size, 0);
console.log(`tier ${tier} (${manifest.levels[tier].name}) -> ${dest}: ${selected.length} files, ${(total / 1e9).toFixed(2)} GB`);

const md5 = f => crypto.createHash('md5').update(fs.readFileSync(f)).digest('hex');
const good = (item, file) => fs.existsSync(file) && fs.statSync(file).size === item.size && (!item.md5 || md5(file) === item.md5.toLowerCase());

function fetchTo(url, part, expected) {
  return new Promise((resolve, reject) => {
    const done = (code) => code === 0 ? resolve() : reject(new Error('curl exit ' + code));
    const start = fs.existsSync(part) ? fs.statSync(part).size : 0;
    const a = ['-sSL', '--fail', '--retry', '4', '--retry-delay', '3', '-C', start > 0 && start < expected ? String(start) : '-', '-o', part, url];
    if (!fs.existsSync(part)) a.splice(1, 0); // curl -o creates; resume with -C -
    const p = spawnSync('curl', a, { stdio: 'inherit' });
    done(p.status ?? 1);
  });
}

const records = [];
let errors = 0;
for (let i = 0; i < selected.length; i++) {
  const f = selected[i];
  const final = path.join(dest, f.path);
  fs.mkdirSync(path.dirname(final), { recursive: true });
  try {
    if (!good(f, final)) {
      fs.rmSync(final, { force: true });
      const part = final + '.part';
      await fetchTo(f.url, part, f.size);
      if (fs.statSync(part).size !== f.size) throw new Error(`size ${fs.statSync(part).size} != ${f.size}`);
      if (f.md5 && md5(part) !== f.md5.toLowerCase()) throw new Error('md5 mismatch');
      fs.renameSync(part, final);
    }
    if (f.extract) {
      const dir = final.replace(/\.zip$/i, '');
      if (!fs.existsSync(path.join(dir, '.extracted'))) {
        fs.rmSync(dir, { recursive: true, force: true });
        fs.mkdirSync(dir, { recursive: true });
        const p = spawnSync('unzip', ['-q', '-o', final, '-d', dir], { stdio: 'inherit' });
        if (p.status !== 0) throw new Error('unzip failed');
        fs.writeFileSync(path.join(dir, '.extracted'), new Date().toISOString());
      }
    }
    records.push({ ...f, status: 'ok' });
    if ((i + 1) % 20 === 0 || i === selected.length - 1) console.log(`[${i + 1}/${selected.length}] ok ${f.path}`);
  } catch (e) {
    errors++;
    console.error(`FAILED ${f.path}: ${e.message}`);
  }
}
const landed = { library: 'Cameron free asset library', tier, tierName: manifest.levels[tier].name, completedAt: new Date().toISOString(), totalBytes: records.reduce((a, r) => a + r.size, 0), files: records };
fs.writeFileSync(path.join(dest, '_download-manifest.json'), JSON.stringify(landed, null, 1));
const credits = ['Cameron free asset library - licenses and credits', '', ...records.filter(r => r.source === 'incompetech').map(r => r.attribution)];
fs.writeFileSync(path.join(dest, 'LICENSES.txt'), credits.join('\n') + '\n');
console.log(`Done. ok ${records.length}, failed ${errors}`);
process.exit(errors ? 1 : 0);
