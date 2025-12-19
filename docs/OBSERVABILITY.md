# Observability

This document describes monitoring and alerting capabilities of the platform.

## Metrics Collection

- Host-level metrics via node_exporter
- Kafka metrics via JMX exporter
- Kafka Connect metrics via JMX

## Monitoring Stack

- Prometheus scrapes all exporters
- Alertmanager processes alerts
- Grafana visualizes metrics

## Alerts Implemented

- Instance down
- High CPU usage
- High memory usage
- Low disk space
- Under-replicated Kafka partitions
- High request latency
- Kafka Connect task or connector failures

## Dashboards

Grafana dashboards provide visibility into:
- Kafka broker health and throughput
- Controller metrics
- Kafka Connect status
- Host resource usage
