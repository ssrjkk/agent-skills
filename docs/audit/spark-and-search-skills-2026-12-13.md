# Spark and Elasticsearch skill checks

Reviewed December 13, 2026 UTC, English and Russian. The levels of
evidence differ: Spark ran as published; the Elasticsearch server did not
start in this environment.

## Spark: real local job

The old start installed a package and opened a shell without a declared
JDK or verifiable result. The revised example uses PySpark 4.3.0, Java
21 and Python 3.12 in local mode. Both localized examples ran as written:
independent payment and shipment tables are aggregated before joining, and
the results are `[('A', 150, 2), ('B', 0, 0)]`. Both printed a formatted
physical plan. This is an actual Spark batch run and not a benchmark or a
test of distributed or streaming operation.
[PySpark installation](https://spark.apache.org/docs/latest/api/python/getting_started/install.html)
and [Spark SQL tuning](https://spark.apache.org/docs/latest/sql-performance-tuning.html).

## Elasticsearch: secure instructions and client fixture, engine pending

The old quick start used a plain HTTP health probe against an Elasticsearch
image with security enabled, and did not limit exposure to loopback.
The replacement uses Elasticsearch 9.6.0, verified TLS on 127.0.0.1,
a file-realm identity scoped to the generated lab index prefix, and a
text query followed by an exact category filter. The English and Russian
client blocks were replayed through a real local HTTPS transport against
a controlled fixture. It verified authenticated requests, strict mapping,
stable IDs, refresh request parameters, and the exact query structure.
A mocked response is not evidence of Elasticsearch/Lucene matching.

The official archive's SHA-512 matched. The server rejected startup
before serving HTTP because the runner does not provide
`/proc/self/coredump_filter`. No engine checks, performance claims, or
authorization claims about a running Elasticsearch cluster are presented
as verified. The material stays pending in the Library. Reproduce on
a supported Linux host with the documented local TLS configuration;
do not turn off security to get a passing result.
[Elastic archive install](https://www.elastic.co/docs/deploy-manage/deploy/self-managed/install-elasticsearch-from-archive-on-linux-macos),
[mapping documentation](https://www.elastic.co/docs/manage-data/data-store/mapping),
[filter context](https://www.elastic.co/docs/reference/query-languages/query-dsl/query-filter-context),
and [Elasticsearch 9.6.0 startup source](https://github.com/elastic/elasticsearch/blob/v9.6.0/server/src/main/java/org/elasticsearch/bootstrap/Elasticsearch.java).

Reproduce the exact source blocks with
`SPARK_SKILL_PYTHON=/path/to/venv/bin/python ELASTIC_SKILL_FIXTURE=1 python -m pytest -q tests/test_spark_search_skill_examples.py`.
The HTTPS fixture requires OpenSSL and a free loopback port 19200.
