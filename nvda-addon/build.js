#!/usr/bin/env node
// Packs the A11yVR NVDA add-on: nvda-addon/addon/ becomes dist/a11yvr-<version>.nvda-addon, a zip file
// with manifest.ini at its top. Opening that file on a Windows PC with NVDA running offers to install it.
//   node nvda-addon/build.js
// Runs the add-on's tests first when Python is on this computer (python3 nvda-addon/test_addon.py).
'use strict';
const fs = require('fs');
const path = require('path');
const zlib = require('zlib');
const { spawnSync } = require('child_process');

const ROOT = path.join(__dirname, 'addon');

/** Every file under a folder, as forward-slash paths relative to it, skipping Python's caches. */
function filesIn(dir, base = '') {
  const out = [];
  for (const name of fs.readdirSync(path.join(dir, base)).sort()) {
    if (name === '__pycache__' || name.endsWith('.pyc') || name === '.DS_Store') continue;
    const rel = base ? `${base}/${name}` : name;
    if (fs.statSync(path.join(dir, rel)).isDirectory()) out.push(...filesIn(dir, rel));
    else out.push(rel);
  }
  return out;
}

/** Midnight, 1 January 1980: the earliest time a zip can hold (time 0, date 0x21). */
const DOS_1980 = 0x00210000;

/** A zip of the given files ({name, data}), deflated. */
function zip(files) {
  const local = [];
  const central = [];
  let offset = 0;
  for (const { name, data } of files) {
    const nameBuf = Buffer.from(name, 'utf8');
    const packed = zlib.deflateRawSync(data);
    const crc = zlib.crc32(data);
    const head = Buffer.alloc(30);
    head.writeUInt32LE(0x04034b50, 0);
    head.writeUInt16LE(20, 4); // version needed
    head.writeUInt16LE(0x0800, 6); // names are UTF-8
    head.writeUInt16LE(8, 8); // deflate
    head.writeUInt32LE(DOS_1980, 10); // time and date: fixed, so the same files always make the same zip
    head.writeUInt32LE(crc, 14);
    head.writeUInt32LE(packed.length, 18);
    head.writeUInt32LE(data.length, 22);
    head.writeUInt16LE(nameBuf.length, 26);
    local.push(head, nameBuf, packed);
    const entry = Buffer.alloc(46);
    entry.writeUInt32LE(0x02014b50, 0);
    entry.writeUInt16LE(20, 4);
    entry.writeUInt16LE(20, 6);
    entry.writeUInt16LE(0x0800, 8);
    entry.writeUInt16LE(8, 10);
    entry.writeUInt32LE(DOS_1980, 12);
    entry.writeUInt32LE(crc, 16);
    entry.writeUInt32LE(packed.length, 20);
    entry.writeUInt32LE(data.length, 24);
    entry.writeUInt16LE(nameBuf.length, 28);
    entry.writeUInt32LE(offset, 42);
    central.push(entry, nameBuf);
    offset += head.length + nameBuf.length + packed.length;
  }
  const dir = Buffer.concat(central);
  const end = Buffer.alloc(22);
  end.writeUInt32LE(0x06054b50, 0);
  end.writeUInt16LE(files.length, 8);
  end.writeUInt16LE(files.length, 10);
  end.writeUInt32LE(dir.length, 12);
  end.writeUInt32LE(offset, 16);
  return Buffer.concat([...local, dir, end]);
}

/** The add-on's version, from manifest.ini. */
function version(manifest) {
  const m = /^version\s*=\s*"?([^"\r\n]+?)"?\s*$/m.exec(manifest);
  if (!m) throw new Error('manifest.ini has no version');
  return m[1];
}

function main() {
  const python = ['python3', 'python', 'py'].find((p) => spawnSync(p, ['--version']).status === 0);
  if (python) {
    const t = spawnSync(python, [path.join(__dirname, 'test_addon.py')], { stdio: 'inherit' });
    if (t.status !== 0) process.exit(t.status || 1);
  } else {
    console.log('No Python here: building without running the add-on tests.');
  }
  const names = filesIn(ROOT);
  const ver = version(fs.readFileSync(path.join(ROOT, 'manifest.ini'), 'utf8'));
  const out = path.join(__dirname, 'dist', `a11yvr-${ver}.nvda-addon`);
  fs.mkdirSync(path.dirname(out), { recursive: true });
  fs.writeFileSync(out, zip(names.map((name) => ({ name, data: fs.readFileSync(path.join(ROOT, name)) }))));
  console.log(`Built ${path.relative(process.cwd(), out)}: ${names.join(', ')}`);
}

module.exports = { zip, version, filesIn };
if (require.main === module) main();
