# Proof: Kafka Connect HTTP Source Connector (Confluent) — 2025-12-17

Bu doküman, Kafka Connect REST API’nin çalıştığını, HTTP Source Connector plugin’inin yüklü olduğunu, config validation’ın beklendiği gibi davrandığını ve connector çalıştırma denemesinin lisans topic oluşturma aşamasında hata verdiğini (ve sonrasında temizlendiğini) kanıtlar.

## Ortam

* Connect host: `kafka-connect-1`
* Worker portları: `8083`, `8084`
* Test zamanı (UTC): `2025-12-17T14:02:58Z`

---

## 1) Connect REST API erişilebilir

### 1.1 GET /

**8083**

```text
TIME: 2025-12-17T14:02:58Z
CMD : curl http://kafka-connect-1:8083/

HTTP/1.1 200 OK
{"version":"7.6.0-ccs","commit":"1991cb733c81d6791626f88253a042b2ec835ab8","kafka_cluster_id":"2zm75k4BT9GoFoZpvVhSKA"}

http_code=200
time_total=0.001640
```

**8084**

```text
TIME: 2025-12-17T14:02:58Z
CMD : curl http://kafka-connect-1:8084/

HTTP/1.1 200 OK
{"version":"7.6.0-ccs","commit":"1991cb733c81d6791626f88253a042b2ec835ab8","kafka_cluster_id":"2zm75k4BT9GoFoZpvVhSKA"}

http_code=200
time_total=0.002283
```

---

## 2) HTTP Source Connector plugin yüklü

### 2.1 GET /connector-plugins

**8083**

```text
TIME: 2025-12-17T14:02:58Z
CMD : curl http://kafka-connect-1:8083/connector-plugins

HTTP/1.1 200 OK
[
  {"class":"io.confluent.connect.http.HttpSourceConnector","type":"source","version":"unknown"},
  {"class":"org.apache.kafka.connect.mirror.MirrorCheckpointConnector","type":"source","version":"7.6.0-ccs"},
  {"class":"org.apache.kafka.connect.mirror.MirrorHeartbeatConnector","type":"source","version":"7.6.0-ccs"},
  {"class":"org.apache.kafka.connect.mirror.MirrorSourceConnector","type":"source","version":"7.6.0-ccs"}
]

http_code=200
time_total=0.002121
```

**8084**

```text
TIME: 2025-12-17T14:02:58Z
CMD : curl http://kafka-connect-1:8084/connector-plugins

HTTP/1.1 200 OK
[
  {"class":"io.confluent.connect.http.HttpSourceConnector","type":"source","version":"unknown"},
  {"class":"org.apache.kafka.connect.mirror.MirrorCheckpointConnector","type":"source","version":"7.6.0-ccs"},
  {"class":"org.apache.kafka.connect.mirror.MirrorHeartbeatConnector","type":"source","version":"7.6.0-ccs"},
  {"class":"org.apache.kafka.connect.mirror.MirrorSourceConnector","type":"source","version":"7.6.0-ccs"}
]

http_code=200
time_total=0.003540
```

---

## 3) Connector listesi (başlangıç durumu)

### 3.1 GET /connectors

**8083**

```text
TIME: 2025-12-17T14:02:58Z
CMD : curl http://kafka-connect-1:8083/connectors

HTTP/1.1 200 OK
["http-topics-to-topic-1"]
```

**8084**

```text
TIME: 2025-12-17T14:02:58Z
CMD : curl http://kafka-connect-1:8084/connectors

HTTP/1.1 200 OK
["http-topics-to-topic-1"]
```

---

## 4) Config validation (eksik key’ler yakalanıyor)

Aşağıdaki validate çağrısı, eksik zorunlu alanları raporluyor.

```text
TIME: 2025-12-17T14:02:58Z
CMD : curl -X PUT http://kafka-connect-1:8083/connector-plugins/io.confluent.connect.http.HttpSourceConnector/config/validate \
  -H Content-Type: application/json \
  -d {
    "name": "http-topics-to-topic-1",
    "connector.class": "io.confluent.connect.http.HttpSourceConnector",
    "tasks.max": "1",
    "topic": "topic-1",
    "http.api.url": "http://observability-1:2020/topics",
    "http.method": "GET",
    "http.poll.interval.ms": "10000"
  }

HTTP/1.1 200 OK

... "error_count":3 ...
- Missing required configuration "topic.name.pattern"
- Missing required configuration "url"
- Missing required configuration "confluent.topic.bootstrap.servers"
```

---

## 5) Create denemesi (eksik config ile) — beklenen 400

```text
TIME: 2025-12-17T14:02:58Z
CMD : curl -X POST http://kafka-connect-1:8083/connectors -H Content-Type: application/json -d {
  "name": "http-topics-to-topic-1",
  "config": {
    "connector.class": "io.confluent.connect.http.HttpSourceConnector",
    "tasks.max": "1",
    "topic": "topic-1",
    "http.api.url": "http://observability-1:2020/topics",
    "http.method": "GET",
    "http.poll.interval.ms": "10000"
  }
}

HTTP/1.1 400 Bad Request
{"error_code":400,"message":"Connector configuration is invalid and contains the following 3 error(s):
Missing required configuration \"topic.name.pattern\" which has no default value.
Missing required configuration \"url\" which has no default value.
Missing required configuration \"confluent.topic.bootstrap.servers\" which has no default value."}
```

---

## 6) Connector config (mevcut/uygulanmış config) görüntüleme

Connector’ın config’inde zorunlu alanların bulunduğu görülüyor:

* `topic.name.pattern = topic-1`
* `url = http://observability-1:2020/topics`
* `confluent.topic.bootstrap.servers = kafka-broker-1:9092,...`

**8083**

```text
TIME: 2025-12-17T14:02:58Z
CMD : curl http://kafka-connect-1:8083/connectors/http-topics-to-topic-1

HTTP/1.1 200 OK
{"name":"http-topics-to-topic-1","config":{
  "connector.class":"io.confluent.connect.http.HttpSourceConnector",
  "confluent.topic.bootstrap.servers":"kafka-broker-1:9092,kafka-broker-2:9092,kafka-broker-3:9092,kafka-broker-4:9092",
  "tasks.max":"1",
  "confluent.topic.replication.factor":"3",
  "name":"http-topics-to-topic-1",
  "value.converter":"org.apache.kafka.connect.storage.StringConverter",
  "key.converter":"org.apache.kafka.connect.storage.StringConverter",
  "url":"http://observability-1:2020/topics",
  "topic.name.pattern":"topic-1",
  "confluent.license":"",
  "http.initial.offset":"0",
  "http.offset.mode":"SIMPLE_INCREMENTING"
},"tasks":[],"type":"source"}
```

**8084**

```text
TIME: 2025-12-17T14:02:58Z
CMD : curl http://kafka-connect-1:8084/connectors/http-topics-to-topic-1

HTTP/1.1 200 OK
... (aynı içerik) ...
```

---

## 7) Connector status — FAILED (lisans topic create timeout)

```text
TIME: 2025-12-17T14:02:58Z
CMD : curl http://kafka-connect-1:8083/connectors/http-topics-to-topic-1/status

HTTP/1.1 200 OK
{"name":"http-topics-to-topic-1","connector":{"state":"FAILED","worker_id":"connect-1:8083","trace":"org.apache.kafka.common.errors.TimeoutException: License topic could not be created
Caused by: org.apache.kafka.common.errors.TimeoutException: Timed out waiting for a node assignment. Call: createTopics
"},"tasks":[],"type":"source"}
```

**Not:** Task listesi boş olduğundan `/tasks/0/status` çağrıları 404 döndürür (task oluşmamış).

---

## 8) Update denemesi (eksik config ile) — beklenen 400

```text
TIME: 2025-12-17T14:02:58Z
CMD : curl -X PUT http://kafka-connect-1:8083/connectors/http-topics-to-topic-1/config -H Content-Type: application/json -d {
  "connector.class": "io.confluent.connect.http.HttpSourceConnector",
  "tasks.max": "1",
  "topic": "topic-1",
  "http.api.url": "http://observability-1:2020/topics",
  "http.method": "GET",
  "http.poll.interval.ms": "5000"
}

HTTP/1.1 400 Bad Request
{"error_code":400,"message":"Connector configuration is invalid and contains the following 3 error(s):
Missing required configuration \"topic.name.pattern\" which has no default value.
Missing required configuration \"url\" which has no default value.
Missing required configuration \"confluent.topic.bootstrap.servers\" which has no default value."}
```

---

## 9) Cleanup (connector silindi) ve doğrulama

### 9.1 DELETE connector

```text
TIME: 2025-12-17T14:02:59Z
CMD : curl -X DELETE http://kafka-connect-1:8083/connectors/http-topics-to-topic-1

HTTP/1.1 204 No Content
```

### 9.2 GET /connectors (son durum)

**8083**

```text
TIME: 2025-12-17T14:02:59Z
CMD : curl http://kafka-connect-1:8083/connectors

HTTP/1.1 200 OK
[]
```

**8084**

```text
TIME: 2025-12-17T14:02:59Z
CMD : curl http://kafka-connect-1:8084/connectors

HTTP/1.1 200 OK
[]
```

---

## Özet

* Connect REST API (8083/8084) çalışıyor (HTTP 200).
* `io.confluent.connect.http.HttpSourceConnector` plugin’i yüklü ve listeleniyor.
* Validate endpoint eksik zorunlu alanları doğru raporluyor.
* Connector çalıştırma aşamasında lisans topic oluşturma adımında `createTopics` timeout nedeniyle `FAILED` oluyor.
* Connector temizleniyor ve her iki portta da connector listesi boş olarak doğrulanıyor.
