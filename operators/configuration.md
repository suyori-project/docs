# Configuration & Deployment

*Design specification — core server implementation in progress.*

Suyori is configured exclusively through versioned YAML files validated against the JSON Schemas in [`suyori-project/contracts/schemas/v1`](https://github.com/suyori-project/contracts/tree/main/schemas/v1). There is no web admin configuration panel, and operational settings are not stored in the database.

## Configuration Basics

- Provide a main `config.yaml` (and optional modular files) mounted into the server container.
- Supply credentials through mounted secret files (`file:///run/secrets/...`) rather than inline values.
- Invalid configuration changes are rejected before taking effect, keeping the previous valid configuration active on reload.
- On Kubernetes, an optional operator will reconcile Custom Resource Definitions into the same canonical schema.

See [`config.example.yaml`](https://github.com/suyori-project/contracts/blob/main/examples/v1/config.example.yaml) for a complete validated example.

## Infrastructure Backends

PostgreSQL is the only required external datastore for both single-instance and multi-replica deployments.

| Capability | Single-instance default | Multi-replica HA default | Optional backends |
|---|---|---|---|
| Event distribution | In-memory | PostgreSQL (`LISTEN/NOTIFY`) | Valkey, Redis, NATS |
| Distributed cache | In-memory | PostgreSQL TTL tables | Valkey, Redis |
| Presence state | In-memory | PostgreSQL | Valkey, Redis |
| Durable outbox | PostgreSQL | PostgreSQL (`SKIP LOCKED`) | NATS |
| Job leases | In-memory | PostgreSQL | Valkey, Redis |

When `server.ha_mode` is enabled, startup rejects incompatible single-node backends such as an in-memory event bus or lease coordinator.

## Diagnostics & Backups

- Operational metrics and read-only diagnostics (`OpsService`) can bind to a separate internal management port (`server.ops_listen`) consumed by the standalone `ops-ui` dashboard or Prometheus.
- All durable user and library data lives in PostgreSQL for standard `pg_dump` or point-in-time recovery backups.
- Portable profile and instance exports use a versioned `.tar.zst` archive of checksummed NDJSON streams (excluding credentials by default); see [`export-manifest.schema.json`](https://github.com/suyori-project/contracts/blob/main/schemas/v1/export-manifest.schema.json).
