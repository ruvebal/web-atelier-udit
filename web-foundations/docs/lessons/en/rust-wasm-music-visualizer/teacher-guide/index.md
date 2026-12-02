---
layout: lesson
title: 'Teacher Guide · Rust/Wasm Music Visualizer Studio'
slug: rust-wasm-music-visualizer-teacher-guide
date: 2026-11-26
author: 'Rubén Vega Balbás, PhD'
lang: en
permalink: /lessons/en/rust-wasm-music-visualizer/teacher-guide/
description: 'Why this architecture is worth teaching, how Wasm and Web Audio clocks fit together, and a ready three-session delivery plan.'
tags: [rust, wasm, web-audio, threejs, teaching, rubric, ai-literacy, clocks]
status: complete
category: rust
---

# Teacher Guide · Rust/Wasm Music Visualizer Studio

This is the public teaching companion for the [six-lesson sequence](../) and the [three-studio student track]({{ '/tracks/en/udit/rust-wasm-music-visualizer/' | relative_url }}). The runnable reference is the separate [Rust/Wasm Music Visualizer repository](https://github.com/ruvebal/rust-wasm-music-visualizer), with a live [Tidal Orrery demo](https://ruvebal.github.io/rust-wasm-music-visualizer/).

## Why teach this (even though it is complex)

You are not offering students a prettier canvas demo. You are offering a **portable architectonic**: who owns sound, who owns numbers, who owns pixels, and which clock each layer may trust. That stack is hard to teach in three sessions — and that difficulty is the gift. Most tutorials collapse time into “`requestAnimationFrame` drives everything” or hide Wasm behind a black-box library. Here students feel the seams that real creative-tech systems keep honest.

**What students walk away with**

| Virtue | Why it matters after the course |
| --- | --- |
| Ownership literacy | They can point to one owner for audio, one for mapping, one for the scene — and refuse a second graph “just for meters.” |
| Clock literacy | They can name track time, `AudioContext` time, display Δ and authored motion — and stop blaming “weird sync” on randomness. |
| Epistemic honesty | Measured / Computed / Designed labels stop sculpture from pretending to be physics; portfolios stay defensible in critique. |
| Boundary courage | Rust/Wasm is deliberately *small*: transform numbers; never touch DOM, GPU or audio APIs. That constraint transfers to any host language. |
| Research adjacency | Decisions mirror the professor’s Vibrasolids / First Light harness and the studio Web Audio reading path (Smus; Reiss on AudioParam vs `currentTime`; Turner & Leonard on look-ahead scheduling) without requiring a full instrument. |

Say this aloud early: *complexity here is curated, not ornamental.* Every extra name (four clocks, one Wasm kernel, declared correspondence) removes a class of silent failure students would otherwise discover only in a portfolio disaster.

## Pedagogical pearls (architectonics + time)

Use these as board sentences, not as jargon to memorize.

1. **The browser orchestrates; Web Audio measures; Rust transforms; Three.js interprets.** One sentence, four owners. If a student’s change creates a second `AudioContext` or a second rAF loop, the pearl was lost.
2. **Graphics never own the audio clock.** Drawing samples mapped state. Dropped frames skip paints; they must not invent a second sound timeline. This is the same boundary the research instrument enforces — taught here without shipping synthesis.
3. **`AudioContext.currentTime` is not `Date.now()`, not `setTimeout`, not rAF.** Gain uses `AudioParam.setTargetAtTime(..., context.currentTime, …)` so mute/gain do not click. JS timers may schedule UI; they do not schedule sound.
4. **Analyser @ display rate is a teaching decision, not a bug.** Features are Measured energy for sculpture. Sample-accurate AV lock is a different (and larger) problem; labelling the limit is the pearl.
5. **Four clocks, one strip.** Track (seekable media) · context (automation) · display Δ (Rust `smooth`) · authored `motionTime` (alive when paused). Optional presentation estimate via `getOutputTimestamp`, else a *labelled* latency fallback — never sold as sample lock. Live: clock readout + `?test=1` → `orreryTest().clocks` (`src/clocks.js`).
6. **Wasm earns its keep as a pure kernel.** Students learn what Wasm is *for* in creative work: deterministic, tested transforms with explicit state — not “Rust because Rust.” Frame-rate-invariant `smooth(..., delta_seconds, …)` is the proof.
7. **Declared correspondence is a critique skill.** Every visual change names its Measured/Computed source and Designed range. The Platonic icosahedron is grammar, not vibrating-solid science. That habit survives any stack.
8. **Teach the path, not the product.** Look-ahead sequencers and AudioWorklet synths belong to the research harness. This studio stops at listening sculpture + honest clocks so students can later *recognize* those patterns instead of reinventing them as spaghetti.
9. **Resonance makes the dual clock visible.** The plinth rim / cage interference is Designed `sin(trackPhase − motionPhase)` — a teaching picture of track vs authored time. Pause and watch the track term freeze. Do not let students rename it “perfect sync.”

When students struggle, return to pearl 1 and pearl 3 before debugging aesthetics. Architecture first; ornament second.

## Ready-to-teach status

The core sprint is ready for three 4-hour sessions. The required product is a local audio-reactive 3D visualizer. WebSockets, Rive and beat detection are optional extensions, not hidden pass/fail requirements.

Before class:

1. Pin a tested experiment commit from the repository.
2. Have students run `npm test` before editing.
3. Open the Vite server over HTTP; do not open `index.html` with `file://`.
4. Prepare the included test tone, a silence case and one credited comparison track.
5. Require an individual explanation and `AI-USE.md` from every student.
6. Open [architecture.html](https://ruvebal.github.io/rust-wasm-music-visualizer/architecture.html) once as a shared map of Web Audio design decisions.

## Common setup

```sh
git clone https://github.com/ruvebal/rust-wasm-music-visualizer.git
cd rust-wasm-music-visualizer/web-foundations/private/x1-vertical-slice
npm ci
npm test
npm run dev -- --host 127.0.0.1
```

## How the professor’s instrument works

The reference was built as a sequence of explicit ownership boundaries:

1. `src/audio.js` owns one `HTMLAudioElement`, one Web Audio graph, local-file URLs, transport and disposal.
2. `src/features.js` extracts finite RMS plus low/mid/high band readings; silence is explicitly gated.
3. `src/rhythm.js` estimates BPM from repeated low-frequency rises and emits a short beat pulse; it is intentionally explainable rather than “AI magic.”
4. `rust/src/lib.rs` smooths and maps normalized values without knowing about the DOM, audio or Three.js.
5. `src/main.js` owns the renderer, camera, controls, keyboard path, Wasm loading, display clocks and recovery states. `src/clocks.js` labels track / context / presentation / display Δ (aligned with Vibrasolids / First Light — teach the path, not a full instrument).
6. `src/visualizers/tidal-orrery.js` owns the 3D scene subtree: vanes, rings, gimbals, lights, materials and disposal. Declared correspondence: Measured RMS→`aperture`, bass→`core_scale`, mid→`assembly_twist`, high→`radiance`; beat pulse accents stay on the host. The icosahedron is Designed Platonic grammar, not physics.
7. Track time explains the musical position; `AudioContext.currentTime` owns automation (gain ramps); rAF owns drawing; authored `motionTime` keeps a gentle idle orbit when paused. Analyser features are display-timed. Reduced motion freezes spatial movement.
8. Rust tests, Wasm ABI checks and Playwright tests prove bounded values, silence, controls, failures, mobile layout and resource cleanup.

## Lesson-to-code map

| Lesson | Walk through | Student evidence |
| --- | --- | --- |
| L1 | `rust/src/lib.rs`; Wasm load in `src/main.js` | Trace `{ rms, bass, mid, high }` through Wasm into bounded visual values. |
| L2 | `src/audio.js` (`prepare`, `features`); `src/features.js`; `src/rhythm.js` | Explain why bands are not beats; defend onset/BPM; name analyser @ rAF. |
| L3 | `src/visualizers/tidal-orrery.js` | Replace the metaphor while retaining real depth, signal-led colour and an intentional orbit hierarchy. |
| L4 | `src/clocks.js`; gain automation in `src/audio.js`; animate loop in `src/main.js` | Distinguish track / context / display Δ / authored motion; read `orreryTest().clocks`. |
| L5 | Static module seam at `src/main.js`; contract in `src/visualizers/tidal-orrery.js` | Design a bounded remote-intent message; relay implementation is stretch. |
| L6 | `rust/src/lib.rs` tests; `test/wasm-boundary.mjs`; `test/e2e/instrument.spec.js` | Produce a release evidence bundle and defend one trade-off. |

## Three-session delivery

### Session 1 · Hear and map

Open with pearl 1 on the board. Demonstrate Tidal Orrery, draw the data path (including “one graph”), choose a visual metaphor, then implement one Rust mapping and one visible 3D response. End with a prediction, a browser check and an A1 commit.

### Session 2 · Give sound a body

Build the owned scene subtree. Add meaningful transport and keyboard controls, reduced motion, responsive layout and one failure path. Before lunch, force one clock confusion (pause vs idle orbit, or gain without ramp) and repair it with pearls 3–5. End with an A2 composition and mapping table.

### Session 3 · Prove and pitch

Run tests, remove dead controls, check the console, capture silence and mobile evidence, then give each student a two-minute defence that must name **one owner and one clock**. End with a reproducible handoff or deployed URL.

The complete timings and [100-point rubric are on the student track]({{ '/tracks/en/udit/rust-wasm-music-visualizer/' | relative_url }}).

## Grounding for the teacher (keep claims bounded)

- **Platform (checked against MDN / Web Audio):** `currentTime`, `getOutputTimestamp`, `AudioParam.setTargetAtTime`.
- **Studio Web Audio reading path:** Smus (audio clock ≠ wall timers); Reiss (automation vs `currentTime`); Turner & Leonard (look-ahead on `currentTime`) — teach the *decision*, not a fabricated page quiz when bibliography status is thin.
- **Research transfer:** Vibrasolids / First Light control-clock practice (`timing.js` → teaching `src/clocks.js`). This course does not claim clinical benefit, sample-accurate AV lock, or that Tidal Orrery *is* the research instrument.
- **Course design frame:** prediction → verify → explain (see sequence grounding note on Wiggins/McTighe and Liu/Fan/Pan); those citations support *sequencing habits*, not efficacy of this exact sprint.

## AI-use standard

AI may help students explore syntax, compare approaches, debug or draft explanations. It may not replace the student’s understanding. Require `AI-USE.md` with:

- tool/model and date;
- context supplied;
- generated or transformed files;
- tests and browser checks performed;
- one suggestion rejected and why;
- one remaining limitation;
- an authorship statement in the student’s own words.

Assess quality through specificity, verification, critical rejection and oral transfer—not through the number or brand of tools used. Generated citations, benchmark claims and unexplained code do not count as evidence.

## Instructor close

Ask every student: “Show me one Measured input, one Rust decision, one GPU property, **which clock each rides**, and one observed limitation.” A beautiful demo becomes a defensible project when the student can answer from the repository, the tests and the listening experience — and can say *why* the seams exist.

That is the offer: not a simpler toy, but a clear architectonic they can carry into the next instrument they build.
