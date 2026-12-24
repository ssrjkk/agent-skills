#!/usr/bin/env node

/**
 * agent-skills CLI - Install and manage Agent Skills
 */

const fs = require('fs');
const path = require('path');
const os = require('os');
const packageVersion = require('../package.json').version;
const { installTree, directoryOrMissing } = require('./install-skill');

const CATALOG_PATH = path.join(__dirname, '..', 'skills_catalog.json');
const SKILLS_SOURCE = [
  path.join(__dirname, '..', 'bundled-skills'),
  path.join(__dirname, '..', '..', '.claude', 'skills'),
].find((directory) => fs.existsSync(directory));

function getTargetDir(agent) {
  const home = os.homedir();
  const agents = {
    'claude': path.join(home, '.claude', 'skills'),
    'opencode': path.join(home, '.config', 'opencode', 'skills'),
    'cursor': path.join(home, '.cursor', 'skills'),
    'windsurf': path.join(home, '.windsurf', 'skills'),
  };
  if (!Object.prototype.hasOwnProperty.call(agents, agent)) throw new Error('Unknown agent: ' + agent);
  return agents[agent];
}

function listSkills() {
  const catalog = JSON.parse(fs.readFileSync(CATALOG_PATH, 'utf8'));
  console.log(`\nAgent Skills Library v${packageVersion} (catalog schema v${catalog.metadata.schema_version})`);
  console.log(`${catalog.metadata.total_skills} skills across ${catalog.metadata.domains.length} domains\n`);

  const byDomain = {};
  for (const skill of catalog.skills) {
    if (!byDomain[skill.category]) byDomain[skill.category] = [];
    byDomain[skill.category].push(skill.name);
  }

  for (const domain of Object.keys(byDomain).sort()) {
    console.log(`  ${domain}:`);
    for (const name of byDomain[domain].sort()) {
      console.log(`    - ${name}`);
    }
  }
  console.log();
}

function installSkill(name, agent = 'claude', targetRoot) {
  const catalog = JSON.parse(fs.readFileSync(CATALOG_PATH, 'utf8'));
  const skill = catalog.skills.find(s => s.name === name);

  if (!skill) {
    console.error(`Error: Skill '${name}' not found`);
    process.exit(1);
  }

  if (!SKILLS_SOURCE) {
    console.error('Error: Skill files are not bundled. Rebuild from the Agent Skills repository.');
    process.exit(1);
  }
  if (![skill.category, name].every((value) => typeof value === 'string' && /^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(value))) {
    throw new Error('Invalid skill catalog path');
  }
  const source = path.join(SKILLS_SOURCE, skill.category, name);
  const root = targetRoot ? path.resolve(targetRoot) : getTargetDir(agent);
  const agentConfig = path.dirname(root);
  if (!directoryOrMissing(agentConfig, fs)) fs.mkdirSync(agentConfig, { recursive: true, mode: 0o700 });
  if (!directoryOrMissing(root, fs)) fs.mkdirSync(root, { recursive: true, mode: 0o700 });
  const domain = path.join(root, skill.category);
  if (!directoryOrMissing(domain, fs)) fs.mkdirSync(domain, { recursive: true, mode: 0o700 });
  const target = path.join(domain, name);
  installTree(source, target, fs, { requireTranslation: skill.has_ru });

  console.log(`\nInstalled '${name}' -> ${target}`);
  console.log(`Skills root: ${root}\n`);
}

function showHelp() {
  console.log(`
agent-skills - Install and manage Agent Skills

Usage:
  agent-skills --version               Show the package version
  agent-skills list                    List all available skills
  agent-skills install <name>          Install a skill (default: claude)
  agent-skills install <name> --agent <agent>  Install under the agent's user skills root
  agent-skills install <name> --target <path>  Install under a chosen skills root

Agents: claude, opencode, cursor, windsurf

Examples:
  agent-skills list
  agent-skills install react-19
  agent-skills install docker --agent opencode
  agent-skills install docker --target ./reviewed-skills
`);
}

// CLI
const args = process.argv.slice(2);
const command = args[0];

if (!command || command === 'help' || command === '--help') {
  showHelp();
} else if (command === '--version') {
  console.log(packageVersion);
} else if (command === 'list') {
  listSkills();
} else if (command === 'install') {
  const name = args[1];
  if (!name) {
    console.error('Error: Skill name required');
    process.exit(1);
  }

  let agent = 'claude';
  let targetRoot;
  if (args.length !== 2) {
    const [flag, value] = args.slice(2);
    if (args.length !== 4 || !value || value.startsWith('--') || !['--agent', '--target'].includes(flag)) {
      console.error('Error: expected one --agent <agent> or --target <skills directory>');
      process.exit(1);
    }
    if (flag === '--agent') agent = value;
    else targetRoot = value;
  }

  try {
    installSkill(name, agent, targetRoot);
  } catch (error) {
    console.error(`Error: ${error.message}`);
    process.exitCode = 1;
  }
} else {
  console.error(`Unknown command: ${command}`);
  showHelp();
  process.exit(1);
}
