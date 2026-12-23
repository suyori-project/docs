# Sync & Playback Design

## Library Synchronization

Canonical watch state lives in PostgreSQL per profile (`watching`, `rewatching`, `paused`, `completed`, `plan_to_watch`, `dropped`, per-episode history, rewatch count, 0–100 score, dates, notes, and custom lists).

Each tracker integration declares its exact capabilities (supported domains, statuses, score scale, episode granularity, and activity-watermark or delta-cursor endpoints) through [`library.proto`](https://github.com/suyori-project/contracts/blob/v1.0.0/proto/suyori/plugin/v1/library.proto).

- Core stores a last-synced remote snapshot per tracker and computes a 3-way diff on every sync cycle.
- Bindings use explicit roles: `bidirectional`, `push_only`, or `pull_only`.
- Outbound writes enqueue into a durable outbox so temporary provider outages never drop progress.
- Concurrent edits follow declarative conflict rules (default: non-regressive progress, surfacing unresolved conflicts for review).
- When a tracker does not support a status such as `paused` or `rewatching`, Core applies the configured degradation rule outbound without allowing subsequent pulls to overwrite the richer local status.

## Playback Negotiation

Playback uses mandatory server-mediated `/media/` delivery via [`suyori-project/media-relay`](https://github.com/suyori-project/media-relay), defined in [`relay.proto`](https://github.com/suyori-project/contracts/blob/main/proto/suyori/relay/v1/relay.proto), [`playback.proto`](https://github.com/suyori-project/contracts/blob/main/proto/suyori/plugin/v1/playback.proto), and [`public.proto`](https://github.com/suyori-project/contracts/blob/main/proto/suyori/api/v1/public.proto):

1. Client-side original-quality playback through `media-relay` using the highest-capability engine available (WebGPU/WebCodecs on Web, `libmpv` on Desktop, native/Media3 on Android).
2. Client-side container demuxing and supplemental WASM/WGSL decoding (or HTML5/MSE fallback when WebGPU is unavailable or fails).
3. Progressive lossless container remuxing via `worker-ffmpeg` (no waiting for whole-file completion).
4. Progressive audio-only transcoding via `worker-ffmpeg`.
5. Alternative compatible release candidate within the configured failover budget (`max_failover_attempts`, `resolution_deadline_ms`).
6. Progressive hardware-accelerated video transcoding (VA-API, QSV, NVENC) as a configurable last resort.

Clients never receive upstream source URLs, CDN URLs, or upstream credentials. Core exclusively emits `DELIVERY_MODE_DIRECT_STREAM` targeting `/media/streams/{ticket}` and `/media/assets/{ticket}`; `DELIVERY_MODE_DIRECT_REDIRECT` and `supports_direct_redirect` remain in `v1` protos solely as deprecated compatibility fields.

### Relay Control Plane (`RelayControlService`)
`media-relay` communicates exclusively with Core over [`suyori.relay.v1.RelayControlService`](https://github.com/suyori-project/contracts/blob/main/proto/suyori/relay/v1/relay.proto):

- `ResolveRelayGrant` — Resolves an opaque signed ticket once into a bounded in-memory LRU cache (zero Core RPCs per byte-range request on the hot path).
- `RenewRelayGrant` — Refreshes an expired or upstream-rejected grant (`401`, `403`, `410`) transparently without dropping playback.
- `WatchRevocations` — Server-streaming RPC delivering `SESSION_REVOKED`, `GRANT_REVOKED`, `FULL_CLEAR`, and `HEARTBEAT` events across all relay replicas.

Every playback plan returns a structured `FallbackTrace` documenting candidate filtering and why the selected delivery mode was chosen. Client-side presentation rules — including Title Details vs. playback separation, `ListPlaybackOptions` version selection, and hiding `FallbackTrace` inside a secondary diagnostics menu — are specified in [Design System & UX Standards](../design/README.md).
