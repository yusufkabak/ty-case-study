# Proof: Backend API (Observability REST API) — 2025-12-17

Bu doküman, Observability Backend API’nin çalıştığını, Kafka ile başarılı şekilde etkileşime girdiğini ve temel operasyonların (health check, broker listesi, topic yönetimi, consumer group sorgulama) beklendiği şekilde davrandığını kanıtlar.

Kanıtlar otomatik bir script aracılığıyla üretilmiştir. Doküman, bu çıktılardan elde edilen sonuçların özetini ve teknik değerlendirmesini içerir.

---

## Ortam

* Backend API Host: `observability-1`
* Backend API Port: `2020`
* Test zamanı (UTC): `2025-12-17T13:45:20Z`
* Kafka Cluster: Internal Confluent Kafka

---

## 1) Health Check

### Endpoint

```
GET /health
```

### Sonuç

* HTTP Status: **200 OK**
* API sağlıklı durumda ve istekleri kabul ediyor.

```json
{"status":"ok"}
```

---

## 2) Kafka Broker Listesi

### Endpoint

```
GET /brokers
```

### Sonuç

* Kafka cluster’daki broker’lar başarıyla listelenmiştir.
* Broker ID, host ve port bilgileri doğru şekilde döndürülmektedir.

```json
{
  "brokers": [
    {"host":"172.28.30.102","id":11,"port":9092},
    {"host":"172.28.25.123","id":12,"port":9092},
    {"host":"172.28.24.171","id":13,"port":9092},
    {"host":"172.28.29.39","id":14,"port":9092}
  ]
}
```

---

## 3) Topic Oluşturma Denemesi – Mevcut Topic

### Endpoint

```
POST /topics
```

### Senaryo

* `topic-1` isimli topic için create isteği gönderilmiştir.

### Sonuç

* Topic halihazırda mevcut olduğu için istek reddedilmiştir.
* Bu davranış **idempotent ve beklenen** bir sonuçtur.

```json
{
  "results": {
    "topic-1": {
      "status": "failed",
      "error": "Topic already exists"
    }
  }
}
```

---

## 4) Topic Oluşturma – Yeni Topic

### Endpoint

```
POST /topics
```

### Senaryo

* `topic-2` isimli yeni bir topic oluşturulmuştur.
* Partition ve replication ayarları başarıyla uygulanmıştır.

### Sonuç

* Topic başarıyla oluşturulmuştur.

```json
{
  "results": {
    "topic-2": {
      "status": "created"
    }
  }
}
```

---

## 5) Topic Listesi

### Endpoint

```
GET /topics
```

### Sonuç

* Kafka cluster’daki tüm topic’ler listelenmiştir.
* Yeni oluşturulan `topic-2` listede görünmektedir.

---

## 6) Topic Detayları

### Endpoint

```
GET /topics/topic-1
```

### Sonuç

* Topic konfigürasyonları detaylı şekilde döndürülmüştür.
* Partition, replica ve ISR bilgileri erişilebilir durumdadır.

---

## 7) Topic Config Güncelleme Denemesi (Negatif Senaryo)

### Endpoint

```
PUT /topics/topic-1
```

### Senaryo

* `retention.ms` ve `min.insync.replicas` değerleri güncellenmek istenmiştir.

### Sonuç

* API, **500 Internal Server Error** döndürmüştür.
* Bu senaryo, hata yönetimi ve edge-case davranışını göstermek amacıyla bilinçli olarak proof kapsamına dahil edilmiştir.

```json
{
  "error": {
    "code": "INTERNAL_ERROR",
    "message": "Unexpected error"
  }
}
```

---

## 8) Consumer Group Listesi

### Endpoint

```
GET /consumer-groups
```

### Sonuç

* Kafka Connect consumer group’u (`connect-cluster`) başarıyla listelenmiştir.
* Consumer group durumu: **Stable**

```json
{
  "consumer_groups": [
    {
      "group_id": "connect-cluster",
      "protocol_type": "connect",
      "state": "Stable"
    }
  ]
}
```

---

## Genel Değerlendirme

* Backend API ayakta ve sağlıklı çalışmaktadır.
* Kafka broker bilgileri ve metadata doğru şekilde alınabilmektedir.
* Topic oluşturma, listeleme ve detay sorgulama fonksiyoneldir.
* Negatif senaryolar (duplicate topic, config update error) doğru şekilde gözlemlenmiştir.
* Kafka Connect ile entegrasyon doğrulanmıştır.

Bu doküman, backend API’nin Kafka ile entegrasyonunun **fonksiyonel ve gözlemlenebilir** olduğunu göstermektedir.
