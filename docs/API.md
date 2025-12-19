# Kafka Admin REST API

This document describes the Admin REST API component.

## Purpose

The API provides a simple HTTP interface for managing Kafka resources using Kafka AdminClient.

## Deployment

- Implemented in Python using Flask
- Packaged as a Docker container
- Runs on the Observability node
- Exposed on port 2020

## Available Endpoints

- GET /health
- GET /brokers
- GET /topics
- POST /topics
- GET /topics/{topic}
- GET /consumer-groups
- GET /consumer-groups/{group}

## Usage

The API is used directly by operators and indirectly by Kafka Connect as a data source.
