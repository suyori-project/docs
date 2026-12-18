# Getting Started

> **Pre-alpha:** Suyori does not yet have a production-ready release. Active development is focused on Milestone 1: a verified multi-user Anime deployment with OIDC login, PostgreSQL persistence across restarts, bidirectional AniList sync, and browser playback. Follow live progress on the [Suyori Roadmap](https://github.com/orgs/suyori-project/projects/1).

Suyori is a self-hosted media platform designed to separate your personal watch library from where media files live.

## How Suyori Organizes Media

Anime, TV shows, and movies are maintained as three distinct domains:

- **Anime** uses entry-based organization matching AniList and AniDB. Each season, cour, OVA, special, and anime film is its own entry linked by prequel and sequel relationships rather than forced into mismatched multi-season numbering.
- **Shows** cover non-anime series using standard season and episode ordering.
- **Movies** cover standalone non-anime films.

## Component Maturity

| Area | Repositories | Current Status |
|---|---|---|
| Contracts & Rust SDK | [`contracts`](https://github.com/suyori-project/contracts), [`sdk-rust`](https://github.com/suyori-project/sdk-rust) | Pre-release (`0.x`), unfrozen while Milestone 1 semantics are finalized |
| Core Stack (Active — Milestone 1) | [`core`](https://github.com/suyori-project/core), [`plugin-runner`](https://github.com/suyori-project/plugin-runner), [`client-web`](https://github.com/suyori-project/client-web), [`ops-ui`](https://github.com/suyori-project/ops-ui), [`deploy`](https://github.com/suyori-project/deploy), [`cli`](https://github.com/suyori-project/cli) | Active development — PostgreSQL persistence, OIDC/session isolation, browser playback, and container E2E are in progress |
| Anime Plugins (Active — Milestone 1) | `plugin-identity-oidc`, `plugin-library-anilist`, `plugin-metadata-anilist`, `plugin-metadata-anidb`, `plugin-mapping-ids`, `plugin-intel-rules`, `plugin-source-http`, `plugin-storage-local` | Active development — protocol hardening and live integration in progress |
| Native Clients & Bridges | [`client-core`](https://github.com/suyori-project/client-core), [`client-desktop`](https://github.com/suyori-project/client-desktop), [`client-android`](https://github.com/suyori-project/client-android), [`bridge-jellyfin`](https://github.com/suyori-project/bridge-jellyfin), [`bridge-webdav`](https://github.com/suyori-project/bridge-webdav) | Pre-alpha prototypes — paused pending Milestone 1 |
| Transcoding, Operator & Additional SDKs/Plugins | [`worker-ffmpeg`](https://github.com/suyori-project/worker-ffmpeg), [`operator`](https://github.com/suyori-project/operator), `sdk-go`, `sdk-ts`, `sdk-python`, Movies/Shows/Usenet/Social plugins | Pre-alpha / experimental — paused pending Milestone 1 |

If you are evaluating Suyori's deployment model, continue to [Configuration & Deployment](./operators/configuration.md). If you want to build plugins or contribute, start with [Architecture Overview](./developers/architecture.md) or the [Suyori Roadmap](https://github.com/orgs/suyori-project/projects/1).
