'use strict';

const fs = require('fs');
const path = require('path');
const { listSkillFiles } = require('./skill-files');

function directoryOrMissing(file, io) {
  try {
    const info = io.lstatSync(file);
    if (!info.isDirectory() || info.isSymbolicLink()) {
      throw new Error('Expected a real directory: ' + file);
    }
    return true;
  } catch (error) {
    if (error.code === 'ENOENT') return false;
    throw error;
  }
}

function copyTree(source, target, io) {
  if (!directoryOrMissing(source, io)) throw new Error('Missing skill directory: ' + source);
  if (!directoryOrMissing(target, io)) io.mkdirSync(target, { mode: 0o700 });
  for (const entry of io.readdirSync(source, { withFileTypes: true })) {
    const from = path.join(source, entry.name);
    const to = path.join(target, entry.name);
    if (entry.isDirectory()) copyTree(from, to, io);
    else if (entry.isFile()) io.copyFileSync(from, to);
    else throw new Error('Unsupported file type in skill: ' + entry.name);
  }
}

// Stage beside the destination so that the final move uses the same filesystem.
function installTree(source, target, io = fs, options = {}) {
  const parent = path.dirname(target);
  const lock = path.join(parent, '.' + path.basename(target) + '.install.lock');
  let handle;
  try {
    handle = io.openSync(lock, 'wx', 0o600);
  } catch (error) {
    if (error.code === 'EEXIST') {
      const busy = new Error(
        'Installation is busy or was interrupted. Check for an active install before removing ' + lock,
        { cause: error },
      );
      busy.code = error.code;
      throw busy;
    }
    throw error;
  }
  let staging;
  let preserveBackup = false;
  try {
    if (!directoryOrMissing(source, io)) throw new Error('Missing SKILL.md directory: ' + source);
    const files = listSkillFiles(source, options, io);
    const existing = directoryOrMissing(target, io);
    staging = io.mkdtempSync(path.join(parent, '.agent-skills-'));
    const next = path.join(staging, 'next');
    const backup = path.join(staging, 'previous');
    // Keep user-added files when reinstalling. Only packaged files are overlaid.
    if (existing) copyTree(target, next, io);
    for (const file of files) {
      const staged = path.join(next, file);
      io.mkdirSync(path.dirname(staged), { recursive: true, mode: 0o700 });
      io.copyFileSync(path.join(source, file), staged);
    }
    if (!io.statSync(path.join(next, 'SKILL.md')).isFile()) throw new Error('Missing SKILL.md in staged skill');
    if (existing) io.renameSync(target, backup);
    try {
      io.renameSync(next, target);
    } catch (error) {
      if (existing) {
        try {
          io.renameSync(backup, target);
        } catch (_) {
          preserveBackup = true;
          throw new Error('Install failed and rollback failed. The previous skill is at ' + backup, { cause: error });
        }
      }
      throw error;
    }
  } finally {
    try {
      if (staging && !preserveBackup) io.rmSync(staging, { recursive: true, force: true });
    } finally {
      io.closeSync(handle);
      io.unlinkSync(lock);
    }
  }
}

module.exports = { installTree, directoryOrMissing };
