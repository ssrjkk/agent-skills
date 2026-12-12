#!/usr/bin/env node

/**
 * Post-install script - optional skill setup
 */

console.log(`
Thanks for installing agent-skills-library!

Quick start:
  npm exec --offline -- agent-skills list
  npm exec --offline -- agent-skills install <name>

Run from the project where this tarball was installed. Do not fetch
a similarly named package with a bare npm/npx command.

Or use the API:
  const skills = require('agent-skills-library');
  skills.listSkills();
  skills.searchSkills('react');

Docs: https://ssrjkk.github.io/agent-skills/
`);
