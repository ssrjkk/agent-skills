'use strict';

// Copy indexed bilingual Markdown and explicitly listed exercise files.
const fs = require('node:fs');
const path = require('node:path');
const root = path.join(__dirname, '..');
const source = path.join(root, '..', '.claude', 'skills');
const destination = path.join(root, 'bundled-skills');
const catalog = require('../skills_catalog.json');
const allowed = new Set();
const { listSkillFiles } = require('../bin/skill-files');
const slug = /^[a-z0-9]+(?:-[a-z0-9]+)*$/;

for (const skill of catalog.skills) {
  if (![skill.category, skill.name].every((value) => typeof value === 'string' && slug.test(value))) {
    throw new Error('Invalid skill path in the npm catalog');
  }
  const base = path.join(source, skill.category, skill.name);
  for (const file of listSkillFiles(base, { requireTranslation: skill.has_ru })) {
    allowed.add(path.join(skill.category, skill.name, file));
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
  if (path.relative(destination, fs.realpathSync(destination))) throw new Error('Unsafe staged skill directory');
  checkExisting(destination);
}
for (const relative of allowed) {
  const target = path.join(destination, relative);
  fs.mkdirSync(path.dirname(target), { recursive: true });
  fs.copyFileSync(path.join(source, relative), target);
}
