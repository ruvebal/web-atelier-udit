---
layout: lesson
title: 'Rust/Wasm Music Visualizer — Studio Sequence'
slug: rust-wasm-music-visualizer
date: 2026-11-24
author: 'Rubén Vega Balbás, PhD'
lang: en
permalink: /lessons/en/rust-wasm-music-visualizer/
description: 'Studio lessons connecting Rust/Wasm, Web Audio, Three.js and a draft Rust CSR UI host through a separately versioned music-visualizer experiment.'
tags: [rust, wasm, web-audio, threejs, 3d, gpu, atelier, music-visualizer, leptos]
status: complete
category: rust
---

# Rust/Wasm Music Visualizer

This is the canonical lesson index for the studio. The runnable application is maintained separately in the [Rust/Wasm Music Visualizer experiment repository](https://github.com/ruvebal/rust-wasm-music-visualizer). Start with the [live X1 experiment](https://ruvebal.github.io/rust-wasm-music-visualizer/), then clone the repository when you need to edit code.

Instructor: use the public [Teacher Guide](teacher-guide/) for **why this architecture is worth teaching** (virtues, Wasm/Web Audio clock pearls), setup, the professor’s making-of explanation, code map, three-session timetable and AI-use standard. The complexity is intentional; the guide names what students gain from it.

| Lesson | Question | Product increment |
| --- | --- | --- |
| [L1 · Rust at the browser boundary](l1-rust-browser-boundary/) | What should Rust own? | A bounded Rust/Wasm mapping call |
| [L2 · Listening before drawing](l2-audio-features/) | What are we measuring? | RMS/bass features and silence |
| [L3 · Giving sound a body](l3-gpu-3d/) | How does sound become space? | An original depth-tested scene |
| [L4 · Animation systems and clocks](l4-clocks-controls/) | What is local time? | Pause, seek, loop and controls |
| [L5 · Sending intention over a network](l5-websocket-control/) | What should cross a network? | A bounded remote preset/control |
| [L6 · Proving and exhibiting the instrument](l6-proof-exhibition/) | What makes the work defensible? | Tests, benchmark and defence |
| [L7 · Rust UI host · DOM beside the canvas](l7-rust-ui-host/) | Who owns the controls? | Leptos CSR shell beside the kernel (draft) |

L1–L4 are runnable against the current X1 baseline. L5 becomes runnable when the X3 relay is tagged; L6 is the release and exhibition gate. L7 is a **draft** second-paradigm UI-host lesson — it requires a Trunk/Leptos path tagged in the experiment repo before it leaves `draft`.

## Read the stack as one instrument

![Architecture map: local audio flows through Web Audio features into a Rust WebAssembly mapper, then a bounded scale drives a Three.js GPU canvas; host controls and student plugins extend the live path, while a future relay remains dashed.]({{ '/assets/images/rust-wasm-visualizer-stack.svg' | relative_url }})

_Solid path: the X1 experiment running now. Dashed path: later plugin and relay extensions._

The ownership rule is the key: the browser decodes audio and draws pixels; Rust transforms normalized features; students replace or extend the mapping and scene. WebSockets, Rive and a formal plugin lifecycle are later layers, not hidden requirements in the X1 baseline.

## Studio instrument practice (bring into every lesson)

These habits come from the author’s research instrument work (Vibrasolids / First Light). They are teaching rules here, not a claim that this demo is that product.

| Habit | In Tidal Orrery |
| --- | --- |
| Label every number | **Measured** / **Computed** features vs **Designed** visual ranges — never call a mapping “physics” |
| Declared correspondence | Every visual change names its source (see the instrument’s correspondence table and `assembly_twist`) |
| Graphics never own the audio clock | One host `AudioContext`; rAF only draws; see `src/clocks.js` and L4 |
| Automate on audio time | Gain/mute via `AudioParam.setTargetAtTime(..., context.currentTime, …)` — not JS timers |
| Analyser @ display rate | Features are Measured for sculpture, not sample-locked AV sync |
| Pure kernel | Rust maps numbers with explicit state; no DOM, GPU or audio APIs inside Wasm |
| Platonic form as grammar | The icosahedron is **Designed** sculpture geometry, not a vibrating solid simulation |
| Reduced motion is a view preference | It freezes spatial motion; it must not invent a second audio clock |

| Layer | Current responsibility | Where to look |
| --- | --- | --- |
| Browser transport | Play, pause, seek, loop and local file selection | `src/audio.js`, `src/main.js` |
| Web Audio clocks | Track / context / presentation / display Δ | `src/clocks.js`, `AudioTransport.clocks()`, L4 |
| Web Audio measure | Time-domain and frequency-domain arrays @ rAF | `src/audio.js` (`prepare`, `features`) |
| Rust/Wasm | Smooth, clamp and map Measured features to Designed values | `rust/src/lib.rs` (`smooth`, `aperture`, `core_scale`, `radiance`, `assembly_twist`) |
| Three.js/GPU | Create meshes, light the scene and render frames | `src/main.js`, `src/visualizers/tidal-orrery.js` |
| Student seam | Replace the static visualizer module with `createVisualizer()` | `src/main.js`, `src/visualizers/tidal-orrery.js` |
| Future network | Send bounded presets or parameter intent | L5, after X3 relay release |

## If Rust is new to you

You do not need to know Rust before Studio 1. We will learn only the pieces this instrument needs:

1. a function takes values and returns a value;
2. a `struct` groups related data (we use one later for plugin state);
3. a type such as `f32` tells us this is a 32-bit floating-point number;
4. `cargo test` runs checks, and `cargo build --target wasm32-unknown-unknown` produces a browser-loadable module;
5. the browser calls the exported function; Rust does not replace the browser’s audio or rendering APIs.

Every lesson follows the same rhythm: predict → run → inspect → change one thing → explain. AI assistance is allowed as a bounded studio tool, but your submission must include the prediction, the test result, the reason for the change, and a precise AI-use declaration.

## Grounding note

The sequence uses backward design: begin with the evidence students must produce, then build the activities that make that evidence possible (Wiggins and McTighe 2011, 8–9). The prediction-and-verification rhythm is a course design choice informed by research on cognitive scaffolding in AI-assisted programming education (Liu, Fan, and Pan 2026, 17); it is not presented as a measured effect of this exact studio.

### References

- Liu, Dandan, Guangrui Fan, and Lihu Pan. 2026. “Tool, Tutor, or Crutch?: A Grounded Theory of Cognitive Scaffolding and Offloading in AI-Assisted Programming Education.” *International Journal of STEM Education* 13, article 10. https://doi.org/10.1186/s40594-025-00592-w.
- Wiggins, Grant, and Jay McTighe. 2011. *The Understanding by Design Guide to Creating High-Quality Units*. Alexandria, VA: ASCD.

## Shared setup

```sh
git clone https://github.com/ruvebal/rust-wasm-music-visualizer.git
cd rust-wasm-music-visualizer/web-foundations/private/x1-vertical-slice
npm install
npm test
npm run dev -- --host 127.0.0.1
```

Open the Vite URL, not the HTML file directly. The browser needs HTTP to fetch the Wasm module.

{% if site.publication.publish_internal_metadata %}
<!-- curriculum-internal:
[VERIFIED] Backward-design frame: Ahmes anchor `d2d094ae-c2d9-56a6-ace9-5d37e8a126a5`, local Wiggins/McTighe source, printed pp. 8–9, evaluator_safe=yes. Transfer boundary: supports sequencing from desired evidence; it does not prove this exact six-lesson schedule.
[VERIFIED] AI-assisted programming pedagogy frame: Ahmes anchor `5ef651db-df6d-5906-b714-1672f8810a22`, Liu/Fan/Pan source, printed p. 17, evaluator_safe=yes. Transfer boundary: supports prediction, verification and individual explanation as design choices; it is not an efficacy claim about this studio.
-->
{% endif %}
