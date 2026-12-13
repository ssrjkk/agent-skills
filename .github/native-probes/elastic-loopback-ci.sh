#!/usr/bin/env bash
# Disposable, non-root Elasticsearch 9.6.0 check for a dedicated Ubuntu x86_64 runner.
# Invoke from a checkout containing the published native test.
set +x
set -Eeuo pipefail
umask 077

stage=preflight
scratch=
pid=
server_log=
die() {
    printf 'elasticsearch-ci [%s]: %s\n' "$stage" "$1" >&2
    if [[ -n "$server_log" && -r "$server_log" ]]; then tail -n 35 -- "$server_log" >&2; fi
    exit 1
}
cleanup() {
    local result=$?
    trap - EXIT
    set +e
    if [[ -n "$pid" ]]; then
        kill -TERM -- "-$pid" 2>/dev/null || true
        for _ in {1..20}; do
            kill -0 -- "-$pid" 2>/dev/null || break
            sleep 0.5
        done
        kill -KILL -- "-$pid" 2>/dev/null || true
        wait "$pid" 2>/dev/null || true
    fi
    if [[ -n "$scratch" ]]; then rm -rf -- "$scratch"; fi
    exit "$result"
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
trap 'die "unexpected command failure (line $LINENO)"' ERR

[[ $EUID -ne 0 ]] || die 'Elasticsearch must run as a non-root user'
[[ "$(uname -s)/$(uname -m)" == Linux/x86_64 ]] || die 'requires a Linux x86_64 runner'
# Check for host prerequisites without reading or changing any system tuning values.
[[ -r /proc/self/coredump_filter && -w /proc/self/coredump_filter ]] ||
    die 'host has no writable per-process coredump_filter; use a standard Ubuntu runner'
for tool in curl openssl python3 realpath setsid sha512sum tar timeout; do
    command -v "$tool" >/dev/null || die "missing command: $tool"
done
repo=$(realpath -- "${1:-.}")
[[ -r "$repo/scripts/run-elasticsearch-skill-native.sh" ]] ||
    die 'checkout lacks the published Elasticsearch runner'
[[ -r "$repo/tests/test_spark_search_skill_examples.py" ]] ||
    die 'checkout lacks the published native test'
python3 - <<'PY' || die 'loopback port 19200 is already in use'
import socket
with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
    sock.bind(("127.0.0.1", 19200))
PY

scratch=$(mktemp -d "${RUNNER_TEMP:-${TMPDIR:-/tmp}}/elastic-skill.XXXXXXXX")
scratch=$(realpath -- "$scratch")
cd -- "$scratch"

stage=archive-download
archive=elasticsearch-9.6.0-linux-x86_64.tar.gz
base=https://artifacts.elastic.co/downloads/elasticsearch
curl --fail --silent --show-error --location --proto '=https' --proto-redir '=https' \
    --connect-timeout 15 --max-time 180 --retry 1 --retry-max-time 180 \
    --output "$archive" "$base/$archive" || die 'official archive download failed'

stage=archive-sha512
# Pinned from Elastic's official companion SHA512 manifest for this exact file.
sha=7a8f2dc3e808ec3846da9cec21a5ddcba8cbac570d5180e35efe1dc990eef2399be25edebb21362524ad40b0cf8fdc7a956dffe95c99901dd15f4df1a54e255e
printf '%s  %s\n' "$sha" "$archive" | sha512sum --check --strict ||
    die 'archive SHA512 does not match the official pinned digest'

stage=archive-extract
tar --extract --gzip --file "$archive" --no-same-owner
rm -- "$archive"
es="$scratch/elasticsearch-9.6.0"
[[ -x "$es/bin/elasticsearch" && -x "$es/jdk/bin/java" ]] ||
    die 'expected Elasticsearch runtime or bundled JDK missing'

stage=test-dependencies
python3 -m venv "$scratch/venv"
"$scratch/venv/bin/python" -m pip --disable-pip-version-check --no-cache-dir \
    --timeout 15 --retries 1 install 'pytest==9.2.0' || die 'pytest install failed'

stage=tls-and-role
export ES_JAVA_HOME="$es/jdk" ES_PATH_CONF="$es/config" ES_TMPDIR="$scratch/java-tmp"
unset ES_JAVA_OPTS
mkdir -p -- "$ES_TMPDIR" "$ES_PATH_CONF/lab-tls" "$ES_PATH_CONF/jvm.options.d"
printf '%s\n' '-Xms1g' '-Xmx1g' > "$ES_PATH_CONF/jvm.options.d/skill-ci.options"
openssl req -x509 -newkey rsa:2048 -nodes -days 2 -subj '/CN=127.0.0.1' \
    -addext 'subjectAltName=IP:127.0.0.1' \
    -keyout "$ES_PATH_CONF/lab-tls/key.pem" -out "$ES_PATH_CONF/lab-tls/cert.pem" \
    > "$scratch/tls-setup.log" 2>&1 || die 'loopback certificate generation failed'
chmod 600 -- "$ES_PATH_CONF/lab-tls/key.pem"
cat > "$ES_PATH_CONF/elasticsearch.yml" <<'YAML'
cluster.name: elastic-skill-native-ci
network.host: 127.0.0.1
http.port: 19200
discovery.type: single-node
xpack.security.enabled: true
xpack.security.autoconfiguration.enabled: false
xpack.security.http.ssl.enabled: true
xpack.security.http.ssl.key: lab-tls/key.pem
xpack.security.http.ssl.certificate: lab-tls/cert.pem
YAML
cat > "$ES_PATH_CONF/roles.yml" <<'YAML'
skill_lab:
  indices:
    - names: ["skill-lab-*"]
      privileges: ["manage", "read", "write"]
YAML

stage=disposable-file-realm
# The harness requires this username; each isolated cluster receives a fresh password.
lab_password=$(openssl rand -hex 32)
# Supply the two CLI prompts via stdin rather than putting the secret in argv.
printf '%s\n%s\n' "$lab_password" "$lab_password" |
    timeout 45s "$es/bin/elasticsearch-users" useradd skill_lab_user -r skill_lab \
    > "$scratch/user-setup.log" 2>&1 || die 'file-realm user creation failed'
unset ELASTIC_LAB_PASSWORD
export ELASTIC_LAB_CA="$ES_PATH_CONF/lab-tls/cert.pem"

stage=server-start
server_log="$scratch/elasticsearch.log"
setsid "$es/bin/elasticsearch" > "$server_log" 2>&1 &
pid=$!

stage=readiness-verified-tls-and-401
ready=0
deadline=$((SECONDS + 100))
while (( SECONDS < deadline )); do
    kill -0 "$pid" 2>/dev/null || die 'Elasticsearch exited before readiness'
    code=$(curl --silent --noproxy '*' --cacert "$ELASTIC_LAB_CA" --connect-timeout 2 \
        --max-time 3 --output /dev/null --write-out '%{http_code}' \
        'https://127.0.0.1:19200/_security/_authenticate') || code=000
    case "$code" in
        401) ready=1; break ;;
        200|301|302|307|308) die "unexpected anonymous HTTPS status $code" ;;
    esac
    sleep 1
done
[[ $ready -eq 1 ]] || die 'timed out waiting for a TLS-verified HTTP 401 on loopback'

stage=published-en-ru-health-and-query
export PYTHON="$scratch/venv/bin/python" PYTHONDONTWRITEBYTECODE=1
export PYTEST_ADDOPTS="-p no:cacheprovider --basetemp=$scratch/pytest"
ELASTIC_LAB_PASSWORD="$lab_password" timeout --kill-after=5s 150s \
    bash "$repo/scripts/run-elasticsearch-skill-native.sh" ||
    die 'published bilingual native tests failed or timed out'

printf 'elasticsearch-ci: published EN/RU native tests passed on secured loopback\n'
