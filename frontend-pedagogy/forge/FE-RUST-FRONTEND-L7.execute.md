<!-- executable · Rust FE forge · L7 · paste this file as the agent prompt -->

# EXECUTE — Rust Frontend L7 (UI host ownership)

**Repo:** `web-atelier-udit`  
**Contract (do not rewrite):** [`../fe-rust-frontend-forge.mdc`](../fe-rust-frontend-forge.mdc)  
**Parent triad:** [`../fe-unit-forge.mdc`](../fe-unit-forge.mdc)  
**SOTA report:** [`../DEV_PLAN/RUST-FRONTEND/reports/Rust frontend SOTA 2026.md`](../DEV_PLAN/RUST-FRONTEND/reports/Rust%20frontend%20SOTA%202026.md)  
**Prior studio pack:** [`../DEV_PLAN/RUST-WASM-MUSIC-VISUALIZER/`](../DEV_PLAN/RUST-WASM-MUSIC-VISUALIZER/)  
**Profield field:** `~/src/profield/fields/fe-rust-frontend-pedagogy.yaml`  
**Building-outputs seed:** `~/src/profield/runs/fe-rust-frontend-pedagogy/20261202T160000Z/BUILDING-OUTPUTS-INGEST.md`  
**Publish rules:** [`.cursor/rules/lesson-publishing-integrity.mdc`](../../.cursor/rules/lesson-publishing-integrity.mdc)

This file is the filled master prompt. The `.mdc` is the procedure. Iterate the forger when the human reviewer rejects a claim.

**Not this run:** Full FE tracks.yml hour rebalance. Reveal.js deck. Spanish twin. Merging kernel into UI crate. SSR/`cargo-leptos` as default. Live Trunk host tag in the experiment repo (mark lesson `draft` until that exists).

Execute **L7 completely** (A→D). Do not skip Step A.

---

# FORGE RUST FE — L7: Rust UI Host · DOM Beside the Canvas

## INPUT

- SEQUENCE: rust-wasm-music-visualizer
- LESSON: L7
- CONTENIDOS anchor: frontier — studio extension (Rust CSR UI host after Wasm kernel literacy)
- HOURS: magistral **1** · lab **3** · ejercicios **1** (studio accounting; do **not** patch FE II `tracks.yml` in this run)
- PREREQS:
  - `/lessons/en/rust-wasm-music-visualizer/`
  - `/lessons/en/rust-wasm-music-visualizer/l1-rust-browser-boundary/`
  - `/lessons/en/rust-wasm-music-visualizer/l3-gpu-3d/`
  - FE I React/component literacy (link only)
- ARTEFACT ROLE: design + stub path for a Leptos CSR control shell that coexists with the X1 Vite/Three host and the same kernel ABI; does not replace Tidal Orrery
- PIN DATE: 2026-12-02 (from SOTA report)
- COHORT: continuing · n < 15 · after Studios 1–3 or as stretch after L6

## STEP A — GROUND BEFORE WRITING

1. Read the SOTA report + `research_notes/Rust frontend SOTA 2026/{frameworks-toolchain,pedagogy-evidence,build-runtime-boundary}.md`.
2. Re-open L1 and L3 master ideas; ARCHITECTURE “UI and application state = Rust + Leptos CSR”; SOURCES platform table.
3. HE anchors allowed in References when already studio-verified elsewhere:
   - Liu, Fan, and Pan 2026 (AI scaffolding / verification — same transfer boundary as sequence index)
   - Wiggins and McTighe 2011 (backward design — design order only)
   - Optional public HE for ownership literacy: Crichton et al. DOI 10.1145/3622841; Almeida et al. RustViz DOI 10.1109/VL/HCC53370.2022.9833121 — only if claims stay within those papers’ scope (ownership pedagogy, **not** Rust-UI-after-kernel efficacy)
4. Declare open question: no HE trial proves “Rust UI after Wasm kernel” for JS/React students.
5. Pins (student table): leptos 0.8.23 · trunk 0.22.2 · wasm-bindgen 0.2.130 observed · web-sys 0.3.107 observed — dated 2026-12-02; lockfile wins.
6. One TTOD architecture/boundaries epigraph by ID.

## STEP B — EMIT

### Paths

- Lesson: `web-foundations/docs/lessons/en/rust-wasm-music-visualizer/l7-rust-ui-host/index.md`
- Register: `web-foundations/docs/_data/lessons.yml`
- Index row: `web-foundations/docs/lessons/en/rust-wasm-music-visualizer/index.md`
- Pack status: `frontend-pedagogy/DEV_PLAN/RUST-FRONTEND/INDEX.md`
- Receipt: `frontend-pedagogy/forge/FE-RUST-FRONTEND-L7.execution.receipt.md`

### B1 / B2 / B3

Follow `fe-rust-frontend-forge.mdc` STEP B. Keep Rust/Trunk fences as **Template** or **Excerpt**. Include deliberately broken variant (competing rAF or canvas parent replaced). Include AI ACCEPT/REJECT requirement.

## STEP C — WIRE

- permalink `/lessons/en/rust-wasm-music-visualizer/l7-rust-ui-host/`
- `status: draft`
- TOC fence exact
- Link from sequence index table

## STEP D — VERIFY

```bash
cd web-foundations && npm run build 2>&1 | grep -iE "liquid warning|error" | head
```

Confirm lesson registered; no internal metadata in built HTML; gap declared; L1 not rewritten.

## OUTPUT CONTRACT

lesson page · index + lessons.yml wiring · forge receipt · one-line statement of evidence this lesson does NOT have.
