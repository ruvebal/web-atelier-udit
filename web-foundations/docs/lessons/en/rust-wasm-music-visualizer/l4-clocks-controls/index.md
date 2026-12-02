---
layout: lesson
title: 'L4 · Animation Systems and Clocks'
slug: rust-wasm-music-visualizer-l4
date: 2026-11-24
author: 'Rubén Vega Balbás, PhD'
lang: en
permalink: /lessons/en/rust-wasm-music-visualizer/l4-clocks-controls/
description: 'Distinguish track time, AudioContext time, display frames and authored motion while building reliable controls.'
tags: [animation, clocks, accessibility, rive, threejs, web-audio]
status: complete
category: rust
---

# L4 · Animation Systems and Clocks

**Master idea:** track time, `AudioContext` time, display-frame delta and authored motion are **related clocks, not one clock** — and **graphics never own the audio clock**. Tidal Orrery keeps an independent authored orbit so the form remains alive when audio is paused. Gain automation rides the audio clock; the analyser is sampled on the display loop.

Instructors: the [Teacher Guide](../teacher-guide/) frames *why* these seams are the pedagogical offer — clock literacy and ownership literacy as transferable craft, grounded in the same Web Audio / Wasm decisions as the research harness, without requiring a full instrument.

## Read the repository

- `src/clocks.js` — labelled snapshot: track · context · presentation estimate · display Δ (First Light–aligned teaching helper).
- `src/audio.js` — one graph; `setTargetAtTime` on gain; `transport.clocks(...)`.
- `src/main.js` — `requestAnimationFrame` owns drawing only; `delta` feeds Rust `smooth` and authored `motionTime`.
- `index.html` — keyboard-reachable controls; live clock readout under the meters.
- `public/architecture.html` — Web Audio design-decision table for this instrument.

## Studio move

Play, pause, seek, end, loop and an unreadable file. Watch the clock strip: **track** moves with seek; **context** keeps advancing while the context is running; **Δ** is display cadence. Open `?test=1` and read `orreryTest().clocks`. Then compare the Three.js motion with a Rive control-skin proposal — Rive is optional skin, not a substitute for the true-3D scene, and must name which clock it follows.

## Exit ticket

Record one lifecycle bug you found, the state transition that fixes it, which clock was confused (track / context / display / authored), and the reduced-motion or renderer-failure behavior.

**Grounding:** audio-clock vs JS-timer discipline follows the studio Web Audio reading path (Smus; look-ahead scheduling on `AudioContext.currentTime` in Turner & Leonard; AudioParam automation as a function of `currentTime` in Reiss) plus current platform notes for `getOutputTimestamp`. Rive capability claims remain gated by a verified runtime specimen. This lesson does **not** claim sample-accurate AV lock.

## Four clocks, in plain language

| Clock | Source | Owns |
| --- | --- | --- |
| **Track time** | `HTMLMediaElement.currentTime` | Where you are in the file (seekable transport) |
| **Context time** | `AudioContext.currentTime` | Scheduling and `AudioParam` automation |
| **Display Δ** | capped seconds from `requestAnimationFrame` | Drawing cadence + Rust `smooth(..., delta_seconds, …)` |
| **Authored `motionTime`** | accumulated display Δ | Quiet orbit when paused — not a claim that audio is playing |

Optional fifth label: **presentation estimate** — `getOutputTimestamp()` when available, else a **labelled** latency fallback (`baseLatency` + `outputLatency`). Never pretend the fallback is a sample lock.

Studio rule transferred from Vibrasolids / First Light: the picture **samples** mapped state; it does not become the audio scheduler. Dropped frames may skip draws; they must not invent a second sound timeline.

Do not use frame count as seconds. A 120 Hz screen and a 60 Hz screen must reach the same visual state after the same elapsed duration — that is why Rust `smooth` takes `delta_seconds`.

## Web Audio design decisions (this instrument)

1. **One `AudioContext`, one graph** — element → gain → analyser → destination. No second context for meters or UI Wasm.
2. **Automate gain on the audio clock** — `gain.setTargetAtTime(target, context.currentTime, 0.02)` avoids clicks; never treat `setTimeout` as musical time.
3. **Analyser @ rAF** — Measured features for sculpture; not sample-accurate sync with the DAC.
4. **`?test=1` → `orreryTest().clocks`** — diagnostics expose the labelled snapshot the same way First Light keeps presentation mode explicit.
5. **Tidal resonance is Designed, not sync** — cage yaw, inner-ring twist and plinth-rim breath use `sin(trackPhase − motionPhase)`. Pause freezes the track term; idle orbit still moves. Students should *see* two clocks interfere — and must not call that DAC lock or `getOutputTimestamp`.

Sequencers and AudioWorklet synths add look-ahead scheduling on `currentTime` (the research harness path). This visualizer does not need that complexity yet; it still teaches the same clock boundaries.

## Worked lifecycle walkthrough

1. Press Play and observe `Playing Studio test tone` and a non-empty clock strip.
2. Pause and verify button, status, and that authored motion can continue while track time is frozen.
3. Seek after metadata loads — track time jumps; context time does not rewind.
4. Turn Loop on and let the fixture reach its end.
5. Drag gain / mute — listen for the short ramp (audio-clock automation).
6. Toggle reduced motion and compare the same features with the fixed spatial rule.
7. Explain what happens if WebGL creation fails at startup in `main.js`.

## Deliberately broken variation

Replace `delta` with a fixed `0.016` in a local branch. Explain why the result changes with refresh rate, why the idle orbit must not be derived from a paused track clock, and why a reduced-motion mode must preserve state without preserving every movement. As a second break: assign `volume.gain.value = …` instantly with no ramp and describe the click.

## Rive boundary

Rive may provide an authored control skin or animation state machine. It does not automatically provide the required true-3D depth scene. Students must name which clock drives Rive and which clock drives Three.js — and neither may become a second audio scheduler.

### Platform notes (checked 2026-12-02)

- [AudioContext.currentTime](https://developer.mozilla.org/en-US/docs/Web/API/BaseAudioContext/currentTime)
- [AudioContext.getOutputTimestamp](https://developer.mozilla.org/en-US/docs/Web/API/AudioContext/getOutputTimestamp)
- [AudioParam.setTargetAtTime](https://developer.mozilla.org/en-US/docs/Web/API/AudioParam/setTargetAtTime)

### Reading path (studio Web Audio corpus)

- Boris Smus, *Web Audio API* — precise timing for future events; audio clock ≠ wall timers.
- Joshua D. Reiss (with McPherson), *Working with the Web Audio API* — AudioParam automation vs `currentTime`.
- Wes Turner and Steve Leonard, *JavaScript for Sound Artists* — look-ahead scheduler pattern on `audioContext.currentTime`.

{% if site.publication.publish_internal_metadata %}
<!-- curriculum-internal:
[VERIFIED-SAFE] Turner & Leonard look-ahead on currentTime: Ahmes node `89b848d8` (printed p.229 corridor in studio extract). Teaching transfer: schedule on audio clock; this visualizer uses the boundary without implementing a full sequencer.
[BIBLIO-GAP] Reiss AudioParam automation vs currentTime: nodes `d10d27ec`, `5e5f0c7e`, `0d3bdd51` — resolver year unsafe for polished Chicago; cite MDN for implementation claims. Discovery: Vibrasolids webaudio-books + Athanor rust-wasm-music-visualizer.
[STUDIO] First Light `first-light/web/timing.js` presentedFrame / getOutputTimestamp → teaching `src/clocks.js`. GROUNDING-WEB-ATELIER clock contract.
-->
{% endif %}
