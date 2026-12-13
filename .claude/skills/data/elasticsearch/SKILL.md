---
name: elasticsearch
description: 'Define Elasticsearch mappings and verify text search plus exact filters. Includes a secure loopback lab with TLS, a scoped role, and a known result.'
category: data
tags: [elasticsearch, search, full-text, indexing, aggregations, kibana, logs]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
created: 2026-09-26
updated: 2026-12-13
author: ssrjkk
---
# Elasticsearch Search

> Build a scoped toy index and test the difference between text search and exact filters.

## Quick Start
Use Elasticsearch 9.6.0 for this isolated Linux x86-64 lab. Download and verify the archive using [Elastic's archive instructions](https://www.elastic.co/docs/deploy-manage/deploy/self-managed/install-elasticsearch-from-archive-on-linux-macos), then enter the extracted directory as a non-root user. Use a fresh copy with no existing data. Never replace a production configuration.

The commands below explicitly keep authentication and HTTPS enabled, use a lab-only certificate, and bind to loopback. They require OpenSSL and Python 3.10+. If using Docker instead, follow [Elastic's secured single-node instructions](https://www.elastic.co/docs/deploy-manage/deploy/self-managed/install-elasticsearch-docker-basic); a plain HTTP request is not equivalent.

```bash
mkdir -p config/lab-tls
openssl req -x509 -newkey rsa:2048 -nodes -days 2 -subj '/CN=127.0.0.1'   -addext 'subjectAltName=IP:127.0.0.1' -keyout config/lab-tls/key.pem -out config/lab-tls/cert.pem
chmod 600 config/lab-tls/key.pem
cat > config/elasticsearch.yml <<'YAML'
cluster.name: skill-search-lab
network.host: 127.0.0.1
http.port: 19200
discovery.type: single-node
xpack.security.enabled: true
xpack.security.autoconfiguration.enabled: false
xpack.security.http.ssl.enabled: true
xpack.security.http.ssl.key: lab-tls/key.pem
xpack.security.http.ssl.certificate: lab-tls/cert.pem
YAML
cat >> config/roles.yml <<'YAML'

skill_lab:
  indices:
    - names: [ "skill-lab-*" ]
      privileges: [ "manage", "read", "write" ]
YAML
bin/elasticsearch-users useradd skill_lab_user -r skill_lab
```

Let `elasticsearch-users` prompt for a unique, disposable password. Then run `bin/elasticsearch` in that terminal. Open a second terminal in the same extracted directory, supply the same lab password locally, and keep certificate verification enabled:

```bash
export ELASTIC_LAB_CA="$PWD/config/lab-tls/cert.pem"
read -rs ELASTIC_LAB_PASSWORD
export ELASTIC_LAB_PASSWORD
```

## When to Use
- Search analyzed human text and combine it with exact structured filters.
- Validate mappings and query behavior before tuning ingestion or running dashboards.
- Check a small deterministic query result against known input.
- Do not use this lab configuration, credentials or certificate for any shared service.

## Best Practices

### Model the data you actually search
- Use `text` with an analyzer for word matching and `keyword` for exact filters.
- Choose analyzers before indexing and test with user-representative queries. When a field type changes, plan a reindex rather than trying to rewrite it in place.
- Decide how missing fields are handled. For exercises, strict mapping helps reveal misspelled fields.
- Separate refresh behavior from data durability. A visible document is not proof of a replica or backup.

### Ingestion and evidence
- Prefer stable document IDs when replaying event updates; state your conflict and delete rules.
- Bulk responses can contain item failures even with an HTTP success code. Inspect each result before reporting completion.
- Measure p95 latency, failure rate and result quality at an explicit load before choosing shards or replicas.
- Restrict index privileges and keep TLS verification. Never put secrets in shell history or shared logs.

## Dependencies
The client example uses only Python's standard library. It expects a fresh, secured loopback Elasticsearch endpoint and a CA file trusted for that endpoint. Do not reuse the sample endpoint address or password outside this exercise.

```bash
python --version
```

## Examples
Save as `search_lab.py`. It creates a unique index scoped to the lab role, indexes two public synthetic descriptions and verifies the exact result. It does not modify existing indices.

```python
import base64
import json
import os
import ssl
from urllib.request import HTTPSHandler, HTTPRedirectHandler, ProxyHandler, Request, build_opener
from uuid import uuid4


class DirectOnly(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


index = "skill-lab-" + uuid4().hex[:10]
password = os.environ["ELASTIC_LAB_PASSWORD"]
token = base64.b64encode(f"skill_lab_user:{password}".encode()).decode()
context = ssl.create_default_context(cafile=os.environ["ELASTIC_LAB_CA"])
opener = build_opener(ProxyHandler({}), HTTPSHandler(context=context), DirectOnly())


def send(method, path, payload):
    request = Request(
        "https://127.0.0.1:19200/" + path,
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json", "Authorization": "Basic " + token},
        method=method,
    )
    with opener.open(request, timeout=10) as response:
        return json.load(response)


send("PUT", index, {
    "settings": {"number_of_shards": 1, "number_of_replicas": 0},
    "mappings": {"dynamic": "strict", "properties": {
        "description": {"type": "text"}, "category": {"type": "keyword"},
    }},
})
send("PUT", f"{index}/_doc/mint?refresh=wait_for",
     {"description": "Mint herbal tea", "category": "drink"})
send("PUT", f"{index}/_doc/cup?refresh=wait_for",
     {"description": "Cup for tea", "category": "ware"})
text_hits = send("POST", f"{index}/_search", {"query": {"match": {"description": "tea"}}})
assert {hit["_id"] for hit in text_hits["hits"]["hits"]} == {"mint", "cup"}
matches = send("POST", f"{index}/_search", {
    "query": {"bool": {"must": [{"match": {"description": "tea"}}],
                       "filter": [{"term": {"category": "drink"}}]}}
})
ids = [hit["_id"] for hit in matches["hits"]["hits"]]
assert ids == ["mint"], ids
print(ids)
```

```bash
python search_lab.py
```

The text query finds “tea” across two descriptions. The exact category filter narrows that to document `mint`. The final print shows the one matching ID. Stop the dedicated server when done; keep it separate from any existing installation.

## Step-by-Step
1. Determine which fields need analyzed text and which are exact labels.
2. Verify HTTPS, then grant only the required privileges for the lab index pattern.
3. Create an index with the explicit mapping before writing documents.
4. Use stable IDs and refresh explicitly for the small exercise.
5. Verify expected IDs and document query conditions.
6. Measure before turning a fixture into a deployment architecture.

## Validation
[Native CI](https://github.com/ssrjkk/agent-skills/actions/runs/49067367361/job/150932729756) ran both exact language examples against Elasticsearch 9.6.0. The tests confirmed a verified local certificate, required authentication, the scoped file role and the expected result.

- HTTPS certificate is verified, authentication is required, and the endpoint stays local.
- The two sample documents are searchable; query plus filter returns exactly `mint`.
- The role is scoped to lab indices; the script's generated index name does not overwrite existing data.
- This is one local query fixture, not a throughput, recall or high-availability claim.

## Troubleshooting
- Unknown CA: use the certificate for this lab; do not turn off validation.
- 401/403: check the lab-only identity, its password and the scoped role.
- No hit: inspect the analyzer, exact field, documented mapping and whether indexing has refreshed.
- [Mappings](https://www.elastic.co/docs/manage-data/data-store/mapping), [query/filter context](https://www.elastic.co/docs/reference/query-languages/query-dsl/query-filter-context), [refresh](https://www.elastic.co/docs/reference/elasticsearch/rest-apis/refresh-parameter).
