# Architecture Overview

Suyori splits responsibilities across independent repositories connected by versioned Protobuf/ConnectRPC contracts (frozen at [`suyori-project/contracts v1.0.0`](https://github.com/suyori-project/contracts/releases/tag/v1.0.0), with additive `v1.1` relay and capability extensions on `main`).

```mermaid
flowchart LR
  Clients["Clients (Web, Desktop, Android, Bridges)"]
  OpsUI["Standalone Ops UI"]
  Core["Core Server"]
  Relay["Media Relay (/media/)"]
  Worker["worker-ffmpeg (optional)"]
  PG[("PostgreSQL")]
  Plugins["Out-of-Process ConnectRPC Plugins"]

  Clients -->|"Public API (v1)"| Core
  Clients -->|"Signed /media/ tickets"| Relay
  Relay -->|"RelayControlService (v1)"| Core
  Worker -->|"Internal /media/ origin"| Relay
  OpsUI -->|"Read-only OpsService (v1)"| Core
  Core --> PG
  Core -->|"Plugin Contracts (v1)"| Plugins
```

## Component Boundaries

- **Core server:** Owns the canonical media graph, library sync engine, SmartView evaluation, release ranking, playback negotiation, ticket/grant issuance, active revocation, Watch Together state, and resilience controls (circuit breakers, rate limits, caching).
- **Media relay (`media-relay`):** Stateless, provider-agnostic HTTP byte-transport plane serving `/media/streams/{ticket}` and `/media/assets/{ticket}`. Validates short-lived signed tickets, resolves upstream grants via `suyori.relay.v1.RelayControlService` into a bounded LRU cache, subscribes to active cross-replica revocations, and renews expired grants transparently without depending on Core crates or PostgreSQL.
- **Plugins:** Out-of-process ConnectRPC services acting as thin protocol or API mediators. Plugins declare their capabilities and translate external providers into canonical messages; they do not enforce core business policies.
- **Shared client core & design system:** [`client-core`](https://github.com/suyori-project/client-core) provides shared Rust client logic (PKCE, offline progress queues, Watch Together clock math, capability presets) and Kotlin/UniFFI bindings used by Android capability export. Viewer clients (`client-web`, `client-desktop`, `client-android`) share the visual tokens and UX standards defined in [Design System & UX Standards](../design/README.md).
- **Standalone Ops UI:** Deployed independently from viewer clients and reads exclusively from the isolated `OpsService` API bound to `server.ops_listen`.
- **Optional workers, operator & bridges:** Media remuxing/transcoding (`worker-ffmpeg`, fetching input exclusively from `media-relay`), Kubernetes CRD reconciliation (`operator`), and compatibility bridges (`bridge-jellyfin`, `bridge-webdav`) run as separate optional repositories so the core server remains free of FFmpeg or legacy protocol dependencies.
