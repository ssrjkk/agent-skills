#!/usr/bin/env bash
# Start the dedicated loopback fixture manually using the skill instructions.
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
: "${ELASTIC_LAB_CA:?Set the disposable lab CA certificate path (absolute)}"
: "${ELASTIC_LAB_PASSWORD:?Set the disposable file-realm password}"
[[ "$ELASTIC_LAB_CA" = /* && -r "$ELASTIC_LAB_CA" ]] || {
    echo "ELASTIC_LAB_CA must be an absolute path to a readable lab certificate" >&2
    exit 2
}
export ELASTIC_SKILL_NATIVE=1
exec "${PYTHON:-python3}" -m pytest -q tests/test_spark_search_skill_examples.py -k elasticsearch_native
