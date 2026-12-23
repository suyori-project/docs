# Licensing & Releases

## Repository Licensing Matrix

| Component | License |
|---|---|
| `contracts`, official `sdk-*` (`sdk-rust`, `sdk-go`, `sdk-ts`, `sdk-python`), `client-core`, `docs` | `MIT OR Apache-2.0` |
| `core`, `media-relay`, `client-web`, `ops-ui`, official service plugins, `worker-ffmpeg`, `bridge-*`, `plugin-runner` | `AGPL-3.0-or-later` |
| `client-desktop`, `client-android` | `GPL-3.0-or-later` |
| `operator`, `deploy`, `cli`, `.github` | `Apache-2.0` |

## Independent Plugins & Binary Audits

- Permissively licensed contracts and SDKs intentionally support independently developed third-party plugins and clients communicating over out-of-process RPC under their own licenses. Legal independence always depends on how an individual integration interacts with the wider application.
- `libmpv` defaults to `GPL-2.0-or-later` (LGPL builds require disabling GPL features), and `FFmpeg` licensing depends on build configuration. Before distributing binaries for `client-desktop`, `client-android`, or `worker-ffmpeg`, audit the linked libraries, preserve license notices, and update `THIRD_PARTY_NOTICES.md`.
- `client-web` self-hosts WebGPU playback assets rather than fetching from third-party CDNs: WebGPU-Player engine (`MIT`), Mediabunny demuxer (`MPL-2.0`), Dolby Vision RPU parser (`MIT`), WGSL shader passes (`Anime4K`, `NVIDIA Image Scaling`, `catmull-rom`, `sharpen`, `smooth-motion` under `MIT`), and supplemental WebAssembly decoder packages (`FFmpeg` and `libdcadec` under `LGPL-2.1-or-later`, `libaom` under `BSD-2-Clause`). When redistributing `client-web` builds, keep the license texts and `SOURCE.txt` corresponding-source references served under `/webgpu-player/wgpud/` alongside `/licenses.md`; see [`client-web/THIRD_PARTY_NOTICES.md`](https://github.com/suyori-project/client-web/blob/main/THIRD_PARTY_NOTICES.md).
- `media-relay` is licensed under `AGPL-3.0-or-later` and ships a distroless container image with dependency licenses audited in CI via `cargo-deny`; see [`media-relay/THIRD_PARTY_NOTICES.md`](https://github.com/suyori-project/media-relay/blob/main/THIRD_PARTY_NOTICES.md).

## Cross-Repository Release Coordination

- `contracts` is frozen at [`v1.0.0`](https://github.com/suyori-project/contracts/releases/tag/v1.0.0) with strict `buf breaking` enforcement. Additive changes within `v1` allow the server, clients, and plugins to ship independently; breaking changes require a new major version (`v2`).
- [`suyori-project/deploy`](https://github.com/suyori-project/deploy) maintains [`bom/v1.yaml`](https://github.com/suyori-project/deploy/blob/main/bom/v1.yaml), pinning source revisions, licenses, and published image digests across public repositories.
- Shared reusable workflows in [`suyori-project/.github`](https://github.com/suyori-project/.github) standardize multi-arch OCI publishing (`reusable-oci-image.yml`), documentation checks (`reusable-docs.yml`), and repository hygiene (`reusable-public-hygiene.yml`).
