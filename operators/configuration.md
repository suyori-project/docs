# Configuration & Deployment

Suyori is configured exclusively through versioned YAML files validated against the JSON Schemas in [`suyori-project/contracts/schemas/v1`](https://github.com/suyori-project/contracts/tree/v1.0.0/schemas/v1). There is no web admin configuration panel, and operational settings are not stored in PostgreSQL.

See [`config.example.yaml`](https://github.com/suyori-project/contracts/blob/v1.0.0/examples/v1/config.example.yaml) for a validated reference file and [`suyori-project/deploy`](https://github.com/suyori-project/deploy) for maintained manifests and the [`bom/v1.yaml`](https://github.com/suyori-project/deploy/blob/main/bom/v1.yaml) bill of materials.

## Configuration & Secrets

- Mount `config.yaml` (plus optional catalog, SmartView, and shelf bundles) read-only into `core`.
- Supply credentials strictly through mounted secret files (`file:///run/secrets/...`) rather than inline values, URLs, or plugin options.
- Validate configuration files before rollout with [`suyori validate`](https://github.com/suyori-project/cli).
- Keep `token-kek`, `session-signing-key`, and `storage-signing-key` persistent, distinct, and shared across replicas.

## Docker Compose

[`suyori-project/deploy`](https://github.com/suyori-project/deploy) ships two Compose layouts:

- **Single node** (`compose/single-node/`): one Core replica with a durable PostgreSQL outbox. Cache, presence, event bus, and leases run in memory.
- **HA with PostgreSQL** (`compose/ha-postgres/`): two Core replicas sharing all five coordination backends over PostgreSQL with TLS verification. Put a health-aware reverse proxy in front for automatic failover.

Create `media/` (mounted read-only) and a private `secrets/` directory containing:

| Secret file | Purpose |
|---|---|
| `postgres-password`, `postgres-dsn` | Matching password and connection URI (include `sslrootcert=/run/secrets/postgres_ca`). |
| `postgres.crt`, `postgres.key`, `postgres-ca.crt` | Server certificate with DNS SAN `postgres`, private key, and CA bundle. |
| `token-kek`, `session-signing-key`, `storage-signing-key` | Three distinct persistent keys shared across replicas. |
| `oidc-client-secret`, `anilist-client-secret` | Credentials for configured OIDC and tracker applications. |

Match your browser origin in `config/server.yaml` with the storage URL base and OIDC/tracker callbacks in `config/plugin-runner.yaml`, then start the stack:

```bash
docker compose config --quiet
docker compose up -d
docker compose ps
```

The default web address is `http://localhost:3000`. Keep `ops-ui` bound to loopback (`127.0.0.1:8090`) and Core's internal `ops_listen` port (`9090`) off the public network.

## Kubernetes

[`suyori-project/deploy`](https://github.com/suyori-project/deploy) provides three Kubernetes deployment options:

- **Kustomize base** (`kubernetes/base/`): deploys Core, `client-web`, `plugin-runner`, `ops-ui`, ConfigMaps, Services, and NetworkPolicies against an external PostgreSQL instance.
- **HA overlay** (`kubernetes/overlays/ha-full/`): adds optional Jellyfin and WebDAV bridges (2 replicas each) and registers `worker-ffmpeg` with Core. Route only `/sessions/` to the worker through your web proxy and keep request logging disabled for signed URLs.
- **Helm chart** (`charts/suyori/`): installs two Core replicas and an internal Ops Service. Provide an existing Secret, set `config.corsAllowedOrigins`, and point `config.pluginRunnerEndpoint` at your plugin runner.

### Suyori Operator (CRDs)

The optional [`suyori-project/operator`](https://github.com/suyori-project/operator) manages Core in a single namespace using four `suyori.io/v1alpha1` resources (pre-alpha API):

- `SuyoriInstance` — compiles server config, ranking profiles, and infrastructure backends into schema-validated YAML.
- `SuyoriPlugin` — registers an existing ConnectRPC plugin endpoint.
- `SuyoriSmartView` — defines reusable discovery and notification queries.
- `SuyoriShelfLayout` — defines page shelf layouts and profile override rules.

Two operator replicas coordinate via a Kubernetes Lease. Changes to compiled config roll the Core Deployment; secret contents are outside the config hash, so restart Core explicitly when rotating startup secrets. Avoid running the static Core Deployment and the operator against overlapping selectors.

## Infrastructure Backends

PostgreSQL is the only required external datastore for both single-node and multi-replica HA deployments.

| Capability | Single-instance default | Multi-replica HA default | Optional backends |
|---|---|---|---|
| Event distribution | In-memory | PostgreSQL (`LISTEN/NOTIFY`) | Valkey, Redis, NATS |
| Distributed cache | In-memory | PostgreSQL TTL tables | Valkey, Redis |
| Presence state | In-memory | PostgreSQL | Valkey, Redis |
| Durable outbox | PostgreSQL | PostgreSQL (`SKIP LOCKED`) | NATS |
| Job leases | In-memory | PostgreSQL | Valkey, Redis |

When `server.ha_mode` is enabled, startup fails fast if an incompatible single-node backend (such as an in-memory event bus or lease coordinator) is configured.

## OIDC & SCIM

- Register `https://<web-host>/` as the OIDC sign-in callback and `https://<web-host>/auth/tracker/callback` for each enabled tracker OAuth integration. Allow the web origin in `cors_allowed_origins` and keep query parameters out of proxy access logs.
- Optional SCIM directory provisioning stays disabled by default. When enabled, mount the bearer token via `scim_bearer_token_file` (`file:///run/secrets/...`) and terminate TLS at a private listener.
- Outer reverse proxies fronting `client-web` should forward WebSocket upgrades for `/ws/watch-together/` and allow at least 165 seconds of read timeout for `/suyori.api.v1.PlaybackService/ResolvePlayback` and `/suyori.api.v1.PlaybackService/ReportPlaybackFailure`.

## Network Isolation & Observability

- Keep `ops-ui` (`8090`) bound to loopback or an authenticated internal gateway, and restrict Core's `server.ops_listen` (`9090`) with NetworkPolicies so only `ops-ui` and the configured monitoring namespace can reach it.
- Bridge overlays expose port `8081` only to namespaces labeled `suyori.io/ingress-gateway=true`.
- `ops-ui`, `cli`, and Prometheus consume read-only `OpsService` health, plugin, queue, and circuit-breaker diagnostics from `server.ops_listen`.
- The operator exposes `/healthz`, `/readyz`, and `/metrics` on port `8081`.

## Backups & Portability

- Back up PostgreSQL with standard `pg_dump` or point-in-time recovery (PITR); all durable user, library, and sync state lives in PostgreSQL.
- Portable per-profile and instance exports use a versioned `.tar.zst` archive of SHA-256 checksummed NDJSON streams (excluding credentials) defined by [`export-manifest.schema.json`](https://github.com/suyori-project/contracts/blob/v1.0.0/schemas/v1/export-manifest.schema.json). Verify archives with `suyori verify-export` and test restores with `suyori import --dry-run` before applying. The `portability` E2E suite in `suyori-project/deploy` validates round-trip export, verification, dry-run, and restore over TLS.
