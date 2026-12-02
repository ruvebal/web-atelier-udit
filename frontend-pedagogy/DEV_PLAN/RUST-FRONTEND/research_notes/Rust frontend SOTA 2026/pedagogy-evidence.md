# Pedagogy and HE evidence for teaching Rust / Wasm in front-end curricula

Notes for report synthesis. Source classes are tagged inline as **[HE]** (peer-reviewed education / PL education venues), **[PRACTITIONER]** (industry studies, workshops, course syllabi without controlled learning claims), **[PLATFORM]** (docs / books / tooling), or **[STUDIO]** (local curriculum building outputs). Claims without a URL or resolvable DOI are marked **[BIBLIO-GAP]** or moved to Gaps.

## What HE / SIGCSE / ITiCSE / TOCE studies address teaching Rust, Wasm, or systems languages after a web course?

### Takeaway
There is solid HE/PL-education evidence on *teaching Rust ownership* (concept inventories, visualizations, GC crutches), and thin-to-absent HE evidence on *Rust-as-frontend UI after a Wasm kernel* for students who already know JavaScript/web. No study located here validates that specific sequence as an efficacy claim.

### Cited Findings
- **[HE]** Crichton, Gray, and Krishnamurthi developed the Ownership Inventory from common StackOverflow ownership failures (dangling pointers, overlapping borrows, illegal borrow promotion, lifetime parameters). In a formative study (N=36 TRPL readers with ~1.7 years C/C++ experience), learners often identified *why* the borrow checker rejected code (~64% on Q1) but struggled to construct undefined-behavior counterexamples (~31% Q2a; ~15% with justification) and to fix programs correctly (~46% Q3a). — [CACM research highlight](https://cacm.acm.org/research-highlights/a-grounded-conceptual-model-for-ownership-types-in-rust/); [OOPSLA 2023 DOI](https://doi.org/10.1145/3622841); [arXiv](https://arxiv.org/abs/2309.04134)
- **[HE]** Their TRPL ownership-chapter redesign (permissions / flow-sensitive paths + visualizations) raised multiple-choice Ownership Inventory scores from 48% (N=177 pre) to 57% (N=165 post) in a temporal A/B deployment (p<0.001, Cohen’s d=0.56; N=342 overall reporting). Comprehension questions about the model reached ~72% accuracy; Inventory items remained substantially harder. — [CACM](https://cacm.acm.org/research-highlights/a-grounded-conceptual-model-for-ownership-types-in-rust/); [DOI 10.1145/3622841](https://doi.org/10.1145/3622841)
- **[HE]** Almeida et al. (RustViz, VL/HCC 2022) embedded interactive ownership/borrow timelines in a **week-long** Rust unit inside a large undergraduate PL course (two 80-min lectures, optional discussion, 30-min tutorial, homework). Across four semesters totaling 303 students (mostly C++ background; little prior Rust), homework exercise mean was 5.46/6; non-lexical lifetimes were the weakest item (~30% wrong). Post-unit survey: >85% interested/very interested in using Rust. Authors state the unit + visualizations supported accurate mental models of ownership essentials; they did **not** isolate visualization vs. lecture effects. Advanced topics (lifetime annotations, structs/slices, reborrowing, unsafe) were deliberately omitted. — [open PDF](https://web.eecs.umich.edu/~comar/rustviz-vlhcc22.pdf); [DOI 10.1109/VL/HCC53370.2022.9833121](https://doi.org/10.1109/vl/hcc53370.2022.9833121)
- **[HE]** Coblenz et al. (Bronze GC for Rust; ICSE 2022) ran an RCT with volunteers from a 633-person class (data from 428 students). For a task requiring complex aliasing, students using an optional GC library were more likely to finish in time; successful Bronze users needed ~4 hours vs ~12 hours without GC. Surveys pointed to ownership, borrowing, and lifetimes as primary difficulty sources. — [DOI 10.1145/3510003.3510107](https://doi.org/10.1145/3510003.3510107)
- **[HE]** Hicks and colleagues’ think-aloud study of Rust class students (systems/C prerequisites) observed struggles with automatic deref / Deref coercion, `?` operator semantics, late or hard-to-read errors, and inability to tell whether edits progressed under borrow-checker pressure. — [A Multimodal Study of Challenges Using Rust (PDF)](https://mhicks.me/papers/rust-challenges.pdf)
- **[HE — abstract only]** Yau (ITiCSE 2026 poster/abstract) reports a laboratory study of an IDE plugin for undergraduates in **Rust web programming** labs, citing ownership and the strict compiler as novice barriers. Full methods, effect sizes, and outcome measures were not available in the open abstract page at research time. — [DOI 10.1145/3803401.3812031](https://doi.org/10.1145/3803401.3812031); [ITiCSE program listing](https://iticse.acm.org/2026/program/)
- **[PRACTITIONER / curriculum practice, not efficacy trial]** CMU 17-350/17-650 includes ownership, Wasm browser executables, concurrency, FFI, etc., with systems prerequisites (15-213-level), not a “after React” pathway. — [course page](https://www.cs.cmu.edu/~aldrich/courses/17-350/); [syllabus objectives](https://www.cs.cmu.edu/~aldrich/courses/17-350-fa26/syllabus.html)
- **[PRACTITIONER]** Ferrous Systems workshops treat Rust+Wasm as a 3–4 day industrial curriculum (ownership first, then Wasm bindings); materials state attendees get solid ownership/borrowing but “may not become productive” in the domain after three days. — [teaching-material README](https://github.com/ferrous-systems/teaching-material/); [Wasm workbook](https://ferrous-systems.github.io/wasm-training-2022/)
- **[PRACTITIONER]** HSE Software Engineering seminar lists Wasm-on-Rust as an outcome after borrowing/lifetimes units (integration with JS/Python). — [course page](https://www.hse.ru/en/ba/se/courses/1078116741.html)
- **[HE — adjacent, not Rust]** Searches for “systems language after a web course” surface general systems-intro pedagogy (e.g., Dive into Systems assuming CS1), not Rust/Wasm-after-JS sequence trials. — [SIGCSE 2021 Dive into Systems PDF](https://www.cs.swarthmore.edu/~kwebb/papers/DiveIntoSystemsSIGCSE2021.pdf)
- **[STUDIO]** Local Wasm music-visualizer pack already separates verified didactics (Wiggins/McTighe; Liu et al.) from Rust-specific HE claims and states that corpus search did **not** prove six lessons, grading weights, or competition learning gains. — [SOURCES.md](file:///Users/ruvebal/projects/ruvebal/scholar/udit/web-atelier-udit/frontend-pedagogy/DEV_PLAN/RUST-WASM-MUSIC-VISUALIZER/SOURCES.md); [CURRICULUM.md](file:///Users/ruvebal/projects/ruvebal/scholar/udit/web-atelier-udit/frontend-pedagogy/DEV_PLAN/RUST-WASM-MUSIC-VISUALIZER/CURRICULUM.md)
- **[STUDIO]** Profield field `fe-rust-frontend-pedagogy` explicitly expects `[UNVERIFIED-GAP]` for Rust-frontend-specific classroom trials and frames a second-paradigm Rust UI after JS/React *and* a small Wasm kernel. — [fe-rust-frontend-pedagogy.yaml](file:///Users/ruvebal/src/profield/fields/fe-rust-frontend-pedagogy.yaml)

### Inferences
- HE literature supports teaching **ownership as a dedicated conceptual object** (inventory + visualization + permissions model), typically to students with prior C/C++/systems exposure, not as a free side-effect of a front-end studio.
- A **Wasm kernel that exports pure numeric mappings** (studio L1 pattern) is pedagogically closer to “constrained Rust subset” than to the Ownership Inventory’s hard cases; that reduction is a design inference, not a measured transfer finding.
- Claiming that HE literature “supports” a full **Rust frontend (Leptos/Yew) unit after a Wasm kernel unit** would overread the evidence: available HE work studies Rust language learning or Rust web labs in abstract, not that curriculum edge.

### Gaps
- No TOCE article located in this pass that reports a classroom experiment of Rust UI frameworks for web majors.
- No SIGCSE/ITiCSE full paper found that measures learning when Rust follows a completed JavaScript/React course specifically.
- Yau ITiCSE 2026: abstract only — outcome data unresolved **[BIBLIO-GAP]** until full PDF is read.
- Profield `gap-fields/**/pass1.edited.md` paths requested in the brief were not found on disk; only the FieldSpec YAML exists so far.

## What scaffolding patterns recur (worked examples, prediction, deliberate failure, ownership diagrams)?

### Takeaway
Recurring research-backed patterns for Rust ownership are: ownership/borrow **timelines/diagrams**, teaching **undefined behavior vs. borrow-checker incompleteness**, and **concept-inventory style prediction**. Studio practice already mirrors general CER patterns (worked example → deliberate break → prediction → unaided transfer) while correctly refusing to claim Rust-specific efficacy for that rhythm.

### Cited Findings
- **[HE]** RustViz makes ownership moves, borrows, and drops visible as interactive timelines beside code; lectures used hand-drawn diagrams in the same visual language; assessment asked students to predict drop timing between print lines and explain move/borrow events. — [RustViz PDF](https://web.eecs.umich.edu/~comar/rustviz-vlhcc22.pdf)
- **[HE]** Crichton et al. argue learners lack a model linking static rejection to dynamic safety; pedagogy centers flow-sensitive **permissions on memory paths**, compiler visualizations, and TRPL chapter rewrite; Inventory questions force: predict error → invent UB counterexample → propose fix. — [CACM](https://cacm.acm.org/research-highlights/a-grounded-conceptual-model-for-ownership-types-in-rust/)
- **[HE]** Liu, Fan, and Pan (Int. J. STEM Educ., open access) propose—as **testable implications**, not proven interventions—critique-the-AI phases, planned fading (AI-off subtasks), and verification journals/commit templates that record how outputs were tested. — [DOI 10.1186/s40594-025-00592-w](https://doi.org/10.1186/s40594-025-00592-w)
- **[STUDIO]** Studio lesson structure: master idea, prediction question, complete worked example, deliberately broken variation, product increment, exit check; B3 individual transfer without generative tools. — [CURRICULUM.md](file:///Users/ruvebal/projects/ruvebal/scholar/udit/web-atelier-udit/frontend-pedagogy/DEV_PLAN/RUST-WASM-MUSIC-VISUALIZER/CURRICULUM.md)
- **[STUDIO]** L1 implements: zero-Rust reading of a pure `fn`, worked JS→Wasm→Three.js trace, deliberate unclamped return, ownership diagram of browser vs Rust responsibilities, silence test. — [l1-rust-browser-boundary/index.md](file:///Users/ruvebal/projects/ruvebal/scholar/udit/web-atelier-udit/web-foundations/docs/lessons/en/rust-wasm-music-visualizer/l1-rust-browser-boundary/index.md)
- **[STUDIO]** Backward design from Wiggins and McTighe (2011, printed pp. 8–9) is verified as design-order evidence only, not as proof of 12-hour feasibility. — [SOURCES.md](file:///Users/ruvebal/projects/ruvebal/scholar/udit/web-atelier-udit/frontend-pedagogy/DEV_PLAN/RUST-WASM-MUSIC-VISUALIZER/SOURCES.md)
- **[PLATFORM]** Official Rust book ownership chapters are the deployment vehicle for Crichton’s permissions pedagogy (post-rewrite). — [The Rust Programming Language](https://doc.rust-lang.org/book/)

### Inferences
- For short studios, ownership diagrams should emphasize **system/boundary ownership** (browser audio/GPU vs Rust mapping) *and*, where borrow checking appears, **permissions timelines**—these are different “ownership” meanings and must not be conflated in student language.
- Prediction + deliberate failure in L1 targets **contract/boundary literacy**, which aligns with Crichton’s finding that surface “why rejected” is easier than deeper safety reasoning—but L1’s deliberate failure (unclamped float) is **not** a borrow-checker Inventory item.

### Gaps
- No HE study measures whether “browser vs Wasm kernel ownership diagrams” transfer to later Rust UI lifetime/borrow errors.
- No HE comparison of deliberate-failure scaffolds for Wasm interop vs. for ownership types.

## What are documented failure modes (toolchain friction, borrow-checker wall, framework churn)?

### Takeaway
Documented failure modes cluster on the **borrow-checker / ownership wall**, **opaque progress under compiler errors**, and **ecosystem/library gaps**. Toolchain and Rust-UI framework churn appear heavily in practitioner/platform notes; HE trials rarely isolate frontend-framework churn as an outcome variable.

### Cited Findings
- **[PRACTITIONER / industry study]** Fulton et al. (SOUPS 2021): interviews (n=16) + survey (n=178). Most found Rust harder than other languages (S=59%); plurality needed one week–one month to write compilable programs without frequent `unsafe` (S=41%); 25% needed 1–6 months; six survey respondents still could not. Learning difficulty was a top organizational concern (S=50%). Participants often judged Rust a poor fit for GUI (S=37%) and web apps (S=17%) relative to systems work. Library gaps disliked (S=39%) despite strong tooling/docs praise. — [SOUPS PDF](https://www.cs.umd.edu/~mwh/papers/rust-adoption.pdf)
- **[HE / usability]** Zeng and Crichton (PLATEAU 2018): 2017 community survey cited—25% of people who tried Rust and dropped it found it “too intimidating, too hard to learn, or too complicated”; discourse analysis highlights borrow-checker aliasing restrictions and discovery of unsafe-backed patterns. — [OASIcs open PDF](https://drops.dagstuhl.de/storage/01oasics/oasics-vol067-plateau2018/OASIcs.PLATEAU.2018.5/OASIcs.PLATEAU.2018.5.pdf)
- **[HE]** Coblenz et al.: without GC crutches, complex-aliasing tasks took ~3× longer among finishers and more students failed to finish in time—quantitative evidence of the ownership wall under deadline. — [DOI 10.1145/3510003.3510107](https://doi.org/10.1145/3510003.3510107)
- **[HE]** Hicks multimodal study: students cannot always tell if edits are progress; auto-deref and error timing compound borrow-checker load. — [PDF](https://mhicks.me/papers/rust-challenges.pdf)
- **[HE]** Crichton et al.: learners clone-and-discard or invent non-UB “fixes”; confuse soundness failures with completeness limitations of the checker. — [CACM](https://cacm.acm.org/research-highlights/a-grounded-conceptual-model-for-ownership-types-in-rust/)
- **[STUDIO]** Architecture/sources treat Leptos/Yew/Dioxus as comparison space; pin versions; warn that platform docs are snapshots not lockfiles; postpone wgpu/AudioWorklet; supply toolchain rather than invent install pedagogy. — [ARCHITECTURE.md](file:///Users/ruvebal/projects/ruvebal/scholar/udit/web-atelier-udit/frontend-pedagogy/DEV_PLAN/RUST-WASM-MUSIC-VISUALIZER/ARCHITECTURE.md); [SOURCES.md](file:///Users/ruvebal/projects/ruvebal/scholar/udit/web-atelier-udit/frontend-pedagogy/DEV_PLAN/RUST-WASM-MUSIC-VISUALIZER/SOURCES.md)
- **[STUDIO]** RATIONALE: 12 contact hours are “not a credible allowance” for novices to independently learn Rust ownership + Rust UI framework + GPU + DSP + network media from zero—planning judgement to rehearse, not a measured claim. — [RATIONALE.md](file:///Users/ruvebal/projects/ruvebal/scholar/udit/web-atelier-udit/frontend-pedagogy/DEV_PLAN/RUST-WASM-MUSIC-VISUALIZER/RATIONALE.md)
- **[PLATFORM]** wasm-bindgen / Leptos / Trunk / Vite glue version skew is a live instructional risk (studio platform notes observe version snapshots explicitly). — [SOURCES.md platform table](file:///Users/ruvebal/projects/ruvebal/scholar/udit/web-atelier-udit/frontend-pedagogy/DEV_PLAN/RUST-WASM-MUSIC-VISUALIZER/SOURCES.md)

### Inferences
- Short studio formats should treat the borrow-checker wall as **intrinsic load** to minimize (narrow API surface, prebuilt toolchain, avoid lifetime-heavy UI first) rather than something a single diagram dissolves.
- Framework churn for Rust CSR UI is a **practitioner risk** the curriculum should declare; it is not yet a HE-measured “failure mode study” comparable to ownership.

### Gaps
- No HE measurement of rustup/wasm-pack/trunk install failure rates in front-end cohorts.
- No controlled comparison of Leptos vs Yew vs “JS host + Rust kernel” on learning outcomes or time-to-green-build.
- Full Bronze paper body timed out on fetch in this pass; quantitative claims above rely on DOI landing abstract/synthesis and should be re-checked against the PDF before public citation polish.

## How should CRITICAL STEM / AI-assisted coding rules apply when students use AI for Rust UI boilerplate?

### Takeaway
Apply the studio’s existing ACCEPT/REJECT + AI-off transfer discipline, justified by AI-programming HE as **theory-building / design implications**—not as Rust-UI-specific effect sizes. Boilerplate generation is exactly where Liu’s “Boilerplate Blindspot” and offloading loop are most plausible.

### Cited Findings
- **[HE]** Liu, Fan, and Pan (grounded theory; Java undergrads; AI section N=24 vs pair-programming contrast N=17): core tension Domain Mastery vs Tool Mastery; Scaffolding vs Offloading loops; Trust-but-Can’t-Verify (novices) and **Boilerplate Blindspot** (more experienced); attenuated metacognitive calibration. Practical implications (explicitly provisional): critique-the-AI, planned fading, verification journals. Authors invite multi-site tests; they do **not** claim causal efficacy for those tactics. — [DOI 10.1186/s40594-025-00592-w](https://doi.org/10.1186/s40594-025-00592-w)
- **[HE]** Kazemitabaar dissertation / related HCI work: passive “AI solves the whole task” correlated with reduced learning gains; guardrails that block direct solutions and force cognitive engagement improve pedagogical alignment. — [thesis record](https://hdl.handle.net/1807/153596); related [CodeAid CHI](https://arxiv.org/abs/2401.11314); [cognitive engagement techniques](https://arxiv.org/abs/2410.08922)
- **[HE]** Kazemitabaar et al. (CHI 2023 Codex study with younger novices): AI increased authoring performance without decreasing immediate modification scores; retention differences were mixed/non-significant—productivity ≠ automatic deep learning. — [arXiv 2302.07427](https://arxiv.org/abs/2302.07427)
- **[STUDIO]** Course CRITICAL STEM practice already requires AI disclosure, ACCEPT/REJECT(/ESCALATE) merge logs, minimum REJECT evidence, and oral defence—Unit 6, AI-assisted 3D covenant, FE II units. — e.g. [unit-6-ai-code-review](file:///Users/ruvebal/projects/ruvebal/scholar/udit/web-atelier-udit/web-foundations/docs/lessons/en/feii/unit-6-ai-code-review/index.md); [ai-assisted-3d-covenant](file:///Users/ruvebal/projects/ruvebal/scholar/udit/web-atelier-udit/web-foundations/docs/lessons/en/feii/ai-assisted-3d-covenant/index.md)
- **[STUDIO]** Wasm visualizer lessons: AI allowed as bounded tool; submission must include prediction, test result, reason for change, AI-use declaration; B3 unaided. Liu is cited with transfer boundary (design choice, not measured studio effect). — [studio index](file:///Users/ruvebal/projects/ruvebal/scholar/udit/web-atelier-udit/web-foundations/docs/lessons/en/rust-wasm-music-visualizer/index.md); [RATIONALE.md](file:///Users/ruvebal/projects/ruvebal/scholar/udit/web-atelier-udit/frontend-pedagogy/DEV_PLAN/RUST-WASM-MUSIC-VISUALIZER/RATIONALE.md)
- **[STUDIO]** Local LESSON-SAUCE still flags Liu metadata/`[BIBLIO-GAP]` tensions in some FE I/II forge receipts even while the OA article and studio SOURCES cite DOI 10.1186/s40594-025-00592-w—citation ops must stay honest about which vault state is live. — [LESSON-SAUCE-FE-I-II.md](file:///Users/ruvebal/projects/ruvebal/scholar/udit/web-atelier-udit/frontend-pedagogy/grounding/LESSON-SAUCE-FE-I-II.md)

### Inferences
- For **Rust UI boilerplate** specifically: allow AI for glue (component shells, wasm-bindgen attribute spaghetti) only if students must (1) predict ownership/DOM boundary behaviour before paste, (2) ACCEPT/REJECT with a failing test or broken lifetime case as evidence, (3) complete an AI-off B3 on a small signal path they claim to understand.
- Do **not** grade “Leptos app that compiles”; grade boundary explanation + verification artefacts—mirrors Liu’s Domain Mastery over Tool Mastery and Crichton’s deeper Inventory goals.
- Expertise-reversal caution from Liu/CLT: helpers that reduce extraneous load for Rust novices can become offloading for students who already ship React UIs fluently.

### Gaps
- No HE study of AI assistants on Rust ownership errors or Rust CSR frameworks.
- No evidence that ACCEPT/REJECT logs improve Rust learning outcomes (studio doctrine + Liu implications only).

## What evidence gaps should a curriculum declare rather than invent? (incl. Rust-frontend-after-Wasm-kernel)

### Takeaway
Declare that HE supports ownership pedagogy and AI offloading risks in programming education generally, but **does not** yet support claims that a Rust frontend unit after a Wasm kernel improves learning, retention, or transfer for JS-native students in short studios.

### Cited Findings
- **[STUDIO]** SOURCES/CURRICULUM/RATIONALE already declare: no corpus proof of six lessons / competition effects; Liu is theory-building; Wiggins/McTighe is design order; Rust EPUB metadata often `[BIBLIO-GAP]`; platform versions are unfrozen snapshots. — studio files cited above
- **[STUDIO]** Published L1 internal note: Rust books indexed but resolver metadata incomplete—do not fabricate author-date citations. — [l1 index curriculum-internal](file:///Users/ruvebal/projects/ruvebal/scholar/udit/web-atelier-udit/web-foundations/docs/lessons/en/rust-wasm-music-visualizer/l1-rust-browser-boundary/index.md)
- **[STUDIO]** Profield FieldSpec: “expect `[UNVERIFIED-GAP]` for Rust-frontend-specific classroom trials”; prefer SIGCSE/ITiCSE/TOCE for teaching claims; never let a framework tutorial answer why the sequence teaches well. — [fe-rust-frontend-pedagogy.yaml](file:///Users/ruvebal/src/profield/fields/fe-rust-frontend-pedagogy.yaml)
- **[HE]** Even strong ownership interventions leave mean Inventory accuracy around ~57% post-intervention—far from mastery—and authors flag Inventory→practice validity as future work. — [CACM](https://cacm.acm.org/research-highlights/a-grounded-conceptual-model-for-ownership-types-in-rust/)
- **[PRACTITIONER]** Industry timelines (week–months to fluency without frequent unsafe) conflict with 12-hour studio ambitions if ownership+UI are both in-scope. — [Fulton et al. SOUPS PDF](https://www.cs.umd.edu/~mwh/papers/rust-adoption.pdf); [studio RATIONALE](file:///Users/ruvebal/projects/ruvebal/scholar/udit/web-atelier-udit/frontend-pedagogy/DEV_PLAN/RUST-WASM-MUSIC-VISUALIZER/RATIONALE.md)

### Inferences
- A defensible curriculum claim: **kernel-first Wasm** reduces simultaneous intrinsic load relative to teaching Leptos CSR + ownership + audio/GPU at once; this is **load-management design** consistent with CLT reading of Liu/Coblenz, not an efficacy result.
- A non-defensible claim: “HE literature shows students learn better if Rust UI follows a Wasm kernel unit.”
- Declare gaps openly on student pages as open questions / pilot limits; keep Ahmes/resolver machinery private per publication firewall.

### Gaps — checklist to publish as declared limits
1. No HE trial of Rust CSR UI frameworks (Leptos/Yew/Dioxus) in front-end HE programs.
2. No HE evidence for sequencing Rust-UI after Wasm-kernel for JS/React-literate students.
3. No measured cognitive-load numbers for ownership in ≤12-hour atelier formats (RustViz’s positive week used ~2×80 min lectures + tutorial + homework in a PL elective with C++ prep).
4. No HE data on AI+Rust-UI boilerplate specifically.
5. ITiCSE 2026 Rust web lab plugin study not yet readable beyond abstract **[BIBLIO-GAP]**.
6. Adjacent TOCE CLT review (Duran, Zavgorodniaia, & Sorva 2022) appears in bibliographies inside the studio’s vector corpus but was not opened/verified in this pass—do not cite findings from title alone **[BIBLIO-GAP until read]**.
7. Missing Profield edited pass-1 gap harvest markdown for this field on disk.

---

## Source class quick index

| Class | Examples used |
| --- | --- |
| HE | Crichton et al. OOPSLA/CACM; RustViz VL/HCC; Coblenz Bronze ICSE; Hicks challenges; Liu et al. STEM Educ.; Kazemitabaar line; Yau ITiCSE abstract |
| Practitioner | Fulton SOUPS; Zeng/Crichton PLATEAU; Ferrous workshops; CMU/HSE syllabi |
| Platform | Rust book; wasm-bindgen/Leptos docs (via studio SOURCES) |
| Studio | RUST-WASM-MUSIC-VISUALIZER pack; published L1/index lessons; fe-rust-frontend-pedagogy.yaml |

## Method note
Web + ACM/OA fetches + local studio/Profield reads; DevIAC `profield-frontend-pedagogy` search returned adjacent AI/CLT material but no Rust-ownership vault hits in-scope. Stopped when key questions had citable answers or explicit gaps; ~15 tool rounds.
