'use strict';

// Copy indexed bilingual Markdown and explicitly listed exercise files.
const fs = require('node:fs');
const path = require('node:path');
const root = path.join(__dirname, '..');
const source = path.join(root, '..', '.claude', 'skills');
const destination = path.join(root, 'bundled-skills');
const catalog = require('../skills_catalog.json');
const allowed = new Set();
const markdown = ['SKILL.md', 'SKILL.ru.md'];
const member = /^(?:[A-Za-z0-9_-]+\/)*[A-Za-z0-9_-]+(?:\.[A-Za-z0-9_-]+)*$/;
const maxAssetBytes = 256 * 1024;
const slug = /^[a-z0-9]+(?:-[a-z0-9]+)*$/;

for (const skill of catalog.skills) {
  if (!slug.test(skill.category) || !slug.test(skill.name)) {
    throw new Error('Invalid skill path in the npm catalog');
  }
  const base = path.join(source, skill.category, skill.name);
  const manifest = path.join(base, 'examples', 'manifest.txt');
  const files = [...markdown];
  let manifestStat;
  try { manifestStat = fs.lstatSync(manifest); }
  catch (error) { if (error.code !== 'ENOENT') throw error; }
  if (manifestStat) {
    if (!manifestStat.isFile() || fs.realpathSync(manifest) !== manifest ||
        manifestStat.size > maxAssetBytes) throw new Error('Expected a regular exercise manifest');
    const members = fs.readFileSync(manifest, 'utf8').replace(/\r?\n$/, '').split(/\r?\n/);
    if (!members.length || members.length > 32 ||
        new Set(members.map(item => item.toLowerCase())).size !== members.length ||
        members.some(item => !member.test(item) || item.toLowerCase() === 'manifest.txt')) {
      throw new Error('Invalid exercise asset names');
    }
    files.push('examples/manifest.txt', ...members.map(item => 'examples/' + item));
  }
  for (const name of files) {
    const relative = path.join(skill.category, skill.name, name);
    const input = path.join(source, relative);
    if (fs.realpathSync(input) !== input || !fs.statSync(input).isFile() ||
        (!markdown.includes(name) && fs.statSync(input).size > maxAssetBytes)) {
      throw new Error(`Expected a regular skill file: ${relative}`);
    }
    allowed.add(relative);
  }
}
function checkExisting(directory, prefix = '') {
  for (const item of fs.readdirSync(directory, { withFileTypes: true })) {
    const relative = path.join(prefix, item.name);
    if (item.isDirectory()) {
      checkExisting(path.join(directory, item.name), relative);
    } else if (!item.isFile() || !allowed.has(relative)) {
      throw new Error(`Unexpected staged skill file: ${relative}. Use a clean build directory.`);
    }
  }
}
if (fs.existsSync(destination)) {
  if (fs.realpathSync(destination) !== destination) throw new Error('Unsafe staged skill directory');
  checkExisting(destination);
}
for (const relative of allowed) {
  const target = path.join(destination, relative);
  fs.mkdirSync(path.dirname(target), { recursive: true });
  fs.copyFileSync(path.join(source, relative), target);
}
