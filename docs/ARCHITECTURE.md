# Architecture Overview

This document describes the high-level architecture of the Data Streaming platform implemented for the case study.

## Topology

The platform is deployed on a **single Kafka cluster** with the following node roles:

| Role | Count | Description |
|-----|-------|-------------|
| Kafka Controllers | 3 | Dedicated KRaft controllers |
| Kafka Brokers | 4 | Data plane, distributed across availability zones |
| Kafka Connect | 1 | Docker-based Kafka Connect worker |
| Observability | 1 | Prometheus, Alertmanager, Grafana and Admin API |

## Key Components

### Kafka Cluster
- Kafka runs in **KRaft mode**
- Controllers are deployed on dedicated nodes
- Brokers are configured with rack awareness
- Cluster is installed using **Confluent Platform Ansible Collection**

### Kafka Admin REST API
- Custom REST API using Kafka AdminClient
- Provides broker, topic and consumer group operations
- Runs as a Docker container

### Kafka Connect
- Deployed via Docker Compose
- Uses HTTP Source Connector
- Polls Admin API and writes data into Kafka

### Observability
- Prometheus for metrics collection
- Alertmanager for alerting
- Grafana for visualization
- node_exporter and Kafka JMX exporter enabled

## Data Flow

Admin REST API (/topics)
↓
Kafka Connect (HTTP Source)
↓
Kafka Topic

## Design Principles
- Fully automated provisioning and deployment
- Observable by default
- Minimal manual intervention
- Production-oriented configuration