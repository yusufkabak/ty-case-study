# Deployment Guide

This document describes the deployment process of the Data Streaming platform.

> **Important**  
> The entire platform is deployed using a **single command**:  
> **`terraform apply`**  
>  
> All configuration and software installation steps (including Ansible) are
> automatically triggered by Terraform.  
> No manual Ansible execution is required.

---

## Deployment Model

The deployment follows a **Terraform-driven orchestration model**:

- Terraform provisions all virtual machines
- Terraform generates required artifacts (inventory, SSH keys, bundles)
- Terraform remotely triggers Ansible on the controller node
- Ansible installs and configures all platform components

This ensures a fully automated, reproducible, and idempotent deployment.

---

## Components Deployed

The following components are deployed automatically as part of the Terraform workflow:

- Kafka cluster (KRaft mode) using Confluent Platform Ansible Collection
- Kafka JMX exporter
- node_exporter on all nodes
- Prometheus, Alertmanager, and Grafana
- Kafka Admin REST API (Docker container)
- Kafka Connect (Docker Compose)

---

## Step-by-Step Flow

### 1. Infrastructure Provisioning

Terraform provisions all required virtual machines:

- Kafka Controllers
- Kafka Brokers
- Kafka Connect node
- Observability node

```powershell
cd infra/terraform
terraform init
terraform apply
```

### 2. Artifact Generation (Terraform)

During `terraform apply`, the following artifacts are generated automatically:

- SSH key pair for Ansible
- Ansible inventory file (`hosts.ini`)
- Ansible bundle (`ansible_bundle.tgz`)
- Backend API bundle (`backend_api_bundle.tgz`)

These artifacts are placed under:

```bash
infra/terraform/.generated/
```

### 3. Ansible Execution (Triggered by Terraform)

Terraform connects to the Ansible controller node and performs the following actions:

1. Uploads the Ansible bundle
2. Extracts it on the controller node
3. Executes the main Ansible playbook (`site.yml`)

No manual Ansible command is executed by the user.

The following playbooks are executed internally:

- Kafka cluster installation
- Metrics exporters setup
- Observability stack deployment
- Admin REST API deployment
- Kafka Connect deployment

## Deployment Outcome

After `terraform apply` completes successfully:

- All virtual machines are running
- Kafka cluster is fully operational
- Monitoring and alerting are active
- Admin REST API is accessible
- Kafka Connect is running and ready

The platform is ready for use without any additional steps.

## Re-deployment & Idempotency

- Re-running `terraform apply` is safe
- Infrastructure changes are handled by Terraform
- Configuration changes are handled by Ansible
- The deployment process is designed to be idempotent

## Summary

- Single command deployment
- Terraform orchestrates everything
- Ansible is fully automated and transparent
- No manual intervention required

This approach provides a clean, production-oriented deployment experience and
aligns with infrastructure-as-code and automation best practices.