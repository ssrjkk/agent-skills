---
name: elasticsearch
description: 'Define Elasticsearch mappings and verify text search plus exact filters. Includes a secure loopback lab with TLS, a scoped role, and a known result.'
category: data
tags: [elasticsearch, data, russian]
models: [sonnet, opus]
version: 1.1
language: ru
original: elasticsearch
author: ssrjkk
---
# Поиск в Elasticsearch

> На небольшом индексе проверьте разницу между текстовым поиском и точными фильтрами.

## Быстрый старт
Для изолированной лаборатории Linux x86-64 возьмите Elasticsearch 9.6.0. Скачайте и проверьте архив по [инструкции Elastic](https://www.elastic.co/docs/deploy-manage/deploy/self-managed/install-elasticsearch-from-archive-on-linux-macos), затем перейдите в распакованный каталог под обычным пользователем. Нужна чистая копия без данных. Не заменяйте конфигурацию продакшена.

Ниже HTTPS и аутентификация включены, сертификат создан только для лаборатории, сетевой интерфейс — loopback. Нужны OpenSSL и Python 3.10+. Для Docker следуйте [инструкции Elastic по защищённому одиночному узлу](https://www.elastic.co/docs/deploy-manage/deploy/self-managed/install-elasticsearch-docker-basic); обычный HTTP эти условия не выполняет.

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

Утилита `elasticsearch-users` запросит отдельный одноразовый пароль. Затем запустите `bin/elasticsearch` в том же терминале. Во втором терминале откройте этот же каталог и локально введите пароль. Не отключайте проверку сертификата:

```bash
export ELASTIC_LAB_CA="$PWD/config/lab-tls/cert.pem"
read -rs ELASTIC_LAB_PASSWORD
export ELASTIC_LAB_PASSWORD
```

## Когда использовать
- Искать по анализируемому тексту и добавлять точные фильтры.
- Проверять маппинг и поведение запроса до оптимизации загрузки и дашборда.
- Сверять небольшую выборку с заранее известным результатом.
- Не используйте лабораторную конфигурацию, пароль и сертификат для общей службы.

## Лучшие практики

### Модель под задачи поиска
- Используйте `text` с анализатором для поиска по словам, `keyword` — для точных фильтров.
- Выберите анализатор до индексации и проверьте на типичных запросах. Изменение типа поля требует плана переиндексации, а не записи поверх схемы.
- Опишите обработку пропусков. В учебном примере строгая схема помогает заметить опечатки в полях.
- Отделяйте refresh от сохранности данных. Видимость документа не доказывает наличие реплики или бэкапа.

### Загрузка и наблюдаемый результат
- Повторяйте обновления по стабильным ID; заранее опишите конфликт и удаление.
- При пакетной загрузке отдельные операции могут упасть даже при успешном HTTP-коде. Проверяйте каждую.
- Выбирайте шарды и реплики после замеров p95, ошибок и качества поиска при указанной нагрузке.
- Ограничивайте права на индексы и проверяйте TLS. Не оставляйте секреты в истории shell и логах.

## Зависимости
Клиентский пример использует стандартную библиотеку Python. Нужны чистый защищённый Elasticsearch на loopback и доверенный CA для этого адреса. Не используйте адрес и пароль из лаборатории на других сервисах.

```bash
python --version
```

## Примеры
Сохраните блок как `search_lab.py`. Он создаёт уникальный индекс в рамках лабораторной роли, добавляет два синтетических описания и проверяет точный результат. Существующие индексы не меняются.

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

Слово “tea” находится в двух описаниях, а точный фильтр категории оставляет документ `mint`. Итоговая строка показывает один ID. После работы остановите отдельный сервер, не смешивая его с другими установками.

## Пошаговый процесс
1. Определите поля для анализируемого текста и точных меток.
2. Проверьте HTTPS и выделите права только на лабораторные индексы.
3. Создайте явный маппинг до записи документов.
4. Используйте стабильные ID и явно выполните refresh в учебном примере.
5. Сверьте ожидаемые ID и зафиксируйте условия запроса.
6. Перед переходом к реальной архитектуре проведите замеры.

## Валидация
[Нативный прогон CI](https://github.com/ssrjkk/agent-skills/actions/runs/49067367361/job/150932729756) выполнил обе версии примера на Elasticsearch 9.6.0. Тесты подтвердили проверку локального сертификата, обязательную аутентификацию, ограниченную роль и ожидаемый результат.

- Сертификат проверяется, аутентификация обязательна, адрес остаётся локальным.
- Два документа доступны; запрос с фильтром возвращает только `mint`.
- Роль ограничена лабораторными индексами; скрипт не перезаписывает существующие индексы.
- Это одна локальная проверка, а не замер нагрузки, полноты поиска или отказоустойчивости.

## Решение проблем
- Неизвестный CA: возьмите сертификат этой лаборатории, не отключайте проверку.
- 401/403: проверьте лабораторного пользователя, пароль и права роли.
- Нет совпадений: проверьте анализатор, точное поле, схему и refresh.
- [Маппинг](https://www.elastic.co/docs/manage-data/data-store/mapping), [query/filter](https://www.elastic.co/docs/reference/query-languages/query-dsl/query-filter-context), [refresh](https://www.elastic.co/docs/reference/elasticsearch/rest-apis/refresh-parameter).
