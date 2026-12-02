# Rust→browser build/runtime boundary (Dec 2026)

Research check date: **2026-12-02**. Scope: what a teaching lesson must pin about wasm-bindgen, wasm-pack, Trunk, Vite+Wasm, Leptos CSR, JS glue ownership, browser-owned Canvas/WebGL/Web Audio, and coexistence of a Rust UI host with a separate Rust mapping kernel. Labels: **FUNDAMENTALS** = durable platform/contract facts; **CUTTING-EDGE** = volatile tooling versions or optional paths. No fabricated latency/FPS numbers.

Studio baselines consulted (local, not web URLs for citation of content unless also published): `RUST-WASM-MUSIC-VISUALIZER/ARCHITECTURE.md`, `SOURCES.md` (platform notes checked 2026-11-24), `PHASE-X1-REPORT.md`, experiment `x1-vertical-slice` `package.json` / `rust/Cargo.toml` / `rust/src/lib.rs` / `src/main.js`, published L1 lesson.

---

## What is the current recommended build path for a CSR Rust UI + separate .wasm kernel called from JS or from Rust?

### Takeaway
For this studio architecture, pin **two Wasm artifacts with separate memory/glue**: a Leptos CSR UI built by **Trunk + wasm-bindgen**, and a **fixture-testable mapping kernel** built as `cdylib` (today: raw `extern "C"` + Vite copy; later: wasm-bindgen/wasm-pack if richer types are needed). Do not collapse UI and kernel into one module for the teaching default.

### Cited Findings
- Leptos documents **CSR with Trunk** as the path that compiles the UI to Wasm and runs like a JS SPA; SSR/`cargo-leptos` is a separate full-stack path with hydration complexity. — [Leptos Getting Started](https://book.leptos.dev/getting_started/)
- CSR production deploy is `trunk build --release` → serve `dist/`. — [Deploying CSR Apps](https://book.leptos.dev/deployment/csr.html); [leptos-rs/start-trunk](https://github.com/leptos-rs/start-trunk)
- Trunk and cargo-leptos rely on **wasm-bindgen under the hood** to generate JS glue; Wasm has no direct browser API access without bindings/JS. — [Leptos web_sys chapter](https://book.leptos.dev/web_sys.html); [wasm-bindgen Guide intro](https://wasm-bindgen.github.io/wasm-bindgen/)
- wasm-bindgen CLI post-processes `target/wasm32-unknown-unknown/.../*.wasm` and emits JS bindings; `--target` selects bundler / web / Node / no-modules flavors. — [wasm-bindgen CLI](https://wasm-bindgen.github.io/wasm-bindgen/reference/cli.html)
- Trunk pins tool versions in `[tools]`; when unset, **wasm-bindgen CLI version is taken from `Cargo.lock` then `Cargo.toml`**, else Trunk’s default (doc example / repo default showed `0.2.128`). Mismatch with PATH installs fails builds. — [Trunk configuration](https://trunk-rs.github.io/trunk/guide/configuration/); [trunk-rs/trunk Trunk.toml](https://github.com/trunk-rs/trunk/blob/main/Trunk.toml)
- **wasm-pack** wraps the Rust→Wasm packaging workflow (incl. wasm-bindgen); latest crates.io **0.15.1** published **2026-10-30**. — [crates.io/crates/wasm-pack](https://crates.io/crates/wasm-pack)
- For Vite hosts consuming wasm-pack ESM output, **vite-plugin-wasm** (npm **3.6.0**, updated **2026-03-15**, claims Vite 2–8) adds Wasm ESM integration; often paired with top-level-await plugin unless `build.target` is `esnext`. — [npm vite-plugin-wasm](https://www.npmjs.com/package/vite-plugin-wasm)
- Older/alternate Vite+Rust plugins exist (`vite-plugin-wasm-pack`, `vite-plugin-rsw`, newer `vite-plugin-wasm-hmr`); these are **tooling options**, not a single official standard. — [nshen/vite-plugin-wasm-pack](https://github.com/nshen/vite-plugin-wasm-pack/); [Coxless/vite-plugin-wasm-hmr](https://github.com/Coxless/vite-plugin-wasm-hmr)
- Studio **ARCHITECTURE** default: Leptos CSR UI + wasm-bindgen/web-sys + **separate Rust/Wasm kernel per plugin**; ES modules + generated wasm-bindgen glue for v0 plugins; “Every independently built module has its own glue/memory.” — local `ARCHITECTURE.md` (instructor plan)
- Studio **X1 VERIFIED** slice deliberately ships **Vite + Three.js host + dependency-free `cdylib` kernel** loaded via `WebAssembly.instantiate`, **not** Leptos yet; report states it does **not** yet prove a Rust-rendered UI. — local `PHASE-X1-REPORT.md`; experiment `package.json` scripts `build:wasm` (`cargo build --target wasm32-unknown-unknown --release` + copy `.wasm`)
- Kernel crate: `crate-type = ["cdylib", "rlib"]`, edition 2024, no wasm-bindgen dependency; exports are `#[unsafe(no_mangle)] pub extern "C" fn …`. — experiment `rust/Cargo.toml`, `rust/src/lib.rs`
- Host loads `public/wasm/visualizer_kernel.wasm`, validates named exports as functions, calls them from the single `requestAnimationFrame` loop. — experiment `src/main.js` (lines ~201–231, ~218/283)
- MDN: Wasm instances have **isolated linear memories** unless memory is explicitly shared/imported across instances; grow detaches previous `ArrayBuffer` views. — [MDN Using the WebAssembly JS API](https://developer.mozilla.org/en-US/docs/WebAssembly/Guides/Using_the_JavaScript_API); [MDN WebAssembly.Memory](https://developer.mozilla.org/en-US/docs/WebAssembly/Reference/JavaScript_interface/Memory)
- MDN concepts: Wasm cannot currently access the DOM directly; it calls JavaScript which calls Web APIs; toolchains emit glue for that bridge. — [MDN WebAssembly concepts](https://developer.mozilla.org/en-US/docs/WebAssembly/Guides/Concepts)

### Inferences
- **FUNDAMENTALS teaching path (two call styles):**
  1. **Kernel from JS (X1 / L1):** Vite (or any host) owns fetch/instantiate + typed numeric ABI. Best for proving the boundary with zero glue toolchain.
  2. **UI from Rust (architecture target):** Trunk builds Leptos CSR; UI talks to browser via wasm-bindgen/web-sys; UI talks to kernel either (a) through a thin JS adapter the UI imports, or (b) by loading a second Wasm module—still separate memory; prefer copying small feature/control arrays (ARCHITECTURE).
- **Recommended pin for a CSR Rust UI + separate kernel lesson:** Trunk CSR for the host shell; keep the mapping kernel as the X1-style `cdylib` (or wasm-pack `--target web`/`bundler` only when strings/objects are required). Avoid teaching SSR/`cargo-leptos` as the default for this player.
- Calling the kernel **from Rust UI** without going through JS still crosses a module boundary: either link crates into one Wasm (loses plugin isolation) or invoke a second instance via JS/`wasm-bindgen` imports. Plugin architecture favors the second instance.

### Gaps
- No public, version-locked Leptos+Trunk+separate-kernel monorepo example was fetched that matches this studio’s exact plugin gallery; coexistence recipe is inferred from docs + ARCHITECTURE + X1, not from a single upstream tutorial.
- Whether Leptos 0.9.0-rc1 changes CSR setup relative to 0.8.23 was not audited beyond crates.io version listing.

---

## Where do DOM ownership conflicts arise when Rust UI and Three.js/canvas coexist?

### Takeaway
Conflicts arise when **two frameworks both believe they own the same DOM subtree or the same animation/audio clock**. Leptos should own semantic controls; Three.js/WebGL should own a **handed-off canvas** inside a stable container; the host owns one outer `requestAnimationFrame` and one `AudioContext`.

### Cited Findings
- Leptos explicitly warns: JS libraries that **manipulate DOM state** (e.g. rich text editors) assume they are the source of truth; “separate their responsibilities” from Leptos. React-tied libraries are especially hard. — [Leptos web_sys chapter](https://book.leptos.dev/web_sys.html)
- Escape hatch: `NodeRef::get` yields typed `web_sys` elements for direct manipulation when the declarative view is not enough. — [Leptos web_sys chapter](https://book.leptos.dev/web_sys.html)
- Studio SOURCES platform note (2026-11-24): “Keep renderer-owned canvas/DOM separate from Rust UI-owned DOM” citing Leptos interop. — local `SOURCES.md`; [Leptos web_sys](https://book.leptos.dev/web_sys.html)
- ARCHITECTURE: host owns outer frame scheduler; **adapters must not accidentally start competing loops**; dispose releases graphics resources/listeners, not the host audio context; Wasm does not bypass browser sandbox for audio/GPU. — local `ARCHITECTURE.md`
- WebGL is a **JavaScript API** on HTML `<canvas>` (`WebGLRenderingContext` / `WebGL2RenderingContext`); not a Rust-native surface. — [MDN WebGL API](https://developer.mozilla.org/en-US/docs/Web/API/WebGL_API)
- Web Audio operations live inside an **`AudioContext` graph**; nodes route samples to a destination; timing is context-owned. — [MDN Web Audio API](https://developer.mozilla.org/en-US/docs/Web/API/Web_Audio_API)
- X1 host: one `requestAnimationFrame(animate)` drives feature sampling → kernel → `visualizer.update`; Tidal Orrery module owns the Three.js scene subtree. — experiment `src/main.js`; teacher guide / L3 lesson paths under `rust-wasm-music-visualizer`

### Inferences
- **FUNDAMENTALS conflict map for teaching:**
  | Surface | Owner | Conflict if… |
  | --- | --- | --- |
  | Buttons, labels, params | Leptos / semantic DOM | Three.js or imperative JS rewrites the same nodes |
  | `<canvas>` / WebGL context | Renderer adapter (Three.js) | Leptos re-renders/replaces the canvas node each frame |
  | `AudioContext` + analyser | Browser host (one graph) | Second context or Rive/native audio unmuted |
  | Frame loop | Host scheduler | Adapter starts its own rAF / Three `setAnimationLoop` without coordination |
- Safe coexistence pattern: Leptos mounts a **container** `NodeRef`; on mount, JS/Three creates canvas as child and never lets Leptos diff away that child; updates are **data in, draw out**, not DOM reconciliation of mesh trees.
- Calling Three from Rust via wasm-bindgen imports is possible but does not move GPU ownership into Wasm; glue still calls JS.

### Gaps
- No primary Three.js doc was re-fetched this session for `setAnimationLoop` vs manual rAF; teaching claim about competing loops rests on ARCHITECTURE + X1 code structure + Leptos DOM warning.
- Exact Leptos 0.8/0.9 component pattern for “uncontrolled canvas island” was not copied from an official example beyond `NodeRef` docs.

---

## What versions/docs should be pinned with check dates (wasm-bindgen, web-sys, trunk, leptos)?

### Takeaway
Treat the table below as a **2026-12-02 research snapshot**, not a tested lockfile (same caveat as SOURCES 2026-11-24). Pin **crate + matching wasm-bindgen-cli** together; re-verify before a term.

### Cited Findings

| Package / tool | Observed version | Published / updated | Primary docs | Label |
| --- | --- | --- | --- | --- |
| `wasm-bindgen` | **0.2.130** | crates.io **2026-10-30**; MSRV **1.81** | [Guide](https://wasm-bindgen.github.io/wasm-bindgen/); [docs.rs](https://docs.rs/wasm-bindgen/latest/wasm_bindgen/); [crates.io](https://crates.io/crates/wasm-bindgen); [release 0.2.130](https://github.com/wasm-bindgen/wasm-bindgen/releases/tag/0.2.130) | CUTTING-EDGE pin / FUNDAMENTALS role |
| `web-sys` | **0.3.107** | crates.io **2026-10-30** | [docs.rs/web-sys](https://docs.rs/web-sys/latest/web_sys/); crates.io API | CUTTING-EDGE pin |
| `wasm-pack` | **0.15.1** | crates.io **2026-10-30** | [wasm-pack book](https://wasm-bindgen.github.io/wasm-pack/); [crates.io](https://crates.io/crates/wasm-pack) | CUTTING-EDGE tooling |
| `trunk` | **0.22.2** | crates.io **2026-11-18** | [Trunk configuration](https://trunk-rs.github.io/trunk/guide/configuration/); [crates.io](https://crates.io/crates/trunk) | CUTTING-EDGE tooling |
| `leptos` | Stable **0.8.23**; also **0.9.0-rc1** listed | both dated **2026-10-31** on crates.io | [book CSR](https://book.leptos.dev/getting_started/); [web_sys interop](https://book.leptos.dev/web_sys.html); [CSR deploy](https://book.leptos.dev/deployment/csr.html); [docs.rs/leptos](https://docs.rs/leptos/latest/leptos/) | Prefer **0.8.23** for teaching lock; 0.9 = CUTTING-EDGE |
| Trunk default `wasm_bindgen` tool (when not derived from lock) | Doc/repo sample **0.2.128** | Trunk.toml on GitHub main | [Trunk.toml](https://github.com/trunk-rs/trunk/blob/main/Trunk.toml) | Teaching trap: default ≠ latest crate |
| Prior studio snapshot | wasm-bindgen **0.2.130**, leptos **0.8.23** observed | SOURCES checked **2026-11-24** | local `SOURCES.md` | Aligns with this check for those two |
| Experiment X1 host | `vite` **^7.1.7**, `three` **^0.180.0**, Playwright **^1.65.1** | local `package.json` | experiment repo | Kernel path without wasm-bindgen |
| `vite-plugin-wasm` | **3.6.0** | npm **2026-03-15** | [npm](https://www.npmjs.com/package/vite-plugin-wasm) | Optional Vite path |

- Trunk resolves wasm-bindgen CLI from lockfile/Cargo.toml before falling back to its `[tools]` default; PATH binary must **exact-match** required version. — [Trunk configuration](https://trunk-rs.github.io/trunk/guide/configuration/)
- Known operational hazard: crates.io can publish wasm-bindgen before GitHub CLI binaries exist; Trunk download 404s in that window. — [trunk issue #1078](https://github.com/trunk-rs/trunk/issues/1078) (opened 2026-06-14; still useful as a teaching “pin deliberately” story)
- `web_sys` is feature-gated; unstable APIs (e.g. WebGPU) need `RUSTFLAGS=--cfg=web_sys_unstable_apis`. — [Leptos web_sys chapter](https://book.leptos.dev/web_sys.html)

### Inferences
- Lesson pin table should show **checked date**, **crate version**, **CLI version**, and the trap: “Trunk’s default wasm-bindgen may lag crates.io.”
- For classroom: lock **leptos 0.8.x + matching wasm-bindgen**, not floating `0.9.0-rc1`, unless the cohort explicitly tests the RC.
- X1’s raw Wasm path intentionally **does not** pin wasm-bindgen—teach that as a valid FUNDAMENTALS subset when the ABI is only `f32` exports.

### Gaps
- Exact `wasm-bindgen-cli` binary version string on crates.io/GitHub releases for 0.2.130 was confirmed via release tag, but this session did not run `wasm-bindgen --version` locally.
- `js-sys` version (usually paired with wasm-bindgen) was not separately fetched.
- Network fetch of full crates.io JSON for leptos/trunk/web-sys **succeeded**; no fetch failures for the primary version pins above.

---

## What deliberately broken cases teach the boundary well (unclamped exports, competing rAF loops, SSR accidental complexity)?

### Takeaway
Best demos make **ownership and contracts fail loudly**: unbounded kernel outputs, two animation loops, two audio clocks, DOM double-ownership, and accidental SSR/hydration when CSR was the goal.

### Cited Findings
- Published **L1** already uses unclamped mapping as the deliberately broken variation: return unclamped value → silence/bounded-output tests fail; point is the contract. — [L1 lesson](https://github.com/ruvebal/web-atelier-udit) local path `web-foundations/docs/lessons/en/rust-wasm-music-visualizer/l1-rust-browser-boundary/index.md`
- Kernel tests hostile inputs (NaN/Inf) to keep outputs finite/bounded. — experiment `rust/src/lib.rs` test module
- ARCHITECTURE: adapters must not start competing frame loops; `requestAnimationFrame` schedules drawing, not sample-accurate audio; host increments epoch on seek discontinuities. — local `ARCHITECTURE.md`
- Leptos Getting Started contrasts CSR (Trunk, simpler mental model) vs SSR (slower iteration, hydration complexity, dual compile). — [Leptos Getting Started](https://book.leptos.dev/getting_started/)
- Leptos DOM/JS warning: shared “source of truth” with DOM-mutating libraries. — [Leptos web_sys](https://book.leptos.dev/web_sys.html)
- MDN Memory: after `grow()`, previous `ArrayBuffer` views detach—stale typed-array views are a classic silent bug. — [MDN WebAssembly.Memory](https://developer.mozilla.org/en-US/docs/WebAssembly/Reference/JavaScript_interface/Memory)
- ARCHITECTURE: do not promise interchangeable raw `.wasm` without glue; independently built modules have own glue/memory; borrowed Wasm views must not outlive growth. — local `ARCHITECTURE.md`
- ARCHITECTURE / Rive note: second audio clock if Rive audio left unmuted. — local `ARCHITECTURE.md`

### Inferences
- **Recommended broken labs (FUNDAMENTALS):**
  1. **Unclamped export** — already in L1; keep; do not re-teach as novel in a Rust-UI lesson, only cite.
  2. **Competing rAF** — enable Three’s internal loop *and* host rAF; students observe double updates / fighting transforms (qualitative; no FPS claims).
  3. **SSR accidental complexity** — start students with `cargo-leptos`/SSR template for a static player that needs no SEO; contrast compile times and mental model with Trunk CSR (Leptos book’s own trade-off language).
  4. **DOM fight** — Leptos `view!` that recreates the canvas parent each signal tick while Three holds a dead context.
  5. **Stale memory view** — if teaching wasm-bindgen byte buffers: hold a `Uint8Array` across an allocation that grows memory; read garbage/throws (MDN detach semantics).
  6. **Second AudioContext** — create a context in UI Wasm and another in JS host; metres diverge (platform graph ownership).
- Avoid broken cases that require measuring latency/FPS; keep them **contract/ownership** failures.

### Gaps
- No published upstream “competing rAF” tutorial was fetched; the teaching case is studio-derived from ARCHITECTURE + X1 single-loop design.
- Exact failure mode of Leptos SSR hydration mismatches with a canvas island was not empirically reproduced in this research pass.

---

## How does this connect to existing X1 Tidal Orrery / rust-wasm-music-visualizer lessons without re-teaching L1?

### Takeaway
L1 already owns **numeric ABI + clamp + browser-owned audio/GPU**. A Rust-frontend boundary lesson should start **after** that path and add **UI-host ownership** (Trunk/Leptos/glue vs Vite/JS controls), citing Tidal Orrery as the renderer island—not repeating the kernel walkthrough.

### Cited Findings
- L1 master idea: “browser owns orchestration; Rust owns a small, testable mapping function”; exit ticket: why browser owns decoding/rendering. — local L1 `index.md`
- EXPERIMENT-LINK: L1 seam is `rust/src/lib.rs` + `src/main.js`; L3 seam is Tidal Orrery Three.js module. — local `EXPERIMENT-LINK.md`
- X1 report: proves kernel → features → GPU scene; **does not prove Rust-rendered UI**; HTML controls are intentional host boundary. — local `PHASE-X1-REPORT.md`
- Track/teacher materials: Tidal Orrery is the served spatial metaphor; student replaces visualizer module, not the analyser. — local track `rust-wasm-music-visualizer/index.md`; `TEACHER-GUIDE.md`
- ARCHITECTURE proposes Leptos CSR as default UI while X1 shipped Vite/JS UI—explicit future gap. — local `ARCHITECTURE.md` vs `PHASE-X1-REPORT.md`
- SOURCES already lists wasm-bindgen, Leptos CSR, and “renderer-owned canvas vs Rust UI DOM” as platform notes (2026-11-24). — local `SOURCES.md`

### Inferences
- **Do not re-teach L1:** skip `extern "C"`, clamp pedagogy, silence fixture, and “Wasm is not automatically faster.” Link L1 for those.
- **New lesson delta (Rust frontend / build-runtime boundary):**
  - What Trunk/wasm-bindgen **glue** adds beyond raw `WebAssembly.instantiate`.
  - Why UI Wasm and kernel Wasm are separate artifacts (plugin memory isolation).
  - Where Leptos stops and the Tidal Orrery canvas begins (`NodeRef` island).
  - Why CSR is the studio default and SSR is a deliberate non-goal for the player.
  - How Vite+kernel (X1) and Trunk+Leptos (target) can share the **same kernel ABI**.
- Use Tidal Orrery only as **owned renderer evidence**: “this module already has dispose/update; your Rust UI must not absorb it.”

### Gaps
- Sibling repo root `package.json` was **not found** at `/Users/ruvebal/projects/ruvebal/scholar/udit/rust-wasm-music-visualizer/package.json`; the live stack inspected is `web-foundations/private/x1-vertical-slice/` only (per EXPERIMENT-LINK).
- No student-facing “L0 Rust UI” page exists yet in the lesson tree; connection guidance is for authors of the new RUST-FRONTEND lesson.

---

## Cross-cutting pin list for authors (quick reference)

**FUNDAMENTALS (platform):** Wasm needs JS for DOM/WebGL/Web Audio; separate instances ⇒ separate memories; one host frame loop; one audio graph; canvas is a browser GPU surface.

**CUTTING-EDGE (re-check before term):** leptos `0.8.23` (avoid teaching on `0.9.0-rc1` until locked), trunk `0.22.2`, wasm-bindgen `0.2.130` (+ matching CLI), web-sys `0.3.107`, wasm-pack `0.15.1`, vite-plugin-wasm `3.6.0` if staying on Vite for the UI shell.

**Studio truth as of X1:** kernel path is already proven without wasm-bindgen; Rust UI host is the missing vertical-slice claim.

### Fetch status (2026-12-02)
- Succeeded: crates.io (leptos, trunk, web-sys via API), crates.io/npm search hits for wasm-bindgen/wasm-pack/vite-plugin-wasm, wasm-bindgen guide + CLI page, Leptos getting started + web_sys + CSR deploy, Trunk configuration, MDN WebAssembly / Memory / WebGL / Web Audio, local ARCHITECTURE/SOURCES/X1/L1/experiment manifests.
- Failed / missing: none of the primary URL fetches above failed; local root `rust-wasm-music-visualizer/package.json` absent (use `x1-vertical-slice/package.json` instead).
