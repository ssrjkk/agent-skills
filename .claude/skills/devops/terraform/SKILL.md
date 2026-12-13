---
name: terraform
description: "Provision infrastructure as code with Terraform: resources, modules, state, workspaces, and remote backends. Use for cloud resource management."
category: devops
tags: [terraform, iac, infrastructure, cloud, modules, state, aws]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.0.0
created: 2026-09-26
updated: 2026-09-28
author: ssrjkk
---
# Terraform

> Practice configuration checks without touching cloud infrastructure or production state.

## Quick Start

Save the complete Python block below as `demo.py` and run it. The fixture uses only synthetic data.

```bash
python3 -I -S demo.py
```

## When to Use

- Use for declarative resources with a safe state boundary, review and recovery process.
- For local practice use terraform_data from the builtin provider rather than a cloud resource.

## Best Practices

- Pin Terraform and provider versions; review the provider lock file. A backend-free init does not guarantee offline operation for external modules or providers.
- Treat state and saved plans as sensitive. Use separate access, locking and storage for environments; never commit state.
- Prefer module tests and a reviewed plan before apply. A no-op plan is not a security or availability audit.

## Dependencies

Python 3.11+ and its standard library; no downloads, credentials, or network.

## Examples

```python
def valid_replicas(value: object) -> bool:
    return type(value) is int and 1 <= value <= 3

assert all(valid_replicas(n) for n in (1, 2, 3))
assert not any(valid_replicas(n) for n in (0, 4, True, 2.5))

def desired_local_resource(replicas: int) -> dict[str, int]:
    if not valid_replicas(replicas):
        raise ValueError("replicas must be an integer from 1 to 3")
    return {"replicas": replicas}

assert desired_local_resource(2) == {"replicas": 2}
for invalid in (0, 4):
    try:
        desired_local_resource(invalid)
    except ValueError:
        pass
    else:
        raise AssertionError("out-of-bounds replicas")
print("local Terraform input precheck: PASS")
```

## Step-by-Step

1. For the native sandbox below use Terraform 1.6 or newer, and an empty disposable directory with no cloud credentials.
2. Save main.tf and main.tftest.hcl, then run format check, backend-free init, validate and test.
3. The test runs command=plan with no cloud provider. Keep production state and real terraform apply/destroy out of this rehearsal.
4. For real production promotion compare the scoped plan and apply the exact reviewed artifact only in a protected environment.

## Validation

- The local Python fixture documents inclusive input boundaries used by the module. The native commands are separate and should be run with a pinned Terraform binary.

## Troubleshooting

- When validation passes but planning fails, verify actual inputs, provider capabilities and state access. Run lock-aware, protected checks before blaming syntax.

## Native main.tf

Create this file in your disposable directory.

```hcl
terraform {
  required_version = ">= 1.6.0"
}

variable "replicas" {
  type    = number
  default = 2

  validation {
    condition     = var.replicas >= 1 && var.replicas <= 3 && floor(var.replicas) == var.replicas
    error_message = "replicas must be an integer from 1 to 3."
  }
}

resource "terraform_data" "local" {
  input = var.replicas
}
```

## Native main.tftest.hcl

Save this test beside main.tf.

```hcl
run "check_input" {
  command = plan

  assert {
    condition     = terraform_data.local.input == 2
    error_message = "the expected local input is 2."
  }
}

run "reject_invalid_input" {
  command = plan

  variables {
    replicas = 0
  }

  expect_failures = [var.replicas]
}
```

## Native test commands

Run inside this disposable directory.

```bash
terraform fmt -check
terraform init -backend=false -input=false
terraform validate
terraform test
```

## Resources

- [HashiCorp: Terraform tests](https://developer.hashicorp.com/terraform/language/tests)
- [HashiCorp: terraform_data](https://developer.hashicorp.com/terraform/language/resources/terraform-data)
- [HashiCorp: Validate](https://developer.hashicorp.com/terraform/cli/commands/validate)
