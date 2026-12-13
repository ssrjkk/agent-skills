---
name: ansible
description: "Automate infrastructure with Ansible: playbooks, roles, inventory, modules, and idempotency. Use for config management and provisioning."
category: devops
tags: [ansible, automation, playbooks, roles, inventory, idempotency]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-09-29
updated: 2026-09-29
author: ssrjkk
---
# Ansible

> Verify local convergence and understand what check mode can and cannot predict.

## Quick Start

Save the complete Python block below as `demo.py` and run it. The fixture uses only synthetic data.

```bash
python3 -I -S demo.py
```

## When to Use

- Use for repeatable configuration with an explicit inventory and desired state.
- Start with one disposable host or localhost before a fleet rollout.

## Best Practices

- Use stateful modules such as ansible.builtin.copy instead of imperative shell where possible.
- Check mode is a forecast only for supporting modules; tasks can explicitly opt out. Inspect the playbook and roles before assuming no changes.
- Use --diff only on non-sensitive files, and review privilege and host scope. Ansible Vault protects data at rest, not live logs.

## Dependencies

Python 3.11+ and its standard library; no downloads, credentials, or network.

## Examples

```python
from pathlib import Path
from tempfile import TemporaryDirectory

def converge(path: Path, desired: bytes, *, check: bool = False) -> bool:
    current = path.read_bytes() if path.exists() else None
    changed = current != desired
    if changed and not check:
        path.write_bytes(desired)
    return changed

with TemporaryDirectory() as scratch:
    local = Path(scratch) / "demo-config.txt"
    example = b"mode=demo\n"
    assert converge(local, example, check=True)
    assert not local.exists()
    assert converge(local, example)
    assert not converge(local, example)
    local.write_bytes(b"mode=drift\n")
    assert converge(local, example, check=True)
    assert local.read_bytes() == b"mode=drift\n"
    assert converge(local, example)
    assert local.read_bytes() == example
print("local desired-state convergence: PASS")
```

## Step-by-Step

1. In an empty local temp directory, save the shown play as play.yml and use explicit localhost inventory and local connection.
2. For an actual controller, pin ansible-core in a virtualenv and run the shown syntax, check, apply and repeat sequence.
3. Compare first and second recaps: changed=1 then changed=0 for this standalone copy task.
4. Before fleet rollout validate the target pattern, limit to a canary and verify application state separately.

## Validation

- The Python fixture is a local desired-state analogue and checks the no-write contract in check mode, convergence and repair after drift.
- The Ansible CLI and remote rollout are not exercised by the fixture.

## Troubleshooting

- If the second run changes files again, inspect timestamps, formatting, nondeterministic templating, and explicit changed_when reports.

## Native localhost playbook

Save as `play.yml` in a disposable directory. It writes only a demo file beside the playbook.

```yaml
- hosts: localhost
  gather_facts: false
  tasks:
    - name: Converge example configuration
      ansible.builtin.copy:
        dest: "{{ playbook_dir }}/demo-config.txt"
        content: "mode=demo\n"
        mode: "0600"
```

## Resources

- [Ansible: Validating tasks in check and diff mode](https://docs.ansible.com/projects/ansible/latest/playbook_guide/playbooks_checkmode.html)
- [Ansible: Built-in copy module](https://docs.ansible.com/projects/ansible/latest/collections/ansible/builtin/copy_module.html)

```bash
ansible-playbook -i localhost, -c local --syntax-check play.yml
ansible-playbook -i localhost, -c local --check --diff play.yml
ansible-playbook -i localhost, -c local play.yml
ansible-playbook -i localhost, -c local play.yml
```
