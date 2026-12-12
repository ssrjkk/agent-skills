# Contribute to Agent Skills

The most useful first contribution is **one reproducible correction**: fix a
stale command, show an input that breaks an example, or make the Russian and
English instructions agree. You don't have to write a new skill.

1. Reproduce the current behavior in the [catalog](https://ssrjkk.github.io/agent-skills/)
   or [first-skill example](examples/first-skill/README.md).
2. If you report a problem, choose the [bug form](https://github.com/ssrjkk/agent-skills/issues/new?template=bug_report.yml)
   or [skill request form](https://github.com/ssrjkk/agent-skills/issues/new?template=skill_request.yml).
   Include expected vs. actual behavior, versions, and a small synthetic input.
   Remove API keys, customer data, and private prompts.
3. If you send a fix, update both languages when the behavior changes. Link the
   primary source and list the command you ran. Say explicitly what was not tested.

For changes to examples, run `python scripts/check_python_fences.py`. For
the deterministic checkout demo, run `python examples/first-skill/run.py`.
See the [full contributor guide](.github/CONTRIBUTING.md) for environment setup
and [Code of Conduct](CODE_OF_CONDUCT.md) for participation.

**По-русски:** начни с воспроизводимой ошибки или устаревшей команды. Приложи
минимальный пример без ключей и личных данных, проверь обе версии текста и
укажи, что запускалось, а что нет.
