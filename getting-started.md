# Getting Started

Suyori separates your personal watch library from where media files live, so you can browse, sync progress, and play media across browser, desktop, mobile, and TV clients against a single self-hosted server.

## How Suyori Organizes Media

Anime, TV shows, and movies remain three distinct domains:

- Anime uses entry-based organization matching AniList and AniDB. Each season, cour, OVA, special, and anime film is its own entry linked by prequel and sequel relationships rather than forced into mismatched multi-season numbering.
- Shows cover non-anime series using standard season and episode ordering.
- Movies cover standalone non-anime films.

## Installing & Connecting Clients

### Web Client (`client-web`)
Open your server's web address (for example `http://localhost:3000` in the default Compose setup or your HTTPS origin behind a reverse proxy). The web client auto-detects the same-origin server and presents a single **Sign In** action backed by `HttpOnly`, `SameSite=Lax` session cookies.

In WebGPU-capable browsers, `client-web` plays media through the self-hosted WebGPU playback engine with WebCodecs hardware decoding, client-side Matroska/MP4/WebM/TS container demuxing, lazy-loaded WebAssembly decoders (including HEVC, AV1, AC-3, E-AC-3, TrueHD, and DTS/DTS-HD MA), JASSUB ASS/SSA subtitles with embedded fonts, chapters, multi-audio switching, and HDR/Dolby Vision tone mapping. All streams and assets are delivered through your server's same-origin `/media/` relay, and decoder/shader assets are self-hosted without third-party CDN requests.

When WebGPU is unavailable or fails to initialize, the player automatically falls back to standard HTML5/MSE playback (and server-side remux/transcode when enabled by your operator).

#### Shader Presets
When the WebGPU player is active, open the player's settings menu to choose an upscaling or post-processing shader preset. Shaders load lazily on demand:

| Preset | Purpose |
|---|---|
| Off | Native output with no extra shader passes |
| Anime4K Balanced | Moderate line restoration and upscaling for animation |
| Anime4K Ultra | Higher-quality multi-pass upscaling for animation (higher GPU cost) |
| Smart Upscale | General-purpose edge-aware upscaling |
| Adaptive Sharpen | Subtle adaptive sharpening without upscaling |
| High-Quality Scaling | Catmull-Rom resampling |
| Light Sharpen | Lightweight sharpening pass |
| Smooth Motion | Frame smoothing pass |

### Desktop Client (`client-desktop`)
The native player runs on Linux Wayland and Windows and composites `libmpv` frames directly inside the GPU scene graph (Wayland DMA-BUF / Vulkan opaque-FD on Linux, shared Direct3D 11 on Windows).

- **Linux (AppImage):** Download `suyori-desktop-linux-x86_64.AppImage` from [Releases](https://github.com/suyori-project/client-desktop/releases), run `chmod +x suyori-desktop-linux-x86_64.AppImage`, and launch it (add `--appimage-extract-and-run` if FUSE is unavailable). Requires Vulkan, EGL, ALSA, Fontconfig, GnuTLS, and the C++ runtime.
- **Linux (Nix):** Run `nix run github:suyori-project/client-desktop`.
- **Windows (portable ZIP):** Download `suyori-desktop-windows-x86_64.zip`, extract it, and open `Suyori/suyori-desktop.exe`. Keep `libmpv-2.dll` beside the executable. Requires 64-bit Windows with Direct3D 11.

Verify downloads with `sha256sum --check SHA256SUMS` and `gh attestation verify <file> -R suyori-project/client-desktop`. Enter your server's HTTPS address on first launch; sign-in opens your system browser via a temporary loopback callback. Use `--ca-file PATH` for a private CA bundle and `--queue-file PATH` to persist pending playback progress across restarts.

### Android & Android TV (`client-android`)
Requires Android 8.0 or later and an HTTPS Suyori server. Download the `arm64-v8a` or universal APK from [Releases](https://github.com/suyori-project/client-android/releases) and compare its SHA-256 hash against `SHA256SUMS`.

Enter your server URL and choose **Find providers**. On phones and tablets, sign in through the browser; on TV, select a provider that supports device codes. Navigate with the D-pad on TV and hold Select to edit a library entry.

Android playback uses Media3 with device decoders, WebVTT/SRT and basic ASS/SSA cues (without embedded fonts or full ASS typesetting), and advertises SDR and stereo output. Pending progress updates are encrypted on device and retried when you reconnect.

## Browsing & Playback

- **Title Details vs. playback:** Clicking any poster card opens Title Details so you can inspect metadata, episode grids, and related entries without starting a stream.
- **Mode-aware Play & Versions:** Under **Profile Settings**, choose how Play, Resume, and episode clicks behave:
  - **Auto-play best match** (default): Clicking Play, Resume, or an episode launches the highest-ranked compatible stream immediately. A compact split-chevron next to the hero Play pill, plus **Versions** in each episode's menu and the player HUD, lets you pick a specific release on demand.
  - **Always choose**: Clicking Play, Resume, or an episode opens the **Stream Selector** directly so you can compare available releases (resolution, HDR/DV, cached state, audio/subtitle tracks, size, and bitrate) before playback starts. Redundant standalone Versions buttons are hidden in this mode.
- **Cinema Player HUD:** Controls auto-hide during playback and reappear on pointer movement, key press, D-pad input, or pause. Timeline markers highlight chapters and AniSkip intro/outro segments with floating Skip Intro / Skip Outro pills and Up Next cards. Technical delivery details (including `FallbackTrace`) live inside **Stats for Nerds** in the player's settings menu.

### Keyboard Shortcuts

| Key | Action |
|---|---|
| `Space` or `K` | Play or pause |
| `Left` / `Right` | Seek backward or forward |
| `Up` / `Down` | Adjust volume (web) |
| `C` | Toggle subtitles |
| `F` | Toggle fullscreen |
| `M` | Mute or unmute (web) |
| `V` | Open stream versions (desktop) |
| `S` | Skip segment (web) or toggle audio/subtitle tracks (desktop) |
| `I` | Toggle Stats for Nerds (desktop) |
| `Esc` | Close overlay, leave fullscreen, or return to title |

## Tracker Sync & Watch Together

Open **Profile Settings** to link external trackers (AniList, MAL, Simkl, or Trakt when enabled on your server) via OAuth. Each profile can have multiple linked trackers, trigger a manual sync, and resolve any conflicting updates by choosing **Keep Local**, **Keep Remote**, or **Keep Merged**.

To watch with others, open the same title and episode, choose **Watch Together**, create a room, and share the room ID. The host controls play, pause, speed, and seeking; guests follow the room clock and can use **Sync Playback** to catch up.

If your server enables playback sharing (such as Discord presence), sharing defaults to off for each profile and can be opted into or revoked under **Profile Settings**.

## Verified Component Maturity

Status below reflects automated CI, container/browser E2E suites in [`suyori-project/deploy`](https://github.com/suyori-project/deploy), and real upstream caveats as of `contracts v1.0.0`.

| Area | Repositories | Status | Notes |
|---|---|---|---|
| Wire Contracts | [`contracts`](https://github.com/suyori-project/contracts) | Frozen (`v1.0.0`) | `v1.0.0` tagged with strict `buf breaking` compatibility enforcement. |
| Official SDKs | [`sdk-rust`](https://github.com/suyori-project/sdk-rust), [`sdk-go`](https://github.com/suyori-project/sdk-go), [`sdk-ts`](https://github.com/suyori-project/sdk-ts), [`sdk-python`](https://github.com/suyori-project/sdk-python) | Ready / Alpha (`0.x`) | `sdk-rust` powers core and official Rust plugins. Go, TS, and Python SDKs pass unit, binary `application/proto` + JSON wire, and conformance tests in CI; see [Writing Plugins](./developers/plugins.md) for current coverage. |
| Core Runtime | [`core`](https://github.com/suyori-project/core), [`media-relay`](https://github.com/suyori-project/media-relay), [`plugin-runner`](https://github.com/suyori-project/plugin-runner), [`ops-ui`](https://github.com/suyori-project/ops-ui), [`cli`](https://github.com/suyori-project/cli), [`deploy`](https://github.com/suyori-project/deploy) | Verified (E2E) | Verified across multi-replica HA Compose, Chromium/Firefox playback, ecosystem, parity, provisioning, portability restore, and kind cluster suites. `media-relay` passes unit and container E2E checks for stateless `/media/` streaming, revocation, and renewal. |
| Viewer Clients | [`client-core`](https://github.com/suyori-project/client-core), [`client-web`](https://github.com/suyori-project/client-web), [`client-desktop`](https://github.com/suyori-project/client-desktop), [`client-android`](https://github.com/suyori-project/client-android) | Verified (E2E) / Pre-alpha | `client-web` passes full browser and multi-viewport visual E2E. `client-desktop` passes Wayland/D3D11 zero-copy compositor probes and native E2E. `client-android` passes capability export in native E2E; on-device Android TV/phone playback remains pre-alpha. |
| Optional Workers & Bridges | [`worker-ffmpeg`](https://github.com/suyori-project/worker-ffmpeg), [`bridge-jellyfin`](https://github.com/suyori-project/bridge-jellyfin), [`bridge-webdav`](https://github.com/suyori-project/bridge-webdav), [`operator`](https://github.com/suyori-project/operator) | Verified (E2E) / Pre-alpha | Worker remux/audio conversion, outage recovery, Jellyfin/rclone interop, and operator `kind` reconciliation tests pass. Operator API (`v1alpha1`) remains pre-alpha; plan separate multi-node production checks. |
| Identity, Library & Metadata Plugins | `plugin-identity-oidc`, `plugin-library-{anilist,mal,simkl,trakt}`, `plugin-metadata-{anilist,anidb,tmdb,tvdb}`, `plugin-mapping-ids` | Verified (E2E) | Covered by `ecosystem`, `playback`, and `provisioning` E2E suites using isolated protocol fixtures and TLS callbacks. |
| Indexer, Source, Intel & Utility Plugins | `plugin-indexer-{prowlarr,torznab,newznab}`, `plugin-intel-rules`, `plugin-source-{http,nntp}`, `plugin-storage-local`, `plugin-subtitles-opensubtitles`, `plugin-enrichment-aniskip`, `plugin-notify-webhook` | Verified (E2E) | Covered by `playback`, `parity`, and `interop` E2E suites (including signed multipart NNTP playback and durable webhook delivery). |
| Discord Presence Plugin | [`plugin-presence-discord`](https://github.com/suyori-project/plugin-presence-discord) | Pre-alpha | Automated container tests pass with a separate Unix socket IPC peer and two-minute expiry. Visible activity on a signed-in desktop Discord client still awaits owner verification ([issue #3](https://github.com/suyori-project/plugin-presence-discord/issues/3)). |

Next steps: operators can continue to [Configuration & Deployment](./operators/configuration.md), and developers can start with [Architecture Overview](./developers/architecture.md) or [Writing Plugins](./developers/plugins.md).
