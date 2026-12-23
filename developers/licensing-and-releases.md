# Licensing & Releases

## Repository Licensing Matrix

| Component | License |
|---|---|
| `contracts`, official `sdk-*` (`sdk-rust`, `sdk-go`, `sdk-ts`, `sdk-python`), `client-core`, `docs` | `MIT OR Apache-2.0` |
| `core`, `client-web`, `ops-ui`, official service plugins, `worker-ffmpeg`, `bridge-*`, `plugin-runner` | `AGPL-3.0-or-later` |
| `client-desktop`, `client-android` | `GPL-3.0-or-later` |
| `operator`, `deploy`, `cli`, `.github` | `Apache-2.0` |

## Independent Plugins & Binary Audits

- Permissively licensed contracts and SDKs intentionally support independently developed third-party plugins and clients communicating over out-of-process RPC under their own licenses. Legal independence always depends on how an individual integration interacts with the wider application.
- `libmpv` defaults to `GPL-2.0-or-later` (LGPL builds require disabling GPL features), and `FFmpeg` licensing depends on build configuration. Before distributing binaries for `client-desktop`, `client-android`, or `worker-ffmpeg`, audit the linked libraries, preserve license notices, and update `THIRD_PARTY_NOTICES.md`.

## Cross-Repository Release Coordination

- `contracts` is frozen at [`v1.0.0`](https://github.com/suyori-project/contracts/releases/tag/v1.0.0) with strict `buf breaking` enforcement. Additive changes within `v1` allow the server, clients, and plugins to ship independently; breaking changes require a new major version (`v2`).
- [`suyori-project/deploy`](https://github.com/suyori-project/deploy) maintains [`bom/v1.yaml`](https://github.com/suyori-project/deploy/blob/main/bom/v1.yaml), pinning source revisions, licenses, and published image digests across public repositories.
- Shared reusable workflows in [`suyori-project/.github`](https://github.com/suyori-project/.github) standardize multi-arch OCI publishing (`reusable-oci-image.yml`), documentation checks (`reusable-docs.yml`), and repository hygiene (`reusable-public-hygiene.yml`).
