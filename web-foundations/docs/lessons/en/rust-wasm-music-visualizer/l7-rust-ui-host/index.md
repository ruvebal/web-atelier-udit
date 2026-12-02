---
layout: lesson
title: 'L7 · Rust UI Host · DOM Beside the Canvas'
slug: rust-wasm-music-visualizer-l7
date: 2026-12-02
author: 'Rubén Vega Balbás, PhD'
lang: en
permalink: /lessons/en/rust-wasm-music-visualizer/l7-rust-ui-host/
description: 'Add a Leptos CSR control shell as a second Wasm artifact beside the proven kernel ABI and Three.js canvas island.'
tags: [rust, wasm, leptos, trunk, ownership, ui]
status: draft
category: rust
---

<!-- prettier-ignore-start -->

## 📋 Table of Contents
{: .no_toc }
- TOC
{:toc}

<!-- prettier-ignore-end -->

# L7 · Rust UI Host · DOM Beside the Canvas

**Master idea:** after L1 proved a Rust mapping kernel, the next ownership question is who owns the *controls* — a Leptos CSR shell can own semantic DOM without owning the canvas, the audio graph, or the kernel’s memory.

> _"The module that knows its boundaries serves the whole. The module that knows no boundaries becomes the whole—and collapses under its own weight."_
> — Tao of Development, `arch-001`

## Why this is not L1 again

[L1 · Rust at the browser boundary]({{ '/lessons/en/rust-wasm-music-visualizer/l1-rust-browser-boundary/' | relative_url }}) already answered: the browser orchestrates; Rust returns bounded numbers. [L3]({{ '/lessons/en/rust-wasm-music-visualizer/l3-gpu-3d/' | relative_url }}) already handed a canvas to Three.js. This lesson adds a **second Wasm artifact**: a Rust-rendered UI that must *refuse* to become the whole stack.

If you skip L1–L3, stop here and complete them first. This is a second paradigm (Rust DOM UI), not a first Rust course.

## Journey

| Already proven (X1 / L1–L6) | This lesson adds | Still later |
| --- | --- | --- |
| Numeric kernel `cdylib` + Vite load | Trunk + Leptos CSR control shell | Plugin gallery host API (X2) |
| One `AudioContext`, one feature path | Who owns buttons/labels/params | Axum relay UI (L5/X3) |
| Tidal Orrery canvas island | Stable container `NodeRef`; data in / draw out | Rive skin comparison (X4) |
| Tests for silence and bounds | UI must not break kernel contract | Exhibition defence update (L6) |

## Conceptual model — two Wasm artifacts

```
┌─────────────────────────────────────────────────────────┐
│ Browser host (one rAF · one AudioContext)               │
│  ┌──────────────────┐    ┌────────────────────────────┐ │
│  │ Leptos CSR Wasm  │    │ Kernel cdylib Wasm         │ │
│  │ (Trunk glue)     │───▶│ (same ABI as L1)           │ │
│  │ owns: controls   │    │ owns: smooth/clamp/map     │ │
│  └────────┬─────────┘    └────────────▲───────────────┘ │
│           │ NodeRef container         │ numeric copies  │
│           ▼                           │                 │
│  ┌──────────────────┐                 │                 │
│  │ Three.js canvas  │◀── features ────┘                 │
│  │ (do not re-diff) │                                   │
│  └──────────────────┘                                   │
└─────────────────────────────────────────────────────────┘
```

**FUNDAMENTALS** (travel across frameworks): Wasm cannot touch DOM/WebGL/Web Audio without JS glue; each Wasm instance has its own linear memory unless you deliberately share; the host owns the outer frame loop.

**CUTTING-EDGE** (pin and re-check): crate minors, Trunk tool defaults, Leptos 0.9 RC — never core outcomes.

## Ownership table (exit-ticket material)

| Surface | Owner | Conflict if… |
| --- | --- | --- |
| Buttons, labels, params | Leptos / semantic DOM | Imperative JS rewrites the same nodes |
| `<canvas>` / WebGL | Three.js adapter | Leptos re-creates the canvas parent |
| `AudioContext` + analyser | Browser host (one graph) | Second context inside UI Wasm |
| `requestAnimationFrame` | Host scheduler | Adapter starts a competing loop |
| Mapping ABI | Kernel `cdylib` | UI crate absorbs kernel and loses plugin isolation |
| View preferences (reduce motion, camera) | Outside the mapped model | Preference writes into audio transport time |

Two vocabularies — do not conflate them:

- **System/boundary ownership** — who owns audio, DOM, canvas, kernel (this lesson).
- **Permissions timelines** — borrow-checker moves on memory paths (PL courses teach this; we only touch it if a lab forces it).

## Pinned toolchain (research snapshot)

Pinned as of **2 December 2026** — re-verify before the term starts. A lockfile beats this table.

| Package / tool | Version | Note |
| --- | --- | --- |
| `leptos` | `0.8.23` (`csr`) | Book: CSR ≈ SPA; SSR is a different path |
| `trunk` | `0.22.2` | CSR bundler; do not default to `cargo-leptos` here |
| `wasm-bindgen` | `0.2.130` observed | CLI patch must match the crate / `Cargo.lock` |
| `web-sys` | `0.3.107` observed | Escape hatch via `NodeRef`, not a second UI framework |
| Kernel | X1 `cdylib` | Keep the L1 ABI; do not merge into the UI crate |

**ADR peers (compare, do not implement all):** Dioxus 0.7 (React-like DX), Yew 0.23 (VDOM familiarity), Sycamore 0.9 (signals twin), egui/eframe 0.38 (immediate-mode canvas GUI — not a DOM FE default).

## Code block convention

Blocks below are **Template** (replace crate paths / mount ids for your workspace) or **Excerpt** (illustrative). Rust/`trunk` setup is **not** CodeSandbox-ready unless a tested Dev Container path is published beside the experiment repo.

### Excerpt — container island, not a second scene graph

```rust
// Excerpt — conceptual Leptos mount; wire to your Trunk project.
use leptos::prelude::*;

#[component]
fn PlayerShell() -> impl IntoView {
    let canvas_host = NodeRef::<leptos::html::Div>::new();

    Effect::new(move |_| {
        if let Some(el) = canvas_host.get() {
            // Hand the element to the existing Three.js mount once.
            // Do not let Leptos replace this node on every signal tick.
            let _ = el;
        }
    });

    view! {
        <header>/* transport + params owned by Leptos */</header>
        <div node_ref=canvas_host class="canvas-host"></div>
    }
}
```

### Template — Trunk CSR feature pin

```toml
# Template — Cargo.toml fragment for the UI crate (not the kernel).
[dependencies]
leptos = { version = "=0.8.23", features = ["csr"] }

# Keep the mapping kernel as a separate cdylib package / artifact.
```

### Deliberately broken variation

1. Start a second `requestAnimationFrame` (or Three `setAnimationLoop`) from the UI mount while the host loop still runs — predict torn updates, then restore a single host loop.
2. Or: let Leptos re-render replace the canvas parent so Three holds a dead WebGL context — then fix with a stable `NodeRef` container.

The point is the ownership table, not a prettier demo.

## Studio lab (team · experiment repo)

**Issue:** add a Leptos CSR control shell that talks to the **same** kernel ABI the Vite host already loads, without rewriting Tidal Orrery.

**Definition of done:**

- UI builds via Trunk (or a documented sibling path).
- Kernel still loads; silence and bounded-output tests still pass.
- Canvas island survives Leptos updates.
- Exactly one host animation loop and one `AudioContext`.
- Short ADR: why CSR Leptos, not SSR, not egui, for this player.
- AI-use declaration with at least one **ACCEPT** and one **REJECT** on generated boilerplate (verification journal — design choice informed by Liu, Fan, and Pan 2026, 17; not a measured effect of this lab).

**Roles (rotate):** UI mount · kernel adapter · scene island · verification.

## Individual exercises (not the product)

1. **Without AI.** Draw the two-Wasm diagram. Label glue, memories, and who calls `smooth` / `aperture`. Hand in the drawing.
2. **Diagnostic.** A classmate’s UI crate creates a second `AudioContext` “for meters.” Explain the failure mode and the fix in ≤80 words.
3. **ADR micro (≤120 words).** Reject egui *or* `cargo-leptos` SSR as the default for this music player. Cite one platform reason (DOM/a11y, or SSR complexity without SEO need).

Professor sketch (not a student answer key): (1) separate memories + JS/adapter call path; (2) one graph / clock ownership; (3) egui skips ordinary DOM/a11y; SSR adds hydration without benefiting a local player.

## Speaker outline (≤12 claims)

1. L1 owned the kernel boundary; L7 owns the UI host boundary.
2. Two Wasm artifacts, two glues, two memories.
3. Leptos owns controls; Three owns canvas; host owns clocks.
4. Trunk CSR is the pin; SSR is a non-goal.
5. Pins are dated; lockfile wins.
6. ADR peers exist so we do not pretend one framework is ontology.
7. Competing rAF is a teaching failure mode.
8. AI may draft view macros; you accept/reject with tests.
9. HE teaches ownership literacy; it does not prove this sequence.
10. Exit: recite the ownership table from memory.

## Open question (honest limit)

Classroom studies support teaching Rust *ownership* as a concept. They do **not** yet show that a Rust UI framework unit after a Wasm kernel improves learning for students who already know JavaScript/React. Treat this studio edge as a pilot design, not as a proven efficacy claim.

## Exit ticket

Show: (1) the ownership table filled from memory; (2) where the kernel ABI stays unchanged; (3) one passing silence/bounds check after the UI shell exists or is stubbed; (4) one rejected alternative (SSR or egui) with a reason.

## References

- Liu, Dandan, Guangrui Fan, and Lihu Pan. 2026. “Tool, Tutor, or Crutch?: A Grounded Theory of Cognitive Scaffolding and Offloading in AI-Assisted Programming Education.” *International Journal of STEM Education* 13, article 10. https://doi.org/10.1186/s40594-025-00592-w.
- Wiggins, Grant, and Jay McTighe. 2011. *The Understanding by Design Guide to Creating High-Quality Units*. Alexandria, VA: ASCD.

### Platform notes (not bibliography)

- Leptos book — getting started / CSR / `web_sys` interop (checked 2026-12-02): https://book.leptos.dev/
- Trunk documentation (checked 2026-12-02): https://trunk-rs.github.io/trunk/
- crates.io pins for `leptos`, `trunk`, `wasm-bindgen` (checked 2026-12-02)

{% if site.publication.publish_internal_metadata %}
<!-- curriculum-internal:
[STUDIO] Builds on RUST-WASM-MUSIC-VISUALIZER ARCHITECTURE (Leptos CSR default) + X1 (kernel proven, UI not).
[SOTA] frontend-pedagogy/DEV_PLAN/RUST-FRONTEND/reports/Rust frontend SOTA 2026.md — pin Leptos 0.8.x + Trunk 0.22.x.
[UNVERIFIED-GAP] No HE trial validates Rust-UI-after-Wasm-kernel for JS/React cohorts; declare on student page as open question.
[HE optional] Crichton et al. DOI 10.1145/3622841; Almeida et al. DOI 10.1109/VL/HCC53370.2022.9833121 — ownership pedagogy only; do not transfer to sequence efficacy.
[VERIFIED] Liu/Fan/Pan + Wiggins/McTighe same transfer boundaries as sequence index.
Profield field: fe-rust-frontend-pedagogy · run seed 20261202T160000Z.
-->
{% endif %}
