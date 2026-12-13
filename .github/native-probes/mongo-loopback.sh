#!/usr/bin/env bash
set -euo pipefail
repo=$(realpath "${1:-.}")
scratch=$(mktemp -d)
pid=
cleanup() {
  if [[ -n "$pid" ]]; then kill "$pid" 2>/dev/null || true; wait "$pid" || true; fi
  rm -rf "$scratch"
}
trap cleanup EXIT
[[ -r /sys/devices/system/cpu/possible ]] || {
  echo 'MongoDB 8.0 TCMalloc cannot read CPU topology on this host' >&2
  exit 1
}
# Refuse any existing service: the exact published fixture uses this fixed port.
python3 - <<'PY'
import socket
with socket.socket() as sock:
    sock.bind(("127.0.0.1", 27017))
PY
base=https://repo.mongodb.org/apt/ubuntu
path=dists/noble/mongodb-org/8.0/multiverse/binary-amd64/mongodb-org-server_8.0.40_amd64.deb
cd "$scratch"
curl --fail --silent --show-error --location --proto '=https' --proto-redir '=https' --max-time 120 "$base/$path" -o server.deb
echo '8a4520b77d85150f7cd9ef6142ff953a33720300c6104735760994813a16a057  server.deb' | sha256sum --check
dpkg-deb --extract server.deb mongo
mongo/usr/bin/mongod --version
python3 -m venv env
env/bin/python -m pip --disable-pip-version-check install 'pymongo==4.20.3' 'dnspython==2.8.0'
mkdir data
mongo/usr/bin/mongod --bind_ip 127.0.0.1 --port 27017 --dbpath "$scratch/data" >mongo.log 2>&1 &
pid=$!
for _ in {1..50}; do
  if ! kill -0 "$pid" 2>/dev/null; then cat mongo.log; exit 1; fi
  if env/bin/python - <<'PY'
from pymongo import MongoClient
from pymongo.errors import PyMongoError
try:
    with MongoClient("mongodb://127.0.0.1:27017", serverSelectionTimeoutMS=200) as client:
        assert client.admin.command("buildInfo")["version"] == "8.0.40"
except PyMongoError:
    raise SystemExit(1)
PY
  then
    result=$(env/bin/python "$repo/.claude/skills/database/mongodb/examples/orders.py")
    printf '%s\n' "$result"
    [[ "$result" == "[('b', 700), ('a', 250)]" ]]
    exit
  fi
  sleep 0.2
done
cat mongo.log >&2
exit 1
