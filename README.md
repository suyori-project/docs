# Suyori Documentation

> **Pre-alpha status:** Suyori is under active development and not yet ready for production deployment. Current work focuses on delivering a verified end-to-end Anime vertical slice before unpausing broader features. Track live progress on the [Suyori Roadmap](https://github.com/orgs/suyori-project/projects/1).

Documentation for [Suyori](https://github.com/suyori-project) users, operators, and plugin or client developers.

## For Users
- [Getting Started](./getting-started.md) — What Suyori does, how libraries are organized, and current component maturity.

## For Operators
- [Configuration & Deployment](./operators/configuration.md) — Declarative config files, secrets, storage backends, and backups.
- [Catalogs, SmartViews & Shelves](./operators/smart-views.md) — Customizing discovery and home screens declaratively.

## For Developers & Plugin Authors
- [Architecture Overview](./developers/architecture.md) — Component boundaries and how services interact.
- [Sync & Playback Design](./developers/sync-and-playback.md) — Library synchronization semantics and playback negotiation.
- [Design System & UX Standards](./design/README.md) — Shared Dark Cinema design tokens ([`design/tokens.json`](./design/tokens.json)), product UX rules, and multi-viewport visual acceptance criteria.
- [Writing Plugins](./developers/plugins.md) — Building independent plugins against `suyori-project/contracts`.
- [Licensing & Releases](./developers/licensing-and-releases.md) — Repository licensing, third-party notices, and release coordination.

For contribution guidelines, see [CONTRIBUTING.md](https://github.com/suyori-project/.github/blob/main/CONTRIBUTING.md).
