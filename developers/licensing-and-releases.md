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

- `contracts` is currently in pre-release (`0.x`) and unfrozen until Milestone 1 passes end-to-end verification. Once `v1.0.0` is tagged, additive changes within `v1` will allow the server, clients, and plugins to ship independently, and breaking changes will require a new major version (`v2`) enforced by `buf breaking`.
- [`suyori-project/deploy`](https://github.com/suyori-project/deploy) maintains the `bom/v1.yaml` compatibility matrix pinning revisions, licenses, and expected image names across public repositories.
- A reusable multi-arch OCI publishing workflow ([`reusable-oci-image.yml`](https://github.com/suyori-project/.github/blob/main/.github/workflows/reusable-oci-image.yml)) exists in `suyori-project/.github`; automated image publishing and attestation will be wired once Milestone 1 container builds and integration tests pass.
