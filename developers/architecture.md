# Architecture Overview

*Design specification — implementation and end-to-end verification in progress.*

Suyori splits responsibilities across independent repositories connected by versioned Protobuf/ConnectRPC contracts in [`suyori-project/contracts`](https://github.com/suyori-project/contracts).

```mermaid
flowchart LR
  Clients["Clients (Web, Desktop, Android, Bridges)"]
  OpsUI["Standalone Ops UI"]
  Core["Core Server"]
  PG[("PostgreSQL")]
  Plugins["Out-of-Process ConnectRPC Plugins"]

  Clients -->|"Public API (v1)"| Core
  OpsUI -->|"Read-only OpsService (v1)"| Core
  Core --> PG
  Core -->|"Plugin Contracts (v1)"| Plugins
```

## Component Boundaries

- **Core server:** Owns the canonical media graph, library sync engine, SmartView evaluation, release ranking, playback negotiation, Watch Together state, and resilience controls (circuit breakers, rate limits, caching).
- **Plugins:** Out-of-process RPC services acting as thin protocol or API mediators. Plugins declare their capabilities and translate external providers into canonical messages; they do not enforce core business policies.
- **Shared client core & design system:** [`client-core`](https://github.com/suyori-project/client-core) provides shared Rust client logic (PKCE, offline progress queues, Watch Together clock math, capability presets). Native UniFFI mobile bindings and WebAssembly browser bindings are planned post-Milestone 1. Viewer clients (`client-web`, `client-desktop`, `client-android`) share the visual tokens and UX standards defined in [Design System & UX Standards](../design/README.md).
- **Standalone Ops UI:** Deployed independently from viewer clients and reads exclusively from the isolated `OpsService` API.
- **Optional workers & bridges:** Media remuxing/transcoding (`worker-ffmpeg`), Kubernetes CRD reconciliation (`operator`), and legacy player bridges (`bridge-jellyfin`, `bridge-webdav`) run as separate optional repositories so the core server remains free of FFmpeg or legacy protocol dependencies. These extensions are pre-alpha and paused pending Milestone 1.
