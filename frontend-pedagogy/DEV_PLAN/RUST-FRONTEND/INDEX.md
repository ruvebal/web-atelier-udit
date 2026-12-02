# Rust Frontend pedagogy pack

Author: Rubén Vega Balbás, PhD · UDIT · ruvebal@crea-comm.net  
Prepared: 2026-12-02 · Status: **forger + L7 draft for human review**

Extends the [Rust/Wasm Music Visualizer](../RUST-WASM-MUSIC-VISUALIZER/) studio with a **second-paradigm UI host** (Leptos CSR) after the numeric kernel is literate. Depends on Profield field `fe-rust-frontend-pedagogy` and the deep-research building outputs in this folder.

## How to iterate

1. Review the forged lesson: `web-foundations/docs/lessons/en/rust-wasm-music-visualizer/l7-rust-ui-host/`.
2. Reject claims in the **forger**, not only in the lesson: [`../../fe-rust-frontend-forge.mdc`](../../fe-rust-frontend-forge.mdc) + [`../../forge/FE-RUST-FRONTEND-L7.execute.md`](../../forge/FE-RUST-FRONTEND-L7.execute.md).
3. Re-run the execute brief after forger edits.
4. Do not flip L7 to `complete` until a Trunk/Leptos path is tagged in the experiment repo.

## Artefacts

| Artefact | Path | Status |
| --- | --- | --- |
| Profield FieldSpec | `~/src/profield/fields/fe-rust-frontend-pedagogy.yaml` | seeded |
| Building-outputs ingest | `~/src/profield/runs/fe-rust-frontend-pedagogy/20261202T160000Z/BUILDING-OUTPUTS-INGEST.md` | seeded |
| SOTA report | [`reports/Rust frontend SOTA 2026.md`](reports/Rust%20frontend%20SOTA%202026.md) | done |
| Research notes | [`research_notes/Rust frontend SOTA 2026/`](research_notes/Rust%20frontend%20SOTA%202026/) | done |
| Forger | [`../../fe-rust-frontend-forge.mdc`](../../fe-rust-frontend-forge.mdc) | v0 — iterate |
| Execute brief | [`../../forge/FE-RUST-FRONTEND-L7.execute.md`](../../forge/FE-RUST-FRONTEND-L7.execute.md) | filled |
| Execution receipt | [`../../forge/FE-RUST-FRONTEND-L7.execution.receipt.md`](../../forge/FE-RUST-FRONTEND-L7.execution.receipt.md) | this run |
| Student lesson L7 | `web-foundations/.../l7-rust-ui-host/` | **draft · review** |

## Freeze line (from SOTA)

Leptos **0.8.x** CSR + Trunk **0.22.x** + lockfile-matched wasm-bindgen; separate X1 kernel `cdylib`; CSR-only; prerequisites = React + L1–L6 boundary; HE gap declared for sequence efficacy.
