---
name: claude-code-commands
description: "Use verified Claude Code shell flags, session commands, and an explicitly invoked read-only skill."
category: engineering
tags: [claude-code, claude, commands, agent, cli, workflow, skills]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
created: 2026-09-25
updated: 2026-12-13
author: ssrjkk
---

# Claude Code Commands

> Separate a local CLI smoke check from model-backed work.

## Quick Start
Use an existing supported installation or install the pinned CLI in a disposable directory. These two checks do not need login.

```bash
mkdir claude-cli-lab
cd claude-cli-lab
npm install --save-exact @anthropic-ai/claude-code@2.1.346
./node_modules/.bin/claude --version
./node_modules/.bin/claude --help
```

## When to Use
- When learning the interactive session and what belongs in the shell.
- When adding a small project-specific instruction that a person invokes explicitly.

## Best Practices
- `/init` creates a starter `CLAUDE.md`, not `AGENTS.md`. Review it as code. Reference a real file with `@relative/path`; use `/context` for usage, `/compact` for summarization, and `/clear` for a separate thread of work.
- Use `/diff` or Git to see edits, not `/status` as an edit audit. Check what your version offers via `/help`.
- Treat hooks as executable commands, and MCP as additional access: inspect configuration before enabling and keep permissions narrow.

## Dependencies
CLI 2.1.346 is the lab baseline. Interactive and print-mode model requests require the user's own supported account or provider configuration.

## Examples
For an authorized session, save this file in an existing project's `.claude/skills/docs-check/SKILL.md`. This template is no-write by instruction, not a sandbox. Use plan mode and enforce permissions separately.

`.claude/skills/docs-check/SKILL.md`

```markdown
---
name: docs-check
description: Review one documentation file for inaccurate setup instructions.
disable-model-invocation: true
---

Read the documentation file specified by $ARGUMENTS and cite any mismatch as
file:line, expected result, and evidence. Return "No verified mismatch" when
evidence is insufficient. Do not edit files or run the documented commands.
```

## Step-by-Step
1. Run the offline flag check.
2. In a project where you already have authorized access, start a session and open `/help`.
3. Run `/docs-check` against one real file, check the cited lines and verify the working tree did not change.

```text
/help
/docs-check README.md
/diff
```

## Validation
Expect the installed version and usage line. Session commands come from the official reference; the local smoke check does not authenticate or execute the skill with a model.

## Troubleshooting
If a command isn't found, distinguish shell syntax from session commands. Check the current CLI version and `/help` before copying examples for other agents.

[CLI reference](https://code.claude.com/docs/en/cli-reference) · [Commands](https://code.claude.com/docs/en/commands) · [Skills](https://code.claude.com/docs/en/skills) · [Permissions](https://code.claude.com/docs/en/permissions)
