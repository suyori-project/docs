# Writing Plugins

Suyori plugins are independent out-of-process RPC services speaking Protobuf/ConnectRPC contracts from [`suyori-project/contracts`](https://github.com/suyori-project/contracts). Because communication happens over standard HTTP/Protobuf and the contracts and SDKs are dual-licensed `MIT OR Apache-2.0`, plugins can be written in any language and distributed under any license.

## Official SDKs

- Rust: [`suyori-project/sdk-rust`](https://github.com/suyori-project/sdk-rust) (`suyori-contracts`, `suyori-plugin-sdk`, conformance harness)
- Go: [`suyori-project/sdk-go`](https://github.com/suyori-project/sdk-go) (pre-generated ConnectRPC/Protobuf bindings, lifecycle server, conformance harness)
- TypeScript: [`suyori-project/sdk-ts`](https://github.com/suyori-project/sdk-ts) (`@suyori/sdk`, zero-dependency Fetch/Web Crypto client and plugin helpers)
- Python: [`suyori-project/sdk-python`](https://github.com/suyori-project/sdk-python) (`suyori-sdk`, stdlib-only plugin server, clients, and conformance harness)

## Required Interface

Every plugin implements `suyori.plugin.v1.PluginService` ([`plugin.proto`](https://github.com/suyori-project/contracts/blob/main/proto/suyori/plugin/v1/plugin.proto)):

- `GetManifest` — plugin ID, SemVer version, contract version, implemented categories, and egress host hints.
- `HealthCheck` — upstream reachability and status details.
- `ValidateConfig` — startup and reload validation for plugin-specific YAML config.
- `GetRateLimitStatus` — quota visibility so the core server can pace requests cleanly.

Alongside `PluginService`, implement one or more category services under `proto/suyori/plugin/v1/` (`Identity`, `Library`, `Metadata`, `Mapping`, `Catalog`, `Recommendation`, `Indexer`, `ReleaseIntelligence`, `Source`, `Storage`, `Subtitles`, `PlaybackEnrichment`, `PlaybackTransform`, `Notifications`, `Presence`, or `ImportExport`).

## Authoring Practices

- Keep plugins thin: translate external protocols into canonical contract messages and report accurate capability flags rather than implementing sync, ranking, or retry policies locally.
- Load credentials from mounted `file://` secrets and verify TLS certificates strictly.
- Run the SDK's plugin conformance check in tests before releasing.
- Declare minimal egress hosts in `GetManifest` so operators can apply narrow network policies.
