# Rust frontend frameworks & toolchain SOTA (as of Dec 2026)

Research date: 2026-12-02. Versions and MSRVs taken from crates.io / official docs fetches; mark gaps where a fetch failed. Bundle-size numbers appear only when quoted from vendor docs ([PLATFORM]). Separate **FUNDAMENTALS** (ownership, Wasm boundary, who owns the DOM) from **CUTTING-EDGE** (crate minors, feature flags). Claims tagged **[practitioner]** vs **[HE pedagogy]** where relevant.

---

## Which frameworks are actively maintained and used for real CSR web UIs in 2025–2026?

### Takeaway
Leptos, Dioxus, and egui/eframe show the strongest late-2025–2026 release cadence for browser UIs; Yew remains shipped and CSR-capable but quieter after spring 2026; Sycamore is maintained at smaller scale. All of Leptos/Yew/Dioxus/Sycamore support genuine DOM CSR; egui is a different category (immediate-mode canvas GUI that happens to run in the browser).

### Cited Findings
- Leptos stable **0.8.23** published 2026-10-31; **0.9.0-rc1** same day; crates.io lists MSRV **1.88**, ~2.2M recent downloads, 732 dependents — [crates.io/leptos](https://crates.io/crates/leptos); [GitHub releases](https://github.com/leptos-rs/leptos/releases).
- Leptos official book presents CSR (Trunk) and SSR/hydration (`cargo-leptos`) as first-class paths for SPA-style and full-stack apps — [book.leptos.dev/getting_started](https://book.leptos.dev/getting_started/).
- Dioxus stable **0.7.10** (2026-07-30); **0.8.0-alpha.4** (2026-11-27); MSRV **1.85.0**; ~1.57M recent downloads — [crates.io/dioxus](https://crates.io/crates/dioxus). Official docs: “The Web is the best-supported target platform for Dioxus” — [dioxuslabs.com web guide](https://dioxuslabs.com/learn/0.7/guides/platforms/web/).
- Yew **0.22.0** announced Nov/Dec 2025 (“For Real This Time”) with ergonomics and WASI SSR notes — [yew.rs blog](https://yew.rs/blog/2025/11/29/release-0-22); **0.23.0** on crates.io dated **2026-03-10**, MSRV **1.84.0**, ~477k recent downloads — [crates.io/yew](https://crates.io/crates/yew). Community discussion in early 2025 worried about maintenance bus-factor; a maintainer stepped down May 2025 — [Discussion #3789](https://github.com/yewstack/yew/discussions/3789); [Discussion #3863](https://github.com/yewstack/yew/discussions/3863).
- Sycamore stable **0.9.4** (2026-10-06); **0.10.0-beta.1** (2026-11-09); MSRV **1.99**; ~23k recent downloads, 19 dependents — [crates.io/sycamore](https://crates.io/crates/sycamore); site claims signals, SSR/hydration, Trunk examples — [sycamore.dev](https://sycamore.dev/).
- egui **0.38.0** / eframe **0.38.0** published **2026-12-01**, MSRV **1.95**; eframe README states web via Wasm + WebGPU/WebGL2 and explicitly lists DOM/a11y limitations — [crates.io/egui](https://crates.io/crates/egui); [crates.io/eframe](https://crates.io/crates/eframe).
- Trunk positions itself as the generic wasm-bindgen bundler and names Yew and Leptos as popular options — [trunk docs](https://trunk-rs.github.io/trunk/).

### Inferences
- For “real CSR web UI” in the React-comparable sense (HTML/DOM components), **Leptos and Dioxus** are the liveliest 2026 choices; **Yew** is still a valid CSR stack but release frequency and community chatter suggest higher maintenance risk for a multi-year curriculum pin.
- **egui/eframe** is actively maintained and widely downloaded, but teaching it as a “frontend framework” alongside React teaches immediate-mode + canvas, not the DOM component model — useful as an ADR contrast, not as the default FE unit.
- crates.io download totals are a **weak signal** only (shared with native/desktop uses for Dioxus/egui).

### Gaps
- No authoritative public census of production CSR deployments per framework for 2025–2026; production usage claims remain anecdotal/[practitioner].
- Exact “real usage” ranking cannot be inferred from stars or downloads alone.

---

## What are current stable versions (docs.rs / crates.io / books), MSRV, and toolchain shape?

### Takeaway
Pin **stable** crates for teaching (Leptos 0.8.x, Dioxus 0.7.x, Yew 0.23, Sycamore 0.9.x, egui/eframe 0.38). Toolchain splits: **Trunk** for CSR wasm-bindgen apps; **cargo-leptos** for Leptos SSR/hydrate; **dioxus-cli (`dx`)** for Dioxus; **wasm-bindgen** version must match CLI. WASI/cargo-component is orthogonal and not the default browser UI path.

### Cited Findings

#### Version / MSRV snapshot (fetched 2026-12-02)

| Crate / tool | Stable on crates.io | Pre-release | MSRV (crates.io) | Source |
| --- | --- | --- | --- | --- |
| `leptos` | 0.8.23 | 0.9.0-rc1 | 1.88 | [crates.io/leptos](https://crates.io/crates/leptos) |
| `leptos_axum` | 0.8.10 | 0.9.0-rc1 | 1.88 | [crates.io/leptos_axum](https://crates.io/crates/leptos_axum) |
| `dioxus` | 0.7.10 | 0.8.0-alpha.4 | 1.85.0 | [crates.io/dioxus](https://crates.io/crates/dioxus) |
| `dioxus-web` | 0.7.10 | 0.8.0-alpha.3 | (see crate) | [crates.io/dioxus-web](https://crates.io/crates/dioxus-web) |
| `dioxus-cli` | 0.7.11 | 0.8.0-alpha.4 | 1.82.0 | [crates.io/dioxus-cli](https://crates.io/crates/dioxus-cli) |
| `yew` | 0.23.0 | — | 1.84.0 | [crates.io/yew](https://crates.io/crates/yew) |
| `sycamore` | 0.9.4 | 0.10.0-beta.1 | 1.99 | [crates.io/sycamore](https://crates.io/crates/sycamore) |
| `egui` / `eframe` | 0.38.0 | — | 1.95 | [crates.io/egui](https://crates.io/crates/egui); [crates.io/eframe](https://crates.io/crates/eframe) |
| `trunk` | 0.22.2 | — | 1.96.1 | [crates.io/trunk](https://crates.io/crates/trunk) |

Note: **leptos 0.8.23** vs **leptos_axum 0.8.10** — patch lines are not identical; curriculum lockfiles must pin a compatible set, not “latest of each independently.”

#### Toolchain shape

- **Leptos CSR:** `cargo add leptos --features=csr` + Trunk; book analogy: CSR ≈ React SPA, SSR ≈ Next.js — [book.leptos.dev/getting_started](https://book.leptos.dev/getting_started/).
- **Leptos SSR:** `cargo-leptos` builds server + client wasm, manages wasm-bindgen-cli matching lockfile; CSR mode not what cargo-leptos targets (“client-side rendering mode not supported” for its hydration build path) — [github.com/leptos-rs/cargo-leptos](https://github.com/leptos-rs/cargo-leptos/).
- **Leptos features:** exactly one of `csr` | `ssr` | `hydrate` per build target — [docs.rs/leptos](https://docs.rs/leptos/latest/leptos/).
- **Dioxus web:** `dioxus` + `dioxus-web`, `dx serve --web` / `dx new`; JS interop via `document::eval` or `web-sys`/`gloo` — [web guide](https://dioxuslabs.com/learn/0.7/guides/platforms/web/); [dioxus-cli](https://crates.io/crates/dioxus-cli).
- **Yew / Sycamore CSR:** Trunk + `wasm32-unknown-unknown` (Trunk overview; Sycamore README Trunk example) — [trunk](https://trunk-rs.github.io/trunk/); [crates.io/sycamore README](https://crates.io/crates/sycamore).
- **wasm-bindgen:** cargo-leptos documents hard patch-version match between crate and `wasm-bindgen-cli` — [cargo-leptos README](https://github.com/leptos-rs/cargo-leptos/).
- **WASI / cargo-component:** Bytecode Alliance discussed **archiving cargo-component** (Aug 2025–Nov 2026); prefer native `wasm32-wasip2` / docs on component-model site for components — [Zulip archive](https://bytecodealliance.github.io/zulip-archive/stream/407292-cargo-component/topic/On.20archiving.20cargo-component.html); [component-model Rust page](https://component-model.bytecodealliance.org/language-support/creating-runnable-components/rust.html). Browser WASI is shim/jco territory, **not** the Leptos/Yew/Dioxus default UI pipeline — [jco preview2-shim](https://github.com/bytecodealliance/jco/blob/main/packages/preview2-shim/README.md).

### Inferences
- **FUNDAMENTALS toolchain for undergrads:** `rustup target add wasm32-unknown-unknown` + **Trunk 0.22.x** + `wasm-bindgen` (version-locked) covers Leptos CSR, Yew, Sycamore without introducing Axum.
- **CUTTING-EDGE / second unit:** `cargo-leptos` + `leptos_axum` or `dx` + fullstack features — higher cognitive load (dual binaries, feature flags, hydration).
- Curriculum should pin **edition of docs book** (e.g. Dioxus learn/0.7) to match crate major.

### Gaps
- Exact `wasm-bindgen` crate version in each framework’s lockfile was not resolved in this pass (depends on resolved Cargo.lock).
- Fetch of `https://yew.rs/docs/getting-started/project-setup` returned **404**; use [yew.rs](https://yew.rs) / crates.io / GitHub releases for Yew setup until docs path is confirmed.
- `cargo-leptos` crates.io version number not separately fetched; install via `cargo install --locked cargo-leptos` per upstream README.

---

## How do they compare: signals vs VDOM, SSR/hydration, bundle size (official only), Canvas/WebGL interop?

### Takeaway
Fine-grained **signals** (Leptos, Sycamore; Dioxus signals + VDOM renderer) vs classic **VDOM** (Yew; Dioxus DOM updates) vs **immediate mode** (egui). SSR/hydration is first-class in Leptos, Dioxus fullstack, Sycamore, and Yew features — but CSR-only teaching can avoid it. Bundle-size anecdotes exist in Dioxus official docs; do not invent cross-framework benchmarks. Canvas/WebGL typically means **NodeRef / raw `web-sys`** (DOM frameworks) or **owning the GL/GPU surface** (egui).

### Cited Findings

#### Reactivity / render model
- Leptos book: VDOM frameworks (React, Yew, Dioxus) rerun render functions and reconcile; fine-grained frameworks (Solid, Sycamore, Leptos) rerun small reactive closures; **component functions run once** — [reactivity interlude](https://book.leptos.dev/reactivity/interlude_functions.html).
- Leptos GitHub FAQ contrast with Yew: VDOM vs fine-grained DOM updates — [leptos-rs/leptos](https://github.com/leptos-rs/leptos/).
- Sycamore: “without a cumbersome virtual DOM”; lists Leptos as similar signals peer and Dioxus as VDOM + signals for multi-platform — [crates.io/sycamore README](https://crates.io/crates/sycamore); [sycamore.dev](https://sycamore.dev/).
- Dioxus README: “signals-based state management” + `rsx!`; web renderer via `dioxus-web` — [crates.io/dioxus](https://crates.io/crates/dioxus).
- Yew: JSX-like `html!`, React-familiar; not 1.0; features include csr/ssr/hydration — [crates.io/yew](https://crates.io/crates/yew).
- egui: immediate-mode GUI; eframe web uses WebGPU or WebGL2, “almost nothing else from the web tech stack” — [eframe crates.io README](https://crates.io/crates/eframe).

#### CSR vs SSR / hydration
- Leptos: CSR Trunk vs SSR+hydration via cargo-leptos; islands mode feature documented — [getting started](https://book.leptos.dev/getting_started/); [docs.rs/leptos](https://docs.rs/leptos/latest/leptos/).
- Dioxus: CSR as “App” architecture (skeleton HTML + wasm); SSR as “Site”; hydration for fullstack — [SSR essentials](https://dioxuslabs.com/learn/0.7/essentials/fullstack/ssr/); [web guide](https://dioxuslabs.com/learn/0.7/guides/platforms/web/).
- Sycamore: isomorphic SSR + hydrate feature; target-arch detection for DOM vs SSR — [docs.rs/sycamore-web](https://docs.rs/sycamore-web/latest/sycamore_web/); [sycamore.dev](https://sycamore.dev/).
- Yew 0.22+: WASI support for SSR noted in release blog; hydration fixes in 0.22 changelog — [release blog](https://yew.rs/blog/2025/11/29/release-0-22); [GitHub release](https://github.com/yewstack/yew/releases/tag/yew-v0.22.0).

#### Bundle size ([PLATFORM] only — no invented numbers)
- Dioxus web docs: “roughly equivalent to the size of a React build (**70kb vs 65kb**)” and claims faster load because Wasm can compile while streaming — [dioxuslabs.com/learn/0.7/guides/platforms/web](https://dioxuslabs.com/learn/0.7/guides/platforms/web/).
- Dioxus marketing README: “Build WebApps weighing **less than 50kb**” (optimization/bundling claim) — [crates.io/dioxus](https://crates.io/crates/dioxus).
- Historical (2023) Dioxus issue: CLI release builds larger than Trunk before wasm-opt integration — [Issue #1022](https://github.com/DioxusLabs/dioxus/issues/1022) (status of 2026 CLI vs Trunk sizes not re-measured here).
- No Leptos/Yew/Sycamore official numeric bundle comparison fetched in this pass beyond qualitative performance claims on Leptos homepage cited by secondary press — [The New Stack, Jan 2025](https://thenewstack.io/want-a-web-framework-for-rust-not-javascript-try-leptos/) (secondary; treat vendor benchmarks cautiously).

#### JS interop & Canvas / WebGL
- Shared FUNDAMENTAL: `wasm-bindgen` + `web-sys` / `js-sys` for browser APIs — wasm-bindgen WebGL example — [wasm-bindgen WebGL](https://wasm-bindgen.github.io/wasm-bindgen/examples/webgl.html).
- Yew: `NodeRef` on `<canvas>`, cast to `HtmlCanvasElement`, WebGL in `rendered`; official example — [yew webgl example](https://github.com/yewstack/yew/blob/master/examples/webgl/src/main.rs); [Refs docs](https://yew.rs/docs/advanced-topics/struct-components/refs); [web-sys docs](https://yew.rs/docs/concepts/basic-web-technologies/web-sys).
- Dioxus: `document::eval` for raw JS; or `web-sys`/`gloo` when web-only — [web guide](https://dioxuslabs.com/learn/0.7/guides/platforms/web/).
- egui/eframe: framework **is** the WebGL/WebGPU app; not a DOM component tree with an embedded canvas island — [eframe README](https://crates.io/crates/eframe).

### Inferences
- Teaching map for React-aware students: **Yew ≈ React mental model** (VDOM + hooks/components); **Leptos/Sycamore ≈ Solid**; **Dioxus ≈ React JSX + signals + multi-platform CLI**; **egui ≈ Dear ImGui / tooling UI**.
- Canvas modules in a DOM curriculum should teach **ref + `web-sys`** once, reusable across Leptos/Yew/Dioxus; egui is a separate lab if the course already covers 2.5D/WebGL.
- SSR/hydration is optional complexity for a second-paradigm FE unit; official books all warn CSR SEO/load tradeoffs.

### Gaps
- No official Leptos/Yew numeric hello-world wasm size fetched from primary docs in this pass.
- Leptos-specific Canvas NodeRef recipe not fetched; pattern is expected to mirror Yew via `web-sys` but should be verified before lab authoring.
- Cross-framework performance tables from third-party blogs omitted unless primary-sourced.

---

## What is the honest teaching cost vs React for a second-paradigm FE course unit?

### Takeaway
Expect **higher fixed cost** than React (Rust ownership at the Wasm/DOM boundary, slower rebuilds, weaker HMR than Vite) and a **reactivity paradigm shift** if choosing Leptos/Sycamore (Solid-like, not React). CSR-only Leptos/Yew/Dioxus is teachable to students who already know React + a small Rust/Wasm kernel; SSR fullstack is a different course-week budget. [HE pedagogy] vs [practitioner] mixed below.

### Cited Findings
- Leptos book maps CSR≈React and SSR≈Next.js / SolidStart for JS migrants — [getting started](https://book.leptos.dev/getting_started/); intro: most similar to Solid/Sycamore — [book.leptos.dev](https://book.leptos.dev/).
- UoA course tech demo (CS732/SOFTENG750): Leptos CSR chosen for React comparison; Trunk ≈ Vite for serve/build but **slower**, **no HMR**, full refresh loses state; author notes 0.6→0.8 migration pain — [hwan513/leptos-tech-demo](https://github.com/hwan513/leptos-tech-demo) **[HE pedagogy]**.
- Practitioner Reddit (Apr 2025): CSR Leptos rewarding but SSR confusing; compile times and component complexity cited as reasons to prefer JS + wasm-bindgen for small apps — [r/rust thread](https://www.reddit.com/r/rust/comments/1k5vxdr/leptos_vs_js_frameworks/) **[practitioner]**.
- The New Stack (Jan 2025): secondary overview; quotes earlier “usable if you contribute missing pieces” framing — treat as press, not curriculum contract — [thenewstack.io](https://thenewstack.io/want-a-web-framework-for-rust-not-javascript-try-leptos/).
- egui official: web lacks normal page search, weak mobile text, experimental a11y — unsuitable as default “accessible web UI” teaching target — [eframe README](https://crates.io/crates/eframe) **[PLATFORM]**.
- Yew still documents React/JSX familiarity as onboarding path — [crates.io/yew](https://crates.io/crates/yew).

### Inferences
- **Cost stack for undergrads (honest):**
  1. FUNDAMENTALS already assumed: ownership, `Result`/`Option`, `wasm32` boundary, JS glue exists.
  2. New: framework macros (`view!`/`html!`/`rsx!`), signals-or-VDOM update model, feature-flagbed crates, Trunk/`dx` workflow.
  3. Optional tax: Axum + hydration + server functions (Leptos/Dioxus fullstack) — defer unless course owns full-stack Rust.
- Closest **transfer** from React hooks: **Yew** or **Dioxus** `rsx!`. Best **second paradigm** (why Wasm FE exists beyond “React in Rust”): **Leptos signals** (Solid contrast).
- Do not promise Vite-class DX; promise type-safe shared models and a clear Wasm boundary story.

### Gaps
- No published UDIT-specific pilot grades/time-on-task data in this research pass.
- Classroom hours estimate (e.g. “N contact hours”) would be curriculum design, not sourced fact — left for ADR author.

---

## What should a curriculum pin as default vs ADR comparison alternatives?

### Takeaway
**Default pin (CSR teaching unit):** Leptos **0.8.x** + Trunk **0.22.x** + `leptos` `csr` feature — strongest book, active releases, Solid-contrast pedagogy, Axum optional later. **ADR alternatives:** Dioxus 0.7 (multi-platform / React-like DX), Yew 0.23 (VDOM familiarity, quieter maintenance), Sycamore 0.9 (signals peer, smaller community), egui/eframe 0.38 (immediate-mode / WebGL lab, not DOM FE default).

### Cited Findings
- Leptos book + docs.rs remain the densest free structured curriculum surface among peers — [book.leptos.dev](https://book.leptos.dev/); [docs.rs/leptos](https://docs.rs/leptos/latest/leptos/).
- Dioxus positions web as best-supported platform and invests in `dx` CLI / 0.7 docs site — [web guide](https://dioxuslabs.com/learn/0.7/guides/platforms/web/); [dioxuslabs.com](https://dioxuslabs.com).
- Yew 0.22/0.23 prove continued life after 2023’s long 0.21 gap, but 9 months without a newer crates.io release by Dec 2026 after 0.23.0 (2026-03-10) is a maintenance signal vs Leptos/Dioxus/egui cadence — [crates.io/yew](https://crates.io/crates/yew).
- Sycamore self-describes smaller community vs Leptos — [crates.io/sycamore README](https://crates.io/crates/sycamore).
- egui maintainers explicitly scope web use to performance/responsiveness over a11y/mobile text — [eframe README](https://crates.io/crates/eframe).
- Trunk remains the shared CSR bundler for non-Dioxus stacks — [trunk](https://trunk-rs.github.io/trunk/).

### Inferences
- **Recommended default (curriculum ADR):**
  - Pin: `leptos = "=0.8.23"` (or lockfile-pin within 0.8), Trunk 0.22.x, `wasm32-unknown-unknown`.
  - Lab path: CSR counter → signals → `web-sys` canvas island → fetch to existing API.
  - Explicit non-goals for the unit: SSR, islands, server functions, WASI components.
- **ADR comparison matrix (one lecture / reading):**

  | Option | Why show it | Why not default |
  | --- | --- | --- |
  | Dioxus 0.7 | `rsx!`, `dx`, cross-platform story | Heavier product surface; dual 0.7/0.8 alpha confusion |
  | Yew 0.23 | React transfer, mature examples (WebGL) | Slower release cadence; not 1.0 |
  | Sycamore 0.9 | Signals twin to Leptos | Smaller ecosystem/docs gravity |
  | egui 0.38 | Immediate-mode + GPU web | Not HTML/DOM FE; a11y limits |

- **FUNDAMENTALS module (shared, framework-agnostic):** ownership across the Wasm FFI, who owns DOM nodes, `wasm-bindgen` string/JsValue costs, Trunk asset pipeline.
- **CUTTING-EDGE appendix (optional):** Leptos 0.9 RC, Dioxus 0.8 alpha, lazy/code-splitting features, WASI browser shims — label as unstable.

### Gaps
- Final pin versions should be re-checked on the semester freeze date (crates move).
- Integration with existing Web Atelier “small Rust/Wasm kernel” materials not audited in this pass.
- Blackboard/LMS packaging and Codespaces image size for Trunk + wasm target not measured.

---

## Quick reference: FUNDAMENTALS vs CUTTING-EDGE

### FUNDAMENTALS (teach regardless of framework pin)
- Rust ownership/borrowing at UI state boundaries; `'static` closures / `Rc`/`Clone` patterns in components.
- `wasm32-unknown-unknown` vs native; JS loader snippet always present for CSR.
- DOM ownership: framework-managed nodes vs `NodeRef`/`web-sys` escape hatches for canvas.
- Tooling: rustup target, Trunk or `dx`, wasm-bindgen version pinning.

### CUTTING-EDGE (do not freeze into core learning outcomes)
- Leptos 0.9 RC APIs, islands, lazy feature gates.
- Dioxus 0.8 alpha, hotpatch, native WGPU renderer experiments.
- WASI Preview 2/3 in the browser via jco shims; cargo-component archival trajectory.
- Vendor bundle-size marketing numbers without reproducing builds in CI.
