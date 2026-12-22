# Sync & Playback Design

*Design specification — implementation in progress.*

## Library Synchronization

Canonical watch state lives in PostgreSQL per profile (`watching`, `rewatching`, `paused`, `completed`, `plan_to_watch`, `dropped`, per-episode history, rewatch count, 0–100 score, dates, notes, and custom lists).

Each tracker integration declares its exact capabilities (supported domains, statuses, score scale, episode granularity, and activity-watermark or delta-cursor endpoints) through [`library.proto`](https://github.com/suyori-project/contracts/blob/main/proto/suyori/plugin/v1/library.proto).

- Core stores a last-synced remote snapshot per tracker and computes a 3-way diff on every sync cycle.
- Bindings use explicit roles: `bidirectional`, `push_only`, or `pull_only`.
- Outbound writes enqueue into a durable outbox so temporary provider outages never drop progress.
- Concurrent edits follow declarative conflict rules (default: non-regressive progress, surfacing unresolved conflicts for review).
- When a tracker does not support a status such as `paused` or `rewatching`, core applies the configured degradation rule outbound without allowing subsequent pulls to overwrite the richer local status.

## Playback Negotiation

Playback follows a direct-play and CDN-first model defined in [`playback.proto`](https://github.com/suyori-project/contracts/blob/main/proto/suyori/plugin/v1/playback.proto) and [`public.proto`](https://github.com/suyori-project/contracts/blob/main/proto/suyori/api/v1/public.proto):

1. Direct-play or CDN redirect matched to client capabilities, preserving original quality, ASS/SSA styling, embedded fonts, chapters, and HDR.
2. Lossless container remuxing.
3. Audio-only transcoding.
4. Configurable hardware-accelerated video transcoding (QSV, VA-API, NVENC) as a last resort through optional, independently deployed FFmpeg workers.

Every playback plan returns a structured `FallbackTrace` documenting candidate filtering and why the selected delivery mode was chosen. Client-side presentation rules — including Title Details vs. playback separation, `ListPlaybackOptions` version selection, and hiding `FallbackTrace` inside a secondary diagnostics menu — are specified in [Design System & UX Standards](../design/README.md).
