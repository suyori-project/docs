# Suyori Documentation

Suyori is a self-hosted media platform that separates your personal watch library from where media files live. The v1 wire contracts are frozen at [`contracts v1.0.0`](https://github.com/suyori-project/contracts/releases/tag/v1.0.0), and the core stack, clients, and compatibility suites are verified through automated container and browser checks. Track ongoing releases and open items on the [Suyori Roadmap](https://github.com/orgs/suyori-project/projects/1).

Documentation is organized by audience:

## For Users
- [Getting Started](./getting-started.md) — Installing and connecting Web, Desktop, and Android/TV clients, WebGPU browser playback and shaders, shortcuts, tracker sync, Watch Together, and current component maturity.

## For Operators
- [Configuration & Deployment](./operators/configuration.md) — Docker Compose, Kubernetes (Kustomize, Helm, and operator CRDs), deploying and scaling `media-relay`, declarative YAML configs, secrets, OIDC/SCIM, network isolation, backups, observability, and upgrading from `v1.0.0` to `v1.1.0`.
- [Catalogs, SmartViews & Shelves](./operators/smart-views.md) — Defining discovery feeds, reusable queries, and screen layouts declaratively.

## For Developers & Plugin Authors
- [Architecture Overview](./developers/architecture.md) — Component boundaries, API surfaces, `media-relay` transport plane, and service interactions.
- [Writing Plugins](./developers/plugins.md) — Building and conformance-testing plugins in Rust, Go, TypeScript, and Python against `contracts` (`v1.0.0` and additive `v1.1` capabilities).
- [Sync & Playback Design](./developers/sync-and-playback.md) — Library synchronization semantics, server-mediated `/media/` delivery, and playback negotiation.
- [Design System & UX Standards](./design/README.md) — Shared Dark Cinema design tokens ([`design/tokens.json`](./design/tokens.json)), UX standards, and multi-viewport acceptance criteria.
- [Licensing & Releases](./developers/licensing-and-releases.md) — Repository licensing, third-party notices, and release coordination.

For contribution guidelines, see [CONTRIBUTING.md](https://github.com/suyori-project/.github/blob/main/CONTRIBUTING.md).
