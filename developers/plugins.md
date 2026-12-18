# Writing Plugins

*Pre-release (`0.x`) — v1 contracts are not yet frozen until Milestone 1 is verified end-to-end.*

Suyori plugins are independent out-of-process RPC services speaking Protobuf/ConnectRPC contracts from [`suyori-project/contracts`](https://github.com/suyori-project/contracts). Because communication happens over standard HTTP/Protobuf and the contracts and SDKs are dual-licensed `MIT OR Apache-2.0`, plugins can be written in any language and distributed under any license.

## SDK Status

- **Rust (`active`):** [`suyori-project/sdk-rust`](https://github.com/suyori-project/sdk-rust) — generated ConnectRPC/Protobuf bindings (`suyori-contracts`), plugin server runtime, and conformance helpers. Primary SDK used by Milestone 1 plugins.
- **Go (`pre-alpha, paused`):** [`suyori-project/sdk-go`](https://github.com/suyori-project/sdk-go) — generated ConnectRPC/Protobuf bindings and base conformance helpers; paused pending Milestone 1 and v1 contract freeze.
- **TypeScript (`pre-alpha, paused`):** [`suyori-project/sdk-ts`](https://github.com/suyori-project/sdk-ts) — currently ConnectRPC JSON-only (not yet wire-compatible with `core`'s binary `application/proto` plugin calls); paused pending Milestone 1.
- **Python (`pre-alpha, paused`):** [`suyori-project/sdk-python`](https://github.com/suyori-project/sdk-python) — partial JSON-only prototype (not yet wire-compatible with `core`'s binary `application/proto` plugin calls); paused pending Milestone 1.

## Required Interface

Every plugin implements `suyori.plugin.v1.PluginService` ([`plugin.proto`](https://github.com/suyori-project/contracts/blob/main/proto/suyori/plugin/v1/plugin.proto)):

- `GetManifest` — plugin ID, SemVer version, contract version, implemented categories, and egress host hints.
- `HealthCheck` — upstream reachability and runtime dependency readiness (fail closed when required binaries or upstreams are unavailable).
- `ValidateConfig` — startup and reload validation for plugin-specific YAML config.
- `GetRateLimitStatus` — quota visibility so the core server can pace requests cleanly.

Alongside `PluginService`, implement one or more category services under `proto/suyori/plugin/v1/` (`Identity`, `Library`, `Metadata`, `Mapping`, `Catalog`, `Recommendation`, `Indexer`, `ReleaseIntelligence`, `Source`, `Storage`, `Subtitles`, `PlaybackEnrichment`, `PlaybackTransform`, `Notifications`, `Presence`, or `ImportExport`).

## Authoring Practices

- Keep plugins thin: translate external protocols into canonical contract messages and report accurate capability flags rather than implementing sync, ranking, or retry policies locally.
- Load credentials from mounted `file://` secrets and verify TLS certificates strictly.
- Verify real provider payload schemas, pagination, error codes, and declared category RPCs in automated tests before releasing.
- Declare minimal egress hosts in `GetManifest` so operators can apply narrow network policies.
