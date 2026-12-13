'use strict';

const fs = require('node:fs');
const path = require('node:path');

const manifestPath = path.join('examples', 'manifest.txt');
const member = /^(?:[A-Za-z0-9_-]+\/)*[A-Za-z0-9_-]+(?:\.[A-Za-z0-9_-]+)*$/;
const maxAssetBytes = 256 * 1024;

function fileOrMissing(file, io) {
  try {
    return io.lstatSync(file);
  } catch (error) {
    if (error.code === 'ENOENT') return null;
    throw error;
  }
}

function regular(file, stat, io, maxSize = Infinity) {
  if (!stat || !stat.isFile() || path.relative(file, io.realpathSync(file)) || stat.size > maxSize) {
    throw new Error('Expected a regular skill file: ' + file);
  }
}

// Use one policy for checkout installs and the npm distribution archive.
function listSkillFiles(base, { requireTranslation = false } = {}, io = fs) {
  const primary = path.join(base, 'SKILL.md');
  regular(primary, fileOrMissing(primary, io), io);
  const files = ['SKILL.md'];
  const translation = path.join(base, 'SKILL.ru.md');
  const translationStat = fileOrMissing(translation, io);
  if (requireTranslation || translationStat) {
    regular(translation, translationStat, io);
    files.push('SKILL.ru.md');
  }
  const manifest = path.join(base, manifestPath);
  const manifestStat = fileOrMissing(manifest, io);
  if (!manifestStat) return files;
  regular(manifest, manifestStat, io, maxAssetBytes);
  const names = io.readFileSync(manifest, 'utf8').replace(/\r?\n$/, '').split(/\r?\n/);
  if (names.length > 32 || new Set(names.map((name) => name.toLowerCase())).size !== names.length ||
      names.some((name) => !member.test(name) || name.toLowerCase() === 'manifest.txt')) {
    throw new Error('Invalid exercise asset names: ' + manifest);
  }
  files.push(manifestPath);
  for (const name of names) {
    const relative = path.join('examples', ...name.split('/'));
    const file = path.join(base, relative);
    regular(file, fileOrMissing(file, io), io, maxAssetBytes);
    files.push(relative);
  }
  return files;
}

module.exports = { listSkillFiles };
