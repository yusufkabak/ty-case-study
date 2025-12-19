# Trendyol Group – Data Streaming Case Study

This repository contains an end-to-end, production-ready **Kafka-based Data Streaming Platform** implemented as part of the Trendyol Group Data Streaming Case Study.

The solution demonstrates:
- Infrastructure provisioning with **Terraform + Vagrant**
- Kafka **KRaft** cluster installation using **Confluent Platform Ansible Collection (cp-ansible)**
- Full **observability stack** (Prometheus, Alertmanager, Grafana)
- A custom **Kafka Admin REST API** built with Python (Flask) and Docker
- **Kafka Connect** deployment using Docker Compose with an HTTP Source Connector

All components are deployed on a **single Kafka cluster**, as required by the case.

---

## 📁 Repository Structure

```text
ty-case-study/
├── backend-api/ # Kafka Admin REST API (Flask)
│ ├── app/ # API routes and Kafka AdminClient logic
│ ├── Dockerfile
│ ├── requirements.txt
│ └── README.md # API-specific documentation
│
├── docs/ # Case documentation
│ ├── ARCHITECTURE.md
│ ├── DEPLOYMENT.md
│ ├── OBSERVABILITY.md
│ ├── API.md
│
├── infra/
│ ├── ansible/ # Platform automation
│ │ ├── ansible.cfg
│ │ ├── collections/
│ │ ├── inventory/
│ │ ├── playbooks/
│ │ └── roles/
│ │
│ ├── terraform/ # Infrastructure provisioning
│ │ ├── modules/
│ │ ├── .generated/
│ │ └── *.tf
│ │
│ ├── vagrant/
│ │ └── Vagrantfile
│ │
│ └── scripts/
│ └── gen_inventory.py
│
├── TASKS.md # Submission checklist & commands
└── .gitignore
```

---

## 🏗️ Architecture Overview

### Node Roles
| Component        | Count | Description |
|------------------|-------|-------------|
| Kafka Controllers| 3     | KRaft controllers (dedicated nodes) |
| Kafka Brokers    | 4     | Data plane, distributed across AZs |
| Kafka Connect    | 1     | Docker Compose based Connect worker |
| Observability    | 1     | Prometheus, Alertmanager, Grafana + Admin API |