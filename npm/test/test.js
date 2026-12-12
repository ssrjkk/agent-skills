'use strict';
// Smoke test: the shipped catalog must load and look sane.
const test = require('node:test');
const assert = require('node:assert');
const lib = require('..');

test('catalog loads', () => {
  const skills = lib.listSkills();
  assert.ok(Array.isArray(skills) && skills.length >= 100, `expected 100+ skills, got ${skills.length}`);
});

test('stats shape', () => {
  const st = lib.getStats();
  assert.ok(st.totalSkills >= 100);
  assert.ok(Array.isArray(st.domains) ? true : st.domains >= 1);
});

test('search finds a known skill', () => {
  assert.ok(lib.searchSkills('fastapi').length >= 1);
});

const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { spawnSync } = require('node:child_process');
const { installTree } = require('../bin/install-skill');

function fixture(t) {
  const root = fs.mkdtempSync(path.join(os.tmpdir(), 'agent-skills-test-'));
  t.after(() => fs.rmSync(root, { recursive: true, force: true }));
  const source = path.join(root, 'source');
  const target = path.join(root, 'target');
  fs.mkdirSync(source);
  fs.mkdirSync(target);
  fs.writeFileSync(path.join(source, 'SKILL.md'), 'version 2');
  fs.writeFileSync(path.join(target, 'SKILL.md'), 'version 1');
  fs.writeFileSync(path.join(target, 'notes.txt'), 'local notes');
  return { root, source, target };
}

test('reinstall stages a new version and retains user files', (t) => {
  const { root, source, target } = fixture(t);
  installTree(source, target);
  assert.equal(fs.readFileSync(path.join(target, 'SKILL.md'), 'utf8'), 'version 2');
  assert.equal(fs.readFileSync(path.join(target, 'notes.txt'), 'utf8'), 'local notes');
  assert.deepEqual(fs.readdirSync(root).sort(), ['source', 'target']);
});

test('failed promotion restores the previous version', (t) => {
  const { root, source, target } = fixture(t);
  const io = { ...fs, renameSync(from, to) {
    if (path.basename(from) === 'next') throw new Error('Simulated filesystem failure');
    fs.renameSync(from, to);
  } };
  assert.throws(() => installTree(source, target, io), /Simulated filesystem failure/);
  assert.equal(fs.readFileSync(path.join(target, 'SKILL.md'), 'utf8'), 'version 1');
  assert.deepEqual(fs.readdirSync(root).sort(), ['source', 'target']);
});

test('failed rollback retains a recoverable copy', (t) => {
  const { root, source, target } = fixture(t);
  const io = { ...fs, renameSync(from, to) {
    if (to === target) throw new Error('Simulated filesystem failure');
    fs.renameSync(from, to);
  } };
  assert.throws(() => installTree(source, target, io), /previous skill is at/);
  const work = fs.readdirSync(root).find((name) => name.startsWith('.agent-skills-'));
  assert.ok(work);
  assert.equal(fs.readFileSync(path.join(root, work, 'previous', 'SKILL.md'), 'utf8'), 'version 1');
});

test('installer rejects an unsupported agent without modifying home', (t) => {
  const { root } = fixture(t);
  const result = spawnSync(process.execPath, [path.join(__dirname, '../bin/agent-skills.js'),
    'install', 'margins', '--agent', 'unsupported'], { env: { ...process.env, HOME: root, USERPROFILE: root },
    encoding: 'utf8' });
  assert.equal(result.status, 1);
  assert.match(result.stderr, /Unknown agent/);
  assert.deepEqual(fs.readdirSync(root).sort(), ['source', 'target']);
});

test('incomplete source leaves an existing skill intact', (t) => {
  const { root, source, target } = fixture(t);
  fs.unlinkSync(path.join(source, 'SKILL.md'));
  assert.throws(() => installTree(source, target), /SKILL.md/);
  assert.equal(fs.readFileSync(path.join(target, 'SKILL.md'), 'utf8'), 'version 1');
  assert.deepEqual(fs.readdirSync(root).sort(), ['source', 'target']);
});

test('a second installer cannot take an active lock', (t) => {
  const { root, source, target } = fixture(t);
  const lock = path.join(root, '.target.install.lock');
  fs.writeFileSync(lock, 'existing session');
  assert.throws(() => installTree(source, target), { code: 'EEXIST' });
  assert.equal(fs.readFileSync(lock, 'utf8'), 'existing session');
  assert.equal(fs.readFileSync(path.join(target, 'SKILL.md'), 'utf8'), 'version 1');
});
