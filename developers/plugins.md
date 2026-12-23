# Writing Plugins

Suyori plugins are independent out-of-process ConnectRPC services speaking the frozen [`suyori-project/contracts v1.0.0`](https://github.com/suyori-project/contracts/releases/tag/v1.0.0) definitions. Because communication runs over standard HTTP/Protobuf (`application/proto` and `application/json`) and the contracts and official SDKs are dual-licensed `MIT OR Apache-2.0`, plugins can be written in any language and distributed under any license.

## Required Interface

Every plugin implements `suyori.plugin.v1.PluginService` ([`plugin.proto`](https://github.com/suyori-project/contracts/blob/v1.0.0/proto/suyori/plugin/v1/plugin.proto)):

- `GetManifest` — plugin ID, SemVer version, contract version, implemented categories, and egress host hints.
- `HealthCheck` — upstream reachability and runtime dependency readiness (fail closed when required binaries or upstreams are unavailable).
- `ValidateConfig` — startup and reload validation for plugin-specific YAML config.
- `GetRateLimitStatus` — quota visibility so Core can pace requests.

Alongside `PluginService`, implement one or more category services defined under [`proto/suyori/plugin/v1/`](https://github.com/suyori-project/contracts/tree/v1.0.0/proto/suyori/plugin/v1):

- Identity (`identity.proto`)
- Library & Import/Export (`library.proto`)
- Metadata (`metadata.proto`) & Mapping (`mapping.proto`)
- Catalog & Recommendation (`catalog.proto`)
- Indexer (`indexer.proto`) & Release Intelligence (`release_intel.proto`)
- Source & Storage (`source.proto`)
- Subtitles, Playback Enrichment & Playback Transform (`playback.proto`)
- Notifications & Presence (`social.proto`)

## Official SDKs

All four official SDKs commit pre-generated v1 bindings (no local `protoc` or `buf` required) and provide manifest builders, redacted `file://` secret readers, HTTP/ConnectRPC servers, and conformance test harnesses.

| Language | Repository | Wire & Conformance Coverage |
|---|---|---|
| Rust | [`suyori-project/sdk-rust`](https://github.com/suyori-project/sdk-rust) | Production SDK powering Core and official Rust plugins. Precompiled `FileDescriptorSet`, Axum server, `assert_plugin_conformance` + media fixture checks. |
| Go | [`suyori-project/sdk-go`](https://github.com/suyori-project/sdk-go) | Binary `application/proto` and JSON ConnectRPC over HTTP/1.1 and `h2c`, 16-category conformance probes (`AssertPluginConformance`), typed Public/Ops clients. |
| TypeScript | [`suyori-project/sdk-ts`](https://github.com/suyori-project/sdk-ts) | Zero runtime dependencies, Fetch and Node adapters, binary `application/proto` and JSON unary RPCs, `assertPluginConformance`. Streaming RPCs are typed in contracts but not yet wrapped by `createSuyoriClient`. |
| Python | [`suyori-project/sdk-python`](https://github.com/suyori-project/sdk-python) | Python 3.11+ stdlib-only, threaded `PluginServer` + `PluginASGIApp`, binary `application/proto` and JSON unary RPCs, bounded chunked transfer decoding, `assert_plugin_conformance(use_proto=True)`. |

### Rust (`sdk-rust`)

Implement `PluginLifecycle` and mount your category services with `PluginServer`. Use `assert_plugin_conformance` (or `assert_plugin_conformance_with_media` for source, enrichment, and transform plugins):

```rust
use suyori_plugin_sdk::suyori_contracts::suyori::common::v1::MediaDomain;
use suyori_plugin_sdk::suyori_contracts::suyori::plugin::v1::{PluginCategory, PluginManifest};
use suyori_plugin_sdk::{HealthReport, ManifestBuilder, PluginLifecycle, PluginServer};

struct MyPlugin {
    manifest: PluginManifest,
}

impl PluginLifecycle for MyPlugin {
    fn manifest(&self) -> &PluginManifest {
        &self.manifest
    }

    async fn health_check(&self) -> HealthReport {
        HealthReport::healthy("ok")
    }
}
```

### Go (`sdk-go`)

Install with `go get github.com/suyori-project/sdk-go`, implement `plugin.Lifecycle`, register generated `pluginv1connect` handlers on `plugin.NewServer`, and verify with `conformance.AssertPluginConformance`:

```go
manifest, err := plugin.NewManifestBuilder("example-meta", "Example Metadata", "0.1.0", "MIT OR Apache-2.0").
	Category(pluginv1.PluginCategory_PLUGIN_CATEGORY_METADATA).
	Domain(commonv1.MediaDomain_MEDIA_DOMAIN_ANIME).
	Build()
if err != nil {
	log.Fatal(err)
}

srv := plugin.NewServer(&myPlugin{manifest: manifest})
// Register category handlers via srv.Handle(pluginv1connect.NewMetadataPluginServiceHandler(...))
conformance.AssertPluginConformance(t, srv.Handler())
```

### TypeScript (`sdk-ts`)

`@suyori/sdk` works in Node 22+, Bun, Deno, and browsers with zero runtime dependencies. Pass `createPluginFetchHandler` directly to `assertPluginConformance` to verify both `application/proto` and `application/json`:

```ts
import {
  HealthReport,
  ManifestBuilder,
  assertPluginConformance,
  createPluginFetchHandler,
  readSecretFile,
} from "@suyori/sdk";

const apiToken = await readSecretFile("file:///run/secrets/plugin_token");
void apiToken;

const manifest = new ManifestBuilder({
  id: "example-metadata",
  name: "Example Metadata Plugin",
  version: "0.1.0",
  licenseSpdx: "MIT OR Apache-2.0",
})
  .category("PLUGIN_CATEGORY_METADATA")
  .domain("MEDIA_DOMAIN_ANIME")
  .egressHost("api.example.com")
  .build();

const handler = createPluginFetchHandler({
  manifest: () => manifest,
  healthCheck: () => HealthReport.healthy("ok"),
});

await assertPluginConformance(handler);
```

### Python (`sdk-python`)

Requires Python 3.11+. Implement `PluginLifecycle`, register category RPCs on `PluginServer` (or expose `server.asgi_app`), and test both JSON and binary Protobuf wire modes:

```python
from suyori_sdk import (
    HealthReport,
    ManifestBuilder,
    MediaDomain,
    PluginCategory,
    PluginLifecycle,
    PluginServer,
    assert_plugin_conformance,
)

class ExampleMetadataPlugin(PluginLifecycle):
    def __init__(self) -> None:
        self._manifest = (
            ManifestBuilder("example-metadata", "Example Metadata", "0.1.0", "MIT OR Apache-2.0")
            .category(PluginCategory.METADATA)
            .domain(MediaDomain.ANIME)
            .egress_host("api.example.invalid")
            .build()
        )

    def manifest(self):
        return self._manifest

    def health_check(self) -> HealthReport:
        return HealthReport.healthy("ok")

plugin = ExampleMetadataPlugin()
with PluginServer(plugin, host="127.0.0.1", port=0) as server:
    server.register_rpc(
        "suyori.plugin.v1.MetadataPluginService",
        "GetMetadataCapabilities",
        lambda _req: {
            "capabilities": {
                "supportedDomains": [MediaDomain.ANIME.value],
                "supportsSearch": True,
            }
        },
    )
    assert_plugin_conformance(server.base_url)
    assert_plugin_conformance(server.base_url, use_proto=True)
```

## Capability Declarations (`v1.1`)

Additive `v1.1` fields let plugins declare identity namespaces, hash algorithms, and scoping rules so Core stays completely provider-agnostic without hardcoded alias tables or plugin-ID assumptions:

| Message / Field | Purpose |
|---|---|
| `LibraryCapabilities.native_id_provider` | Primary external ID namespace owned by a library/tracker plugin |
| `LibraryCapabilities.supported_id_providers` | External ID namespaces accepted by the library plugin |
| `MetadataCapabilities.native_id_provider` | Primary external ID namespace owned by a metadata plugin |
| `RecommendationCapabilities.supported_seed_id_providers` | External ID namespaces accepted as recommendation seeds |
| `SubtitleCapabilities.supported_hash_algorithms` | File hash algorithms accepted in `SearchSubtitlesRequest.file_hashes` |
| `ExternalId.globally_unique_episode_id` | Marks episode IDs that are globally unique across entries rather than entry-scoped |

Human-readable display names are surfaced via `TrackerLinkSummary.plugin_display_name` and `SyncConflict.plugin_display_name`. Client playback capabilities add `supports_webgpu`, `supplemental_video_codecs`, `supplemental_audio_codecs`, `supported_subtitle_renderers`, and `supports_tone_mapping` on `ClientCapabilities`. See [`suyori-project/contracts` `CHANGELOG.md`](https://github.com/suyori-project/contracts/blob/main/CHANGELOG.md) and the authoritative `.proto` definitions for exact field numbers and types.

`SourceCapabilities.supports_direct_redirect` and `ResolveStreamRequest.prefer_direct_redirect` are deprecated in `v1.1`; Core delivers all streams and assets through `media-relay` (`DELIVERY_MODE_DIRECT_STREAM`).

## Authoring Practices

- Keep plugins thin: translate external protocols into canonical contract messages and report accurate capability flags rather than implementing sync, ranking, or retry policies locally.
- Follow provider-agnostic conformance rules: never expect Core, `media-relay`, `worker-ffmpeg`, or clients to recognize concrete plugin IDs, strip ID prefixes, or allowlist provider CDN domains. Declare supported ID namespaces, hash algorithms, and human-readable display names directly through contract capabilities.
- Load credentials from mounted `file://` secrets and verify TLS certificates strictly.
- Declare minimal egress hosts in `GetManifest` so operators can enforce narrow network policies.
- Verify real upstream payload schemas, pagination, rate-limit/`Retry-After` handling, error codes, and declared category RPCs in automated tests before releasing.
- Use each SDK's contract sync script (`sync-contracts.sh`, `generate.sh`, `generate.mjs`, `generate.py`) against a tagged `suyori-project/contracts` checkout when updating generated code.
