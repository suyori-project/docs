# Getting Started

Suyori is a self-hosted media platform designed to separate your personal watch library from where media files live.

## How Suyori Organizes Media

Anime, TV shows, and movies are maintained as three distinct domains:

- **Anime** uses entry-based organization matching AniList and AniDB. Each season, cour, OVA, special, and anime film is its own entry linked by prequel and sequel relationships rather than forced into mismatched multi-season numbering.
- **Shows** cover non-anime series using standard season and episode ordering.
- **Movies** cover standalone non-anime films.

## Components

- **Server & Tooling**: [`core`](https://github.com/suyori-project/core), [`cli`](https://github.com/suyori-project/cli), [`ops-ui`](https://github.com/suyori-project/ops-ui) (read-only diagnostics), [`plugin-runner`](https://github.com/suyori-project/plugin-runner), [`operator`](https://github.com/suyori-project/operator) (Kubernetes CRDs), and [`deploy`](https://github.com/suyori-project/deploy) (Compose, Kustomize, Helm, and release BOMs).
- **Clients**: [`client-web`](https://github.com/suyori-project/client-web) (browser), [`client-desktop`](https://github.com/suyori-project/client-desktop) (Linux Wayland and Windows with GPU-composited `libmpv`), and [`client-android`](https://github.com/suyori-project/client-android) (Android and Android TV).
- **Optional Extensions**: [`worker-ffmpeg`](https://github.com/suyori-project/worker-ffmpeg) for remuxing and hardware-accelerated transcoding, stateless [`bridge-jellyfin`](https://github.com/suyori-project/bridge-jellyfin) and [`bridge-webdav`](https://github.com/suyori-project/bridge-webdav) adapters, and 21 official public plugins across identity, libraries, metadata, ID mapping, indexers, release rules, sources, storage, subtitles, skip segments, webhooks, and presence.

If you are deploying Suyori, continue to [Configuration & Deployment](./operators/configuration.md). If you want to build plugins or clients, start with [Architecture Overview](./developers/architecture.md) or [Writing Plugins](./developers/plugins.md).
