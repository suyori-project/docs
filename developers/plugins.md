# Writing Plugins

Suyori plugins are independent out-of-process RPC services speaking Protobuf/ConnectRPC contracts from [`suyori-project/contracts`](https://github.com/suyori-project/contracts). Because communication happens over standard HTTP/Protobuf and the contracts are dual-licensed `MIT OR Apache-2.0`, plugins can be written in any language and distributed under any license.

## Required Interface

Every plugin implements `suyori.plugin.v1.PluginService` ([`plugin.proto`](https://github.com/suyori-project/contracts/blob/main/proto/suyori/plugin/v1/plugin.proto)):

- `GetManifest` — plugin ID, SemVer version, contract version, implemented categories, and egress host hints.
- `HealthCheck` — upstream reachability and status details.
- `ValidateConfig` — startup and reload validation for plugin-specific YAML config.
- `GetRateLimitStatus` — quota visibility so the core server can pace requests cleanly.

Alongside `PluginService`, implement one or more category services under `proto/suyori/plugin/v1/` (such as `Identity`, `Library`, `Metadata`, `Mapping`, `Catalog`, `Recommendation`, `Indexer`, `ReleaseIntelligence`, `Source`, `Storage`, `Subtitles`, `PlaybackEnrichment`, `PlaybackTransform`, `Notifications`, `Presence`, or `ImportExport`).

## Authoring Practices

- Keep plugins thin: translate external protocols into canonical contract messages and report accurate capability flags rather than implementing sync, ranking, or retry policies locally.
- Load credentials from mounted files and verify TLS certificates strictly.
- Declare minimal egress hosts in `GetManifest` so operators can apply narrow network policies.
