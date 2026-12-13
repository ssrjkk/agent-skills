# Agent Skills for Node.js

This private package is built from a reviewed checkout of
[ssrjkk/agent-skills](https://github.com/ssrjkk/agent-skills). Do not substitute
a bare `npx agent-skills` or install the unrelated unscoped package from the
public npm registry.

From the repository root, using a supported Node.js release:

```text
node ./npm/bin/agent-skills.js list
node ./npm/bin/agent-skills.js install pytest --target "./reviewed skills"
node ./npm/bin/agent-skills.js install pytest --agent opencode
```

`--target` is the skills root, not the individual skill folder. The CLI puts
the skill under `<root>/<category>/<name>/`. With no flags, the root is
`~/.claude/skills`. `--agent opencode` uses OpenCode's documented global root,
[ `~/.config/opencode/skills` ](https://opencode.ai/docs/skills/#discovery).
For a custom configuration or a project skill root, pass its path explicitly.
Earlier versions copied to `~/.opencode/skills`; reinstall into the new
location and inspect any old copy manually. The installer never moves or
deletes that legacy directory.

## Build and install a local archive

```text
npm test --prefix ./npm
npm pack ./npm
npm install --offline --ignore-scripts --no-audit --no-fund --prefix "./local npm" ./agent-skills-library-4.1.1.tgz
node "./local npm/node_modules/agent-skills-library/bin/agent-skills.js" list
```

Replace the archive name if `npm pack` reports a different version. These
commands work from Bash and PowerShell; the last command addresses the local
package directly rather than resolving an executable from the registry.
Pack only from a checkout; the prepack step needs the reviewed source tree.

Checkout and archive installs copy the available English and Russian Markdown
and only exercises named in each skill's manifest. They retain user-added files
on reinstall. If a previous install was interrupted, check that no installer
is active before clearing the lock printed in the error message.

This CLI provides list and install, not the Python SDK's search, validation or
portable export. A bilingual install keeps Russian as a sidecar; to make
Russian the primary `SKILL.md`, use the Python SDK's portable export described
in the repository.
