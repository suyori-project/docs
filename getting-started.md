# Getting Started

Suyori is a self-hosted media platform designed to separate your personal watch library from where media files live.

## How Suyori Organizes Media

Anime, TV shows, and movies are maintained as three distinct domains:

- **Anime** uses entry-based organization matching AniList and AniDB. Each season, cour, OVA, special, and anime film is its own entry linked by prequel and sequel relationships rather than forced into mismatched multi-season numbering.
- **Shows** cover non-anime series using standard season and episode ordering.
- **Movies** cover standalone non-anime films.

## What Is Available Today

Suyori is currently in early development:

- Published now: v1 wire contracts and configuration schemas in [`suyori-project/contracts`](https://github.com/suyori-project/contracts) and design documentation in this repository.
- In progress: the core server, initial plugins, browser client, and standalone diagnostics dashboard.
- Planned next: native desktop and Android clients, Watch Together, optional hardware-accelerated transcoding workers, a Kubernetes operator, and third-party player bridges.

If you plan to deploy Suyori once releases begin, continue to [Configuration & Deployment](./operators/configuration.md). If you want to build plugins or clients, start with [Architecture Overview](./developers/architecture.md).
