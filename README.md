# PayRanked Video5

A video built with the [ios-motion-kit](https://github.com/buildwith-manish/ios-motion-kit.git) (private; added as the `kit/` submodule).

## Setup
1. `git submodule add https://github.com/buildwith-manish/ios-motion-kit.git kit` then `git submodule update --init --recursive`
2. `npm install`
3. `npm run dev` (Remotion Studio, composition `PayRanked-Video5`)

CI needs the private-kit setup once: see `kit/docs/ci-reuse.md`, "Private kit setup" (repo Access setting, a read-only fine-grained token, the `KIT_TOKEN` secret).
No brand assets are included: put your own in `public/`. The kit's Inter files (SIL OFL) are copied to `public/kit/fonts/` and must stay there: renders fail with an error naming the font if they are missing.

## The 8-step flow (details: `kit/docs/pipeline.md`)
1. Script: write `docs/script.md`; `npm run kit:tts-prep` spells numbers out for a TTS voice.
2. VO: record or generate clips; `npm run kit:vo-normalize` levels them.
3. Words: `npm run kit:vo-words` (optional word times for cued beats).
4. Layout: `npm run kit:vo-layout` builds the shot timeline.
5. Envelope: `npm run kit:vo-envelope` makes the music-ducking curve.
6. Scenes: edit `video.project.json` (then `kit:project-check`); review with `kit:pace-audit`, `kit:scene-stills`, `kit:contact-sheet`.
7. Checks: `kit:figures-check`, `kit:chapters-check`, `kit:dump-cues`, `kit:mix-check`.
8. Normalize: render (`npm run render`), then `npm run kit:normalize -- out/video.mp4`.

Edit `video.config.json` for paths and settings; `npm run kit:config-check` validates it.

## Subtitles (SRT)
`npm run export:srt` writes `out/video.srt` from the caption words (`scripts/cues.json`, else `scripts/vo-words.timed.json`) and checks it against them; `srt.config.json` holds the settings (all optional; set `offsetSeconds` to the length of an intro before the voice).
It runs before every render (`npm run render`, and the `srt` job of `.github/workflows/render.yml`, which the render job needs). If your composition reads its words from another file, set `"compareWith": ["<that file>"]`. Details: `kit/docs/ci-reuse.md`, "SRT subtitles".

## Loop check
`npm run check:loop` renders the first, last and second-to-last frame of each vertical composition (local Remotion), compares last against first and writes `out/loop-check/loop_report.json` and a first | last | difference image. It exits 1 and names the region and the loop-safe periods when the clip does not loop. `loop.config.json` holds the settings (all optional: `threshold`, `compositions`, `skip`, `frameTolerance`, `enabled`). In CI the `loop` job of `.github/workflows/shorts.yml` runs it after the shorts; `loop-check.yml` can also be started by hand. Details: `kit/docs/ci-reuse.md`, "Loop check".
