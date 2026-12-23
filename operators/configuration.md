# Configuration & Deployment

Suyori is configured exclusively through versioned YAML files validated against the JSON Schemas in [`suyori-project/contracts/schemas/v1`](https://github.com/suyori-project/contracts/tree/v1.0.0/schemas/v1). There is no web admin configuration panel, and operational settings are not stored in PostgreSQL.

See [`config.example.yaml`](https://github.com/suyori-project/contracts/blob/v1.0.0/examples/v1/config.example.yaml) for a validated reference file and [`suyori-project/deploy`](https://github.com/suyori-project/deploy) for maintained manifests and the [`bom/v1.yaml`](https://github.com/suyori-project/deploy/blob/main/bom/v1.yaml) bill of materials.

## Configuration & Secrets

- Mount `config.yaml` (plus optional catalog, SmartView, and shelf bundles) read-only into `core`.
- Supply credentials strictly through mounted secret files (`file:///run/secrets/...`) rather than inline values, URLs, or plugin options.
- Validate configuration files before rollout with [`suyori validate`](https://github.com/suyori-project/cli).
- Keep `token-kek`, `session-signing-key`, `storage-signing-key`, and (in `v1.1`) `ticket-signing-key` persistent, distinct, and shared across replicas.

## Media Relay (`media-relay`)

Starting with `v1.1`, all playback streams and assets (Web, Desktop, Android, compatibility bridges, `worker-ffmpeg`, subtitles, fonts, and trickplay) flow through the stateless, provider-agnostic [`suyori-project/media-relay`](https://github.com/suyori-project/media-relay) service mounted at `/media/`. Core never returns upstream source/CDN URLs or credentials to clients.

### Core Configuration (`media_relay`)
Configure the `media_relay` block in `server.yaml` (schema in [`config.schema.json`](https://github.com/suyori-project/contracts/blob/main/schemas/v1/config.schema.json)):

- `public_base_url` — Root-relative path (`/media`) or HTTPS origin emitted to clients for `/media/` tickets.
- `internal_base_url` — Optional internal HTTP(S) origin used when issuing tickets to server-side consumers such as `worker-ffmpeg`. Defaults to `public_base_url`.
- `control_listen` — Optional isolated internal `host:port` where Core serves `suyori.relay.v1.RelayControlService` (for example `0.0.0.0:9091`).
- `control_endpoint` — Internal ConnectRPC endpoint called by `media-relay` replicas.
- `control_auth_token_file` — Optional `file://` bearer token authenticating `media-relay` calls to `RelayControlService`.
- `ticket_signing_key_file` — Mounted `file://` HMAC-SHA256 signing key (at least 16 bytes) shared between Core and `media-relay`.
- `ticket_ttl_seconds` — Ticket lifetime before transparent renewal via `RenewRelayGrant` (default `900`).
- `revocation` — Cross-replica `WatchRevocations` settings (`heartbeat_seconds`, `staleness_window_seconds`, `replay_buffer_size`, and `fail_closed`, defaulting to `true`).

### Relay Deployment & Scaling
`media-relay` is stateless and scales horizontally with no database connection. Each replica validates signed tickets locally, caches resolved grants in a bounded in-memory LRU cache, subscribes to `WatchRevocations` for active eviction, and renews expired grants transparently.

| Variable | Required | Default | Description |
|---|---|---|---|
| `SUYORI_MEDIA_RELAY_CONTROL_ENDPOINT` | Yes | — | Core `RelayControlService` HTTP(S) endpoint |
| `SUYORI_MEDIA_RELAY_TICKET_SIGNING_KEY_FILE` | Yes | — | `file://` URI to the shared HMAC-SHA256 key |
| `SUYORI_MEDIA_RELAY_CONTROL_AUTH_TOKEN_FILE` | No | — | Optional `file://` bearer token for `RelayControlService` |
| `SUYORI_MEDIA_RELAY_LISTEN` | No | `0.0.0.0:8082` | HTTP listener for `/media/streams/{ticket}` and `/media/assets/{ticket}` |
| `SUYORI_MEDIA_RELAY_METRICS_LISTEN` | No | — | Optional separate listener for `/healthz`, `/readyz`, and `/metrics` |
| `SUYORI_MEDIA_RELAY_CACHE_CAPACITY` | No | `4096` | Bounded in-memory LRU grant cache entries |
| `SUYORI_MEDIA_RELAY_MAX_CONCURRENT_STREAMS` | No | `256` | Global concurrent stream ceiling per replica |
| `SUYORI_MEDIA_RELAY_REVOCATION_STALENESS_SECS` | No | `60` | Max seconds without a `WatchRevocations` heartbeat before failing closed |
| `SUYORI_MEDIA_RELAY_REVOCATION_FAIL_CLOSED` | No | `true` | Flush cache and reject requests when the revocation stream is stale |
| `SUYORI_MEDIA_RELAY_CORS_ALLOW_ORIGINS` | No | — | Optional explicit CORS origins (empty keeps same-origin mode) |

See the [`media-relay` README](https://github.com/suyori-project/media-relay/blob/main/README.md) for the full list of timeout, concurrency, and bandwidth variables.

In `client-web`, set `SUYORI_MEDIA_RELAY_UPSTREAM` (for example `suyori-media-relay:8082`) so the reverse proxy forwards `/media/` with access/error logging disabled and request headers/bodies stripped. Do not expose plugin-specific storage or source routes through the web proxy.

### Transform Worker (`worker-ffmpeg`)
Point `worker-ffmpeg` exclusively at the internal `media-relay` origin using `SUYORI_MEDIA_RELAY_ORIGIN` (for example `http://suyori-media-relay:8082`). Explicit ports are required for non-default listeners. Legacy multi-origin CDN allowlists (`SUYORI_WORKER_ALLOWED_ORIGINS`), redirects, filesystem inputs, and credentials embedded in URL authorities are rejected. See the [`worker-ffmpeg` README](https://github.com/suyori-project/worker-ffmpeg/blob/main/README.md) for progressive streaming, hardware acceleration, and metrics settings.

### Bounded Playback Failover
In `delivery_policies.<name>`, configure `max_failover_attempts` (default `3`, range `1–20`) and `resolution_deadline_ms` (default `15000`, range `100–120000`) to cap candidate resolution and failover latency per `ResolvePlayback` request. `prefer_direct_redirect` is deprecated in `v1.1` because Core always emits `DELIVERY_MODE_DIRECT_STREAM` targeting `/media/`.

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

- `SuyoriInstance` — compiles server config, ranking profiles, and infrastructure backends into schema-validated YAML. Set `spec.media_relay` (digest-pinned `image`, `public_base_url`, `ticket_signing_secret_ref`, optional `revocation`, and optional `autoscaling` HPA) to deploy stateless `suyori-media-relay` pods and isolate Core's `RelayControlService` listener (`control_port`, default `9091`) via `NetworkPolicy`.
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
- Restrict Core's `media_relay.control_listen` (`9091`) so only `media-relay` pods can reach `RelayControlService`, and isolate `media-relay` `/metrics` via `SUYORI_MEDIA_RELAY_METRICS_LISTEN` when exposing `/media/` through an ingress.
- Bridge overlays expose port `8081` only to namespaces labeled `suyori.io/ingress-gateway=true`.
- `ops-ui`, `cli`, and Prometheus consume read-only `OpsService` health, plugin, queue, and circuit-breaker diagnostics from `server.ops_listen`.
- `media-relay` exposes `/healthz`, `/readyz` (reflecting `WatchRevocations` freshness in fail-closed mode), and Prometheus `/metrics`.
- The operator exposes `/healthz`, `/readyz`, and `/metrics` on port `8081`.

## Upgrading from `v1.0.0` to `v1.1.0`

The `v1.1` contracts remain wire-compatible with `v1.0.0`, so clients and plugins can roll out smoothly once the `/media/` transport plane is in place:

1. **Generate the relay signing key:** Create a distinct, persistent `ticket-signing-key` secret (at least 16 bytes) and optionally a `control-auth-token-key` secret. Share them across all Core and `media-relay` replicas.
2. **Deploy `media-relay`:** Start `suyori-media-relay` pointing at Core's internal `RelayControlService` endpoint (`control_listen`, default port `9091`). Verify `/healthz` and `/readyz` succeed before routing client traffic.
3. **Update Core configuration:** Add the `media_relay` block (`public_base_url`, optional `internal_base_url`, `control_listen`, `control_endpoint`, `ticket_signing_key_file`, optional `control_auth_token_file`, and `revocation`) to `server.yaml`, validate with `suyori validate`, and optionally set `max_failover_attempts` / `resolution_deadline_ms` on `delivery_policies.*`. Remove reliance on `prefer_direct_redirect` (deprecated; ignored in favor of `DELIVERY_MODE_DIRECT_STREAM`).
4. **Switch `client-web` to `/media/`:** Configure `SUYORI_MEDIA_RELAY_UPSTREAM` on `client-web` and remove any legacy plugin-specific proxy routes (such as `/plugins/<plugin-id>/files` or direct upstream CDN redirects) from your reverse proxy. Keep access and error logging disabled on `/media/`.
5. **Reconfigure `worker-ffmpeg`:** Replace `SUYORI_WORKER_ALLOWED_ORIGINS` with `SUYORI_MEDIA_RELAY_ORIGIN` pointing at the internal `media-relay` origin. The worker rejects the legacy multi-origin allowlist variable.
6. **If using the Suyori Operator:** Add `spec.media_relay` to your `SuyoriInstance` resource with a digest-pinned `media-relay` image, `public_base_url`, and `ticket_signing_secret_ref`.
7. **Verify playback:** Confirm browser playback negotiates `/media/streams/{ticket}` and `/media/assets/{ticket}`, check `media-relay` `/readyz` and `/metrics`, and verify `worker-ffmpeg` remux/transcode sessions fetch exclusively through `media-relay`.

## Backups & Portability

- Back up PostgreSQL with standard `pg_dump` or point-in-time recovery (PITR); all durable user, library, and sync state lives in PostgreSQL.
- Portable per-profile and instance exports use a versioned `.tar.zst` archive of SHA-256 checksummed NDJSON streams (excluding credentials) defined by [`export-manifest.schema.json`](https://github.com/suyori-project/contracts/blob/v1.0.0/schemas/v1/export-manifest.schema.json). Verify archives with `suyori verify-export` and test restores with `suyori import --dry-run` before applying. The `portability` E2E suite in `suyori-project/deploy` validates round-trip export, verification, dry-run, and restore over TLS.
