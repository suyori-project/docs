# Licensing & Releases

## Repository Licensing Matrix

| Component | License |
|---|---|
| `contracts`, official `sdk-*`, `client-core`, `docs` | `MIT OR Apache-2.0` |
| `core`, `client-web`, `ops-ui`, official service plugins, `worker-ffmpeg`, `bridge-*`, `plugin-runner` | `AGPL-3.0-or-later` |
| `client-desktop`, `client-android` | `GPL-3.0-or-later` |
| `operator`, `deploy`, `cli`, `.github` | `Apache-2.0` |

## Independent Plugins & Binary Audits

- Permissively licensed contracts and SDKs intentionally support independently developed third-party plugins and clients communicating over out-of-process RPC under their own licenses. Legal independence always depends on how an individual integration interacts with the wider application.
- `libmpv` defaults to `GPL-2.0-or-later` (LGPL builds require disabling GPL features), and `FFmpeg` licensing depends on build configuration. Before distributing binaries for `client-desktop`, `client-android`, or `worker-ffmpeg`, audit the linked libraries, preserve license notices, and update `THIRD_PARTY_NOTICES.md`.

## Cross-Repository Release Coordination

- `contracts` follows SemVer; additive changes within `v1` allow the server, clients, and plugins to ship independently without lockstep releases.
- Breaking wire or schema changes create a new major version (`v2`) checked by `buf breaking`.
- The `deploy` repository will publish tested release compatibility matrices (BOMs) pinning known-good component versions for Helm, Kustomize, and Docker Compose upgrades.
