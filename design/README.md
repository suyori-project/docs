# Suyori Design System & UX Standards

*Target presentation specification for `client-web`, `client-desktop`, and `client-android`.*

Suyori clients share a single Dark Cinema visual system, machine-readable token source ([`tokens.json`](./tokens.json), validated by [`tokens.schema.json`](./tokens.schema.json)), and consistent interaction contracts across browser, desktop, mobile, and Android TV.

## 1. Shared Design Tokens

[`design/tokens.json`](./tokens.json) is the authoritative definition for color, elevation, typography, spacing, border radii, media geometry, iconography, navigation dimensions, motion timings, and target viewports.

### Visual Identity

- **Dark Cinema canvas:** Deep obsidian background (`#09090B`) with layered elevated surfaces (`#121216`, `#18181D`, `#1F1F26`). Poster and backdrop artwork carry the color, not UI chrome.
- **Artwork first:** Full-bleed hero backdrops dissolve seamlessly into the canvas through multi-stop bottom and left scrims. Posters use borderless `2:3` framing; episode cards and Continue Watching use `16:9` stills with subtle completion bars and gentle dimming on watched episodes so the next unwatched episode stands out naturally. Missing artwork falls back to a clean vector media-type glyph on `colors.surface.artworkFallback` — never broken images or colored text boxes.
- **Navigation shell:** Slim left icon rail (`60px`) on desktop, ultrawide, and Android TV, collapsing to a floating frosted bottom pill bar (`56px`) on mobile phones.
- **Typography & numerals:** Geometric sans-serif with full Latin and CJK (`Noto Sans JP/KR/SC/TC`) fallback stack, a compact 5-step scale, and `tabular-nums` for episode numbers, timestamps, durations, air times, file sizes, bitrates, scores, and version counts. Monospace is reserved strictly for subordinate raw release filenames inside the Stream Selector and technical telemetry inside "Stats for Nerds".
- **Vector icons:** One consistent outlined stroke-weight (`1.75px`) SVG/vector icon set across the application. Never use raw Unicode emoji in place of UI icons.
- **Semantic release badges:** High-contrast translucent pills (`>= 4.5:1`) for `HDR`, `DV`, `Cached`, `4K`, `1080p`, `ASS`, `Dual Audio`, `Remux`, `Filler`, and neutral codec/group tags.

### Platform Consumption

| Client | Target Theme System | Consumption Notes |
|---|---|---|
| [`client-web`](https://github.com/suyori-project/client-web) | CSS Custom Properties | Import `tokens.json` and emit `--suyori-*` custom properties under `color-scheme: dark`, using `elevation.scrims.*.css` for backdrop fades. |
| [`client-desktop`](https://github.com/suyori-project/client-desktop) | GPUI Theme | Parse `colors.*` `#RRGGBB` / `#RRGGBBAA` values, `elevation.scrims.*.stops` gradient arrays, and `*Px` numeric tokens directly into the GPUI theme struct. |
| [`client-android`](https://github.com/suyori-project/client-android) | Jetpack Compose Material 3 | Map `platforms.android.material3Mapping` into `darkColorScheme`, interpreting `*Px` dimensions as `dp` and `typography.scale.*.sizePx` as `sp`. |

### Visual Patterns to Avoid

- Stacked bordered panels or nested cards inside cards — group content with spacing, typography, and subtle surface elevation instead of `1px` boxes everywhere.
- Purple-glow or SaaS-dashboard chrome, gradient headings, or one-sided colored accent bars on cards.
- Native browser `<video controls>` — always render the custom auto-hiding Cinema Player HUD.
- Duplicate ad-hoc styling across screens — compose shared client primitives (`PosterCard`, `EpisodeCard`, `StreamRow`, `ActionPill`, `Modal`, `Toast`) backed by `tokens.json`.

---

## 2. Product UX & Copy Standards

### User-Need Copy Discipline

Every visible element and word must serve a clear viewer need:

- **Forbidden internal terminology on primary screens:** Never display `PKCE`, `Server Public API URL`, `canonical library`, `CanonicalMedia`, `Renderer`, `ConnectRPC`, `FallbackTrace` (outside secondary diagnostics), raw UUIDs, or raw contract enum names (`MEDIA_DOMAIN_ANIME`, `WATCH_STATUS_PAUSED`).
- **No gratuitous narration:** Do not restate obvious controls or explain backend architecture on viewer screens.
- **Helpful guidance is welcome:** Concise explanations, tooltips, helper text, and empty states are encouraged whenever they prevent mistakes, clarify unfamiliar features, or help users recover from errors.
- **Honest states:** Distinguish first-use empty states (brief guidance + clear next action), zero search matches, loading skeletons matching card geometry, and real fetch errors with a working **Retry** action. Never let an error state masquerade as an empty library.

### Minimal-Friction Sign-In

Authentication gates sit between the viewer and watching, so keep them as short as possible:

- **Web:** Auto-detect the same-origin Suyori server. Display only the wordmark and a single primary **Sign In** action — no server URL input field and no authentication protocol prose.
- **Desktop & Android/TV:** Prompt once for the server address in plain language (e.g., `Server address`), remember it, and launch sign-in cleanly (browser redirect or device code on TV).

### Title Details vs. Playback Separation

Clients must preserve a strict boundary between browsing a title and starting playback, aligned with [`public.proto`](https://github.com/suyori-project/contracts/blob/main/proto/suyori/api/v1/public.proto) and [`discovery.proto`](https://github.com/suyori-project/contracts/blob/main/proto/suyori/api/v1/discovery.proto):

1. **Card click opens Title Details:** Clicking any poster card on Home, Discovery, Search, Library, or the Airing Calendar navigates to **Title Details** and never calls `ResolvePlayback`.
2. **Default 1-click best-ranked playback:** Clicking **Play** / **Resume** on Title Details, clicking an episode row, or clicking an explicit play affordance on Continue Watching launches the highest-ranked eligible stream immediately (`STREAM_SELECTION_MODE_AUTO_BEST`).
3. **Profile stream-choice preference:** When the active profile's `PlaybackPreferences.stream_selection_mode` is set to `STREAM_SELECTION_MODE_ALWAYS_CHOOSE`, Play/Resume and episode clicks open the **Stream Selector** first instead of starting playback immediately.
4. **On-demand version switching:** Every episode row and the Cinema Player control bar include a subtle **Versions** button that populates the Stream Selector via `ListPlaybackOptions` without opening a playback session prematurely.
5. **Acquisition guardrails:** Show uncached **Cache & Play** options and progress indicators only when the server marks `acquisition_allowed = true` for that option and profile.

### Immersive Cinema Player

- Video fills 100% of the viewport with zero navigation chrome or bordered wrappers.
- Controls auto-hide after `2.8s` (`motion.playerHudAutoHideMs`) of pointer inactivity during playback and reveal immediately on pointer motion, key press, D-pad input, or pause.
- Styled ASS/SSA subtitles, AniSkip intro/outro timeline markers, Trickplay hover previews, floating **Skip Intro** / **Skip Outro** pill, **Up Next** card, audio/subtitle track switchers, in-player **Versions** switcher, and Watch Together indicator operate without leaving the player.
- Technical diagnostics (**Stats for Nerds**: `FallbackTrace`, delivery mode, active renderer, codecs, and session ID) remain tucked inside the secondary settings/gear menu and never appear on the default playback canvas.
- Stream failover displays a brief, non-intrusive toast (e.g., `Switched stream`) rather than blocking dialogs or raw stack traces.

---

## 3. Observable Visual Acceptance Rubric

All client changes are verified against concrete, observable criteria across four required viewports and all seven core surfaces.

### Target Viewports

| Viewport | Dimensions | Shell & Density Expectations |
|---|---|---|
| Mobile | `390×844` | Floating frosted bottom pill navigation (`56px`), 3-column borderless poster grids, horizontal day-strip Airing Calendar agenda, touch targets `>= 44×44px`, zero horizontal overflow. |
| Desktop | `1440×900` | Slim left icon rail (`60px`), edge-to-edge hero spotlight, 6+ column poster shelves, 2-column episode grid on Title Details, floating translucent Stream Selector modal. |
| Ultrawide | `2560×1080` | Full-bleed hero backdrop with balanced left-aligned metadata, expanded poster rows without stretched line lengths or awkward empty voids. |
| Android TV | `1920×1080` | 10-foot safe margins, slim left rail, high-contrast `2px` focus rings (`colors.focus.ring`) visible on every focusable card, tab, episode row, stream row, and player control. |

### Cross-Cutting Verification Criteria

- **Contrast:** Body, metadata, badge, and primary button text maintain `>= 4.5:1` contrast (large display text and non-text UI controls `>= 3:1`). Backdrop scrims preserve text contrast even over bright frames.
- **Artwork integrity:** Every loaded image renders with `naturalWidth > 0`, crisp `2:3` poster or `16:9` still aspect ratio without stretching or outer borders, and clean neutral fallback glyphs when artwork is absent.
- **Product clarity:** Each surface exposes one unmistakable primary action, zero leaked internal jargon, and immediate synchronization across Title Details, Home shelves, and Library after status, progress, or score edits.
- **Keyboard & D-pad operability:** Full focus navigation without mouse traps; Cinema Player shortcuts (`Space`/`K` play/pause, `Left`/`Right` seek, `Up`/`Down` volume, `F` fullscreen, `M` mute, `C` subtitles, `S` skip segment, `Esc` close overlay/exit) and Android TV D-pad controls work end-to-end.

### Per-Surface Acceptance Checklist

| Surface | Observable Pass Criteria |
|---|---|
| **Sign-In / Connect** | Web shows wordmark + single Sign In button with zero server URL input or protocol prose. Native clients ask only for server address once. Auth failures show plain-language inline recovery. |
| **Home** | Full-bleed hero spotlight dissolving smoothly into `#09090B` with one bright primary pill (`Play`/`Resume`) and subtle `Details` button; Continue Watching uses `16:9` stills with progress bars and tabular remaining time; poster shelves use borderless `2:3` cards; clicking a poster opens Title Details without calling `ResolvePlayback`. |
| **Discovery & Airing Calendar** | Compact filter bar with dismissible filter chips above a borderless poster grid; Airing Calendar highlights today, displays library-status dots, tabular episode numbers, and right-aligned local air times (collapsing cleanly to a day strip + vertical agenda on mobile). |
| **Library** | Clean status tabs (`Watching`, `On Hold`, `Plan to Watch`, `Completed`, `Dropped`) and domain chips (`Anime`, `Shows`, `Movies`) above a borderless poster grid with subtle progress cues; sync conflicts surface only when unresolved conflicts exist; error states provide Retry instead of appearing empty. |
| **Title Details** | Full-bleed backdrop + `2:3` poster + compact metadata + one dominant `Play`/`Resume` CTA + inline status/score/progress controls; visual `16:9` episode grid with dimmed watched episodes, subtle filler/recap tags, and per-episode `Versions` action; horizontal Related Seasons / Relations rail. |
| **Stream Selector** | Translucent modal/sheet populated via `ListPlaybackOptions`; shows `Resume` / `From the start` segmented toggle when saved progress exists; compact quick filter chips; scannable high-density rows (resolution, cached indicator, HDR/DV/ASS/Dual Audio badges, codecs, release group, tabular size/bitrate, subordinate monospace filename); hides uncached acquisition rows unless permitted. |
| **Cinema Player** | Edge-to-edge video with zero native `<video controls>` and zero diagnostics on the default canvas; HUD auto-hides while playing and reveals on interaction; timeline shows chapter/intro-outro markers and Trickplay hover thumbnails; `Versions`, audio/subtitle pickers, `Skip Intro`, and `Up Next` work in-player; **Stats for Nerds** (`FallbackTrace`) opens only from the secondary settings menu. |
