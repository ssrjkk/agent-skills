#!/usr/bin/env bash
# Install a reviewed Git revision into a dedicated Python environment.
set -euo pipefail

repo=https://github.com/ssrjkk/agent-skills.git
usage() {
  cat <<'HELP'
Usage: bash scripts/install.sh <full-commit-sha> [new-venv-directory]
Requires Git and Python 3.10+ with venv. Does not change an existing install
or write to any agent's skills directory. No PyPI fallback to an older SDK.
Vendor dependencies are resolved by pip; the Git pin verifies source identity,
not signatures or dependency hashes.
HELP
}

if [[ "${1:-}" == '--help' || "${1:-}" == '-h' ]]; then usage; exit 0; fi
if [[ "$#" -lt 1 || "$#" -gt 2 || ! "$1" =~ ^[0-9a-f]{40}$ ]]; then
  usage >&2
  echo 'A full lowercase Git commit SHA is required.' >&2
  exit 2
fi
revision=$1
destination=${2:-"${XDG_DATA_HOME:-$HOME/.local/share}/agent-skills/sdk-$revision"}
python=${PYTHON:-python3}
if ! command -v git >/dev/null || ! command -v "$python" >/dev/null; then
  echo 'Git and Python are required.' >&2
  exit 1
fi
"$python" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else "Python 3.10+ is required.")'
destination=$("$python" -c 'import os,sys; print(os.path.abspath(sys.argv[1]))' "$destination")
if [[ -e "$destination" || -L "$destination" ]]; then
  echo "Refusing to replace an existing install: $destination" >&2
  exit 1
fi

source_dir=$(mktemp -d "${TMPDIR:-/tmp}/agent-skills-src.XXXXXXXX")
trap 'rm -rf -- "$source_dir"' EXIT
git -C "$source_dir" init --quiet
git -C "$source_dir" fetch --quiet --no-tags --depth=1 "$repo" "$revision"
actual=$(git -C "$source_dir" rev-parse 'FETCH_HEAD^{commit}')
if [[ "$actual" != "$revision" ]]; then
  echo 'Fetched revision did not match the requested commit.' >&2
  exit 1
fi
git -C "$source_dir" checkout --quiet --detach "$actual"

mkdir -p -- "$(dirname -- "$destination")"
mkdir -- "$destination"
if ! "$python" -m venv "$destination" ||
   ! "$destination/bin/python" -m pip install --disable-pip-version-check "$source_dir" ||
   ! "$destination/bin/python" -m claude_skills.cli --help; then
  echo "Installation did not complete. The new directory was left at: $destination" >&2
  echo 'Any previous installation was left untouched. Retry with a new destination.' >&2
  exit 1
fi

printf '%s\n' "$actual" > "$destination/.agent-skills-revision"
printf '\nVerified SDK checkout: %s\nSDK environment: %s\n' "$actual" "$destination"
printf 'Use: %q install <skill> --target <agent-skills-directory>\n' "$destination/bin/agent-skills"
