"""Build concept-review content.json (EN or ES) for the FE I and FE II decks.

python cr_content.py build en   -> EN content.json x2 + /tmp/cr-fields-en.json (strings for translation)
python cr_content.py build es   -> ES content.json x2 from /tmp/cr-fields-es.json (Qwen output)

Run with ~/src/ttod/.venv/bin/python (TTOD adapter needs PyYAML). Epigraph text comes from
TTODCliAdapter.read_quote at build time; quote IDs are never invented.
"""
from __future__ import annotations

import copy
import html
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, "/Users/ruvebal/src/.cursor/skills/ttod-bridge/scripts")
from ttod_cli_adapter import TTODCliAdapter  # noqa: E402

TTOD = TTODCliAdapter()
TRACKS = Path("/Users/ruvebal/projects/ruvebal/scholar/udit/web-atelier-udit/web-foundations/docs/tracks")
FRONTMATTER = "---\n# Frontmatter present so Jekyll/Liquid resolves relative_url below.\n# Stripped at build time; served output is valid JSON.\n---\n"

CHROME = {
    "en": {"concept": "Concept", "code": "Key code", "query": "Critical query", "excerpt": "Excerpt",
           "template": "Template", "source": "Taught in", "practice": "Code into practice",
           "thread": "Board thread", "q": ("“", "”")},
    "es": {"concept": "Concepto", "code": "Código clave", "query": "Pregunta crítica", "excerpt": "Extracto",
           "template": "Plantilla", "source": "Se enseña en", "practice": "Código en la práctica",
           "thread": "Hilo en la pizarra", "q": ("«", "»")},
}

# Experiment repos that turn course concepts into runnable practice (external + track pages).
PRACTICE = {
    "vinyl": {
        "links": [
            {"href": "https://ruvebal.github.io/feii-album-covers/", "external": True,
             "text": "FE II album covers · live", "text_es": "Portadas FE II · en vivo"},
            {"href": "https://github.com/ruvebal/feii-album-covers", "external": True,
             "text": "feii-album-covers · GitHub", "text_es": "feii-album-covers · GitHub"},
            {"href": "https://ruvebal.github.io/feii-album-covers/covers/_studio", "external": True,
             "text": "Instructor _studio sleeve (reference, not the answer)",
             "text_es": "Manga _studio del instructor (referencia, no la respuesta)"},
        ],
    },
    "rust": {
        "links": [
            {"href": "https://ruvebal.github.io/rust-wasm-music-visualizer/", "external": True,
             "text": "Rust/Wasm 3D music visualizer · live",
             "text_es": "Visualizador 3D Rust/Wasm · en vivo"},
            {"href": "https://github.com/ruvebal/rust-wasm-music-visualizer", "external": True,
             "text": "rust-wasm-music-visualizer · GitHub",
             "text_es": "rust-wasm-music-visualizer · GitHub"},
            {"href": "/tracks/en/udit/rust-wasm-music-visualizer/", "external": False,
             "text": "Studio track · Rust/Wasm music visualizer",
             "text_es": "Ruta de estudio · Visualizador musical Rust/Wasm"},
        ],
    },
}

PRACTICE_SLIDE = {
    "en": {
        "h2": "Code into practice",
        "lede": (
            "<p>Two experiment repositories take the course models out of the slide and into a "
            "deployed artefact. Open them in a new tab while you study — they are the place to "
            "rehearse decisions, not to copy a finished answer.</p>"
        ),
        "vinyl_h": "FE II · Album covers (R3F / KTX2)",
        "rust_h": "Studio · Rust/Wasm 3D music visualizer",
    },
    "es": {
        "h2": "Código en la práctica",
        "lede": (
            "<p>Dos repositorios experimentales sacan los modelos del curso de la diapositiva "
            "y los llevan a un artefacto desplegado. Ábrelos en otra pestaña mientras estudias: "
            "sirven para ensayar decisiones, no para copiar una respuesta terminada.</p>"
        ),
        "vinyl_h": "FE II · Portadas (R3F / KTX2)",
        "rust_h": "Estudio · Visualizador 3D Rust/Wasm",
    },
}

TRANSLATABLE = {
    "deck_title", "kicker", "subtitle", "lede", "h2", "intro", "concept", "code", "query", "outro",
    "movement", "concept_title", "concept_body", "code_title", "label", "code_after", "scenario",
    "question", "source_text", "green", "yellow", "red", "note", "finale", "link_text", "exam_text",
    "outro_h2", "thread",
}


def board(body: str, *points: str) -> str:
    """Board cue: one narrative paragraph + must-not-miss bullets (no audience address)."""
    items = "".join(f"<li>{point}</li>" for point in points)
    return f"<p>{body}</p><ul class=\"cr-thread__points\">{items}</ul>"

LIGHTS = {
    "green": "<strong>Green light</strong>: definitions you either know or don’t.",
    "yellow": "<strong>Yellow light</strong>: combine several course facts.",
    "red": "<strong>Red light</strong>: apply them to a novel snippet, as expected at university level.",
}

HOWTO_TRIAD = {
    "concept": "what must stick.",
    "code": "the smallest honest fragment, labelled <strong>Excerpt</strong> (a pattern, not a runnable file) or <strong>Template</strong> (fill in your own values).",
    "query": "an open question with no answer slide. If you cannot answer it without guessing, restudy the concept.",
}


def ex(label, lang, src, kind="excerpt"):
    return {"kind": kind, "label": label, "lang": lang, "src": src}


FEI = {
    "deck_title": "Front-End I · Concept Review — UDIT 2026-27",
    "title": {"kicker": "Concept review", "h1": "Front-End I", "subtitle": "Mondrian / Neoplastix and the durable core",
              "lede": "<strong>Critical coding</strong>: understand the stack, not the tricks.",
              "byline": "Rubén Vega Balbás, PhD · UDIT 2026-27"},
    "howto": {"h2": "How to use this deck", "intro": "Every concept arrives as a trio. On each slide, the <strong>Board thread</strong> keeps the spoken arc and the points that must not be skipped:", **HOWTO_TRIAD,
              "outro": "<p>Exams punish <em>testwiseness</em> (longest option, always/never, answer leaks). Study the material, not the shape of the items.</p>"},
    "flow": [
        {"epigraph": {"movement": "Before the stack", "quote": ["wis-033", "wis-034"]}},
        {"epigraph": {"movement": "Movement I · Where code runs", "quote": ["arch-001", "arch-095"]}},
        {"trio": {
            "num": 1, "concept_title": "Computation topology",
            "concept_body": "<p>Three paths, never mixed casually:</p><table><thead><tr><th>Path</th><th>When</th></tr></thead><tbody><tr><td><strong>Build-time Python</strong></td><td>Emit <code>public/patterns/&lt;id&gt;.json</code> and <code>.svg</code></td></tr><tr><td><strong>Client island</strong></td><td>Frame drag, hue, cheap variations</td></tr><tr><td><strong>LAN FastAPI</strong></td><td>Teaching analyzer (M5), <strong>not</strong> on GitHub Pages</td></tr></tbody></table><p class=\"cr-rule\"><strong>Rule:</strong> does this need Python’s authority now, or can the browser apply an already-computed model?</p>",
            "sources": [
                {"href": '/lessons/en/js-modules/', "text": 'S9 · JavaScript Modules', "text_es": 'S9 · Módulos JavaScript'},
                {"href": '/lessons/en/first-steps/', "text": 'S2 · Git & GitHub Flow / Pages', "text_es": 'S2 · Git y flujo GitHub / Pages'}
            ],
            "code_title": "Load a preset, no backend",
            "blocks": [ex("packages/editor (conceptual)", "js", "const res = await fetch(`/patterns/${workId}.json`);\nconst work = await res.json();\nconst plan = deriveRenderPlan(work, compositionState);\npaintSvg(plan); // live SVG, not CSS Grid editor")],
            "scenario": "A teammate wires every format-chip click to <code>POST https://api.studio.local/patterns/calculate</code> from the Pages deploy.",
            "question": "What breaks, and which decision (D-23) did they violate?",
            "practices": ["rust"]}},
        {"trio": {
            "num": 2, "concept_title": "Island boundary (D-21)",
            "concept_body": "<ul><li><strong>Astro 7</strong> owns the MPA routes, the content and the zero-JS shell</li><li>A <strong>Svelte 5</strong> island only on <code>/create/</code> and <code>/kiosk/</code>, with <code>client:load</code></li><li><strong><code>packages/matrix</code></strong> stays <strong>vanilla ESM</strong>: no Svelte, no Astro imports</li></ul><p>FE I competence: the matrix reads as plain modules.</p>",
            "sources": [
                {"href": '/lessons/en/react/frameworks-comparative/', "text": 'S15 · Framework fundamentals & comparison', "text_es": 'S15 · Fundamentos y comparación de frameworks'},
                {"href": '/lessons/en/js-modules/', "text": 'S9 · JavaScript Modules (vanilla ESM)', "text_es": 'S9 · Módulos JavaScript (ESM vanilla)'}
            ],
            "code_title": "Astro island directive",
            "blocks": [ex("/create/ page shell", "astro", "---\nimport Editor from '@mondrian/editor/Editor.svelte';\n---\n<Editor client:load workId={Astro.params.work} />")],
            "code_after": "<p>Gallery and About remain mostly static HTML.</p>",
            "question": "Why is importing Svelte inside <code>packages/matrix</code> a <strong>worse</strong> smell than putting a second island on <code>/gallery/</code>?",
            "practices": ["rust", "vinyl"]}},
        {"trio": {
            "num": 3, "concept_title": "Work, CompositionState, Recipe",
            "concept_body": "<ul><li><strong>Work</strong>: the measured, immutable source (schema + rights)</li><li><strong>CompositionState</strong>: the visitor’s frame, format and variations</li><li><strong>Recipe</strong>: a compact query (~150 B) for share, QR and print return</li></ul><p>Never put the full SVG or <code>work.json</code> in the URL.</p>",
            "sources": [
                {"href": '/lessons/en/js-dom-manipulation/', "text": 'S8 · DOM Manipulation', "text_es": 'S8 · Manipulación del DOM'},
                {"href": '/lessons/en/first-steps/', "text": 'S2 · GitHub Pages & URLs', "text_es": 'S2 · GitHub Pages y URLs'}
            ],
            "code_title": "Recipe shape (conceptual)",
            "blocks": [ex("D-27 live URL sync", "js", "const params = new URLSearchParams({\n  w: workId,\n  fmt: '16:9', // or custom\n  v: 'mirror-x',\n  theta: '12',\n});\nhistory.replaceState(null, '', `?${params}`);")],
            "scenario": "The kiosk QR fails on some phones after a “share” feature ships. The query string is 12 KB.",
            "question": "What was encoded, and what should have been?"}},
        {"epigraph": {"movement": "Movement II · One plan, many surfaces", "quote": ["arch-013", "arch-110"]}},
        {"trio": {
            "num": 4, "concept_title": "Liquid-fill (D-30)",
            "concept_body": "<p>MVP fit: the fractions map across the <strong>full frame</strong> after a corner drag or a format chip.</p><p>Not a letterbox of the original aspect. Not the Phase 2 <strong>refit</strong> (re-solving the fractions).</p>",
            "sources": [
                {"href": '/lessons/en/intrinsic-web-design/', "text": 'S5 · Intrinsic Web Design', "text_es": 'S5 · Diseño web intrínseco'}
            ],
            "code_title": "Format chips (D-31)",
            "blocks": [ex("format chips", "js", "const FORMATS = ['original', '1:1', '5:4', '4:5', '16:9', '9:16'];\n// corner drag → fmt=custom; chips call maximizeFrame(fmt)")],
            "scenario": "After switching to <code>1:1</code>, the planes look “letterboxed”, with empty bands.",
            "question": "Is that liquid-fill, letterbox, or a paint bug, and how do you tell from the plan?"}},
        {"trio": {
            "num": 5, "concept_title": "Interaction cut (D-24)",
            "concept_body": "<p>Interactive in the MVP: <strong>outer frame corner handles only</strong>.</p><p>Not: internal dividers, junction nodes, XYFlow graphs, or Interact.js on every line.</p>",
            "sources": [
                {"href": '/lessons/en/js-dom-manipulation/', "text": 'S8 · DOM Manipulation & events', "text_es": 'S8 · Manipulación del DOM y eventos'},
                {"href": '/lessons/en/pseudo-elements-and-state-styling/', "text": 'S6 · Pseudo-elements & state styling', "text_es": 'S6 · Pseudoelementos y estilos de estado'}
            ],
            "code_title": "Pointer capture on the frame",
            "blocks": [ex("Svelte island", "js", "function onCornerPointerDown(e, corner) {\n  e.currentTarget.setPointerCapture(e.pointerId);\n  dragging = corner; // updates frame, not internal edges\n}")],
            "scenario": "The product owner asks to “drag the black lines like Figma.”",
            "question": "Is that MVP, Phase 2, or a different product, and what do you say in the PR?"}},
        {"trio": {
            "num": 6, "concept_title": "Dual serialization (D-22)",
            "concept_body": "<p>One <code>deriveRenderPlan(work, …)</code> feeds:</p><ul><li><strong>SVG</strong>: the live editor and export (canonical)</li><li><strong>CSS Grid</strong>: pedagogy, the gallery story and the LAN preview (not the live editor)</li></ul><p>JS plan ≡ Python plan is a conformance gate.</p>",
            "sources": [
                {"href": '/lessons/en/html-css-basics/', "text": 'S3 · HTML Semantic + CSS Fundamentals', "text_es": 'S3 · HTML semántico + fundamentos CSS'},
                {"href": '/lessons/en/web-animations/svg-master-session/', "text": 'S11 · SVG Technique Master Session', "text_es": 'S11 · Sesión maestra de técnica SVG'}
            ],
            "code_title": "Plan → two renderers",
            "blocks": [ex("packages/matrix", "js", "export function deriveRenderPlan(work, state) {\n  return { tracks, planes, lines, frame };\n}\n// SVG uses <rect>/<line>; Grid uses fr tracks — same numbers")],
            "scenario": "Gallery screenshots are hand-exported PNGs that no longer match <code>deriveRenderPlan</code>.",
            "question": "Which gate fails, and who reviews the PR (seat / CODEOWNERS)?",
            "practices": ["vinyl"]}},
        {"trio": {
            "num": 7, "concept_title": "Schema and honesty (D-05 / D-32)",
            "concept_body": "<ul><li><code>work.schema.json</code> is authoritative, with planes and lines modelled separately</li><li>The public artefact is a <strong>measured SVG study</strong>, not a museum photograph</li><li>Rights, uncertainty and peer review on the M8 measurements</li></ul>",
            "sources": [
                {"href": '/lessons/en/linting-and-formatting/', "text": 'S10 · Linting & Formatting', "text_es": 'S10 · Linting y formato'}
            ],
            "code_title": "Schema gate mindset",
            "blocks": [ex("pipeline", "text", "work.yml  →  Ajv(work.schema.json)  →  catalog emit\nfail CI on drift; four validators must agree")],
            "scenario": "A PR adds a Boogie-Woogie–style diagonal “because it looks cool”, without schema changes.",
            "question": "Reject or amend, and why?"}},
        {"epigraph": {"movement": "Movement III · Craft that lasts", "quote": ["a11y-001", "a11y-002"]}},
        {"trio": {
            "num": 8, "concept_title": "Hue armature (D-07)",
            "concept_body": "<p>Rotate the chromatic planes with CSS relative color and <code>--theta</code>.</p><p>Black, white and gray <strong>do not</strong> rotate. No <code>filter: invert()</code> as a “variation”.</p>",
            "sources": [
                {"href": '/lessons/en/typography-color/', "text": 'S4 · Typography & Color Systems', "text_es": 'S4 · Tipografía y sistemas de color'}
            ],
            "code_title": "Relative color (conceptual)",
            "blocks": [ex("plane styles", "css", ":root { --theta: 12deg; }\n.plane-red {\n  background: hsl(from var(--base-red) calc(h + var(--theta)) s l);\n}\n.plane-neutral { background: #111; } /* fixed */")],
            "scenario": "A variation “inverts the whole composition” with one CSS filter.",
            "question": "What pedagogical and rights problems does that create?"}},
        {"trio": {
            "num": 9, "concept_title": "GSAP scope (D-29)",
            "concept_body": "<p>ScrollTrigger parallax <strong>only</strong> on <code>/about/</code>.</p><p>Not on <code>/create/</code> (touch, bundle, kiosk idle).</p>",
            "sources": [
                {"href": '/lessons/en/gsap/overview/', "text": 'S11 · GSAP overview', "text_es": 'S11 · Panorama GSAP'}
            ],
            "code_title": "About story only",
            "blocks": [ex("/about/ story", "js", "gsap.registerPlugin(ScrollTrigger);\ngsap.to('.parallax-layer', {\n  yPercent: 20,\n  scrollTrigger: { trigger: '#about-story', scrub: true },\n});")],
            "question": "Why is “reuse the About parallax on the editor hero” a performance <em>and</em> product-risk decision, not a taste decision?",
            "practices": ["rust"]}},
        {"trio": {
            "num": 10, "concept_title": "CSS durable core",
            "concept_body": "<ul><li><strong>Flex</strong> = one dimension; <strong>Grid</strong> = two</li><li>Custom properties take part in the <strong>cascade</strong> (computed where used)</li><li><code>:focus</code> stays visible; <code>rem</code> respects the user’s font settings</li><li>Accessibility is ethics from Module 1, not a final checklist</li></ul>",
            "sources": [
                {"href": '/lessons/en/html-css-basics/', "text": 'S3 · HTML Semantic + CSS Fundamentals', "text_es": 'S3 · HTML semántico + fundamentos CSS'},
                {"href": '/lessons/en/pseudo-elements-and-state-styling/', "text": 'S6 · Pseudo-elements & state styling', "text_es": 'S6 · Pseudoelementos y estilos de estado'},
                {"href": '/lessons/en/intrinsic-web-design/', "text": 'S5 · Intrinsic Web Design', "text_es": 'S5 · Diseño web intrínseco'}
            ],
            "code_title": "Tokens, focus, delegation",
            "blocks": [ex("custom property and focus ring", "css", ":root { --color-ink: #111; }\n.card { color: var(--color-ink); }\n.card:focus-visible { outline: 2px solid var(--color-ink); }"),
                       ex("event delegation", "js", "list.addEventListener('click', (e) => {\n  const item = e.target.closest('[data-id]');\n  if (!item) return;\n  showDetail(item.dataset.id);\n});")],
            "question": "Explain why <code>!important</code> to “fix focus rings” and removing the <code>:focus-visible</code> styles both fail the course ethics claim, even if the mock looks cleaner."}},
        {"trio": {
            "num": 11, "concept_title": "Async UI honesty",
            "concept_body": "<p><code>fetch</code> → Promise → <code>async/await</code>. Always model <strong>loading / success / error</strong> in the UI.</p><p>Modules: <code>import</code>/<code>export</code>; bundlers are optional for FE I core literacy.</p>",
            "sources": [
                {"href": '/lessons/en/js-intro/', "text": 'S7 · JavaScript Introduction', "text_es": 'S7 · Introducción a JavaScript'},
                {"href": '/lessons/en/js-dom-manipulation/', "text": 'S8 · DOM Manipulation', "text_es": 'S8 · Manipulación del DOM'},
                {"href": '/lessons/en/js-modules/', "text": 'S9 · JavaScript Modules', "text_es": 'S9 · Módulos JavaScript'}
            ],
            "code_title": "Three honest states",
            "blocks": [ex("loadPattern", "js", "async function loadPattern(id) {\n  setStatus('loading');\n  try {\n    const r = await fetch(`/patterns/${id}.json`);\n    if (!r.ok) throw new Error(String(r.status));\n    setData(await r.json());\n    setStatus('ready');\n  } catch (err) {\n    setStatus('error');\n    setMessage('No se pudo cargar el patrón.');\n  }\n}")],
            "scenario": "The spinner never hides when the server returns 404.",
            "question": "Where is the bug: <code>fetch</code> throwing, or your status transitions?"}},
        {"trio": {
            "num": 12, "concept_title": "Cohort process (D-19 / seats)",
            "concept_body": "<p>Seven seats, CODEOWNERS, cross-lane review on schema and matrix.</p><p>AI: <strong>ACCEPT/REJECT</strong> with reasons; the human remains responsible.</p><p>Oral defence: explain <strong>one bound, one number</strong>, not the demo polish.</p>",
            "sources": [
                {"href": '/lessons/en/react/ai-assisted-development-foundations/', "text": 'S17 · AI-Assisted Development Foundations', "text_es": 'S17 · Fundamentos de desarrollo asistido por IA'},
                {"href": '/lessons/en/first-steps/', "text": 'S2 · Git & GitHub Flow', "text_es": 'S2 · Git y flujo GitHub'}
            ],
            "code_title": "Evidence habit",
            "blocks": [ex("AI-use entry; replace each … with your own case", "md", "<!-- docs/plans/<handle>/… + declaration -->\n### AI use\n- Tool: …\n- Contribution: …\n- Verification: …\n- Decision: REJECT — invented FastAPI call on Pages", kind="template")],
            "scenario": "You cannot explain why <code>Σ plane areas = bbox</code> holds after liquid-fill.",
            "question": "What do you study before the defence: the demo script, or the plan math?",
            "practices": ["rust", "vinyl"]}},
    ],
    "close": {"h2": "Exam stance", **LIGHTS,
              "note": "If a test-wise guesser could pass without Mondrian practice, the item would have failed. Ours are built not to.",
              "finale": "Study the stack. Trace one click through the topology. Defend one number.",
              "link_text": "How to pass Front-End I",
              "link_href": {"en": "/tracks/en/fei/how-to-pass-this-track/", "es": "/tracks/fei/how-to-pass-this-track/"},
              "exam_text": "Training exam (web)",
              "exam_text_es": "Examen de entrenamiento (web)",
              "exam_href": "/exam/fei-training/",
              "practices": ["rust", "vinyl"]},
}

FEII = {
    "deck_title": "Front-End II · Concept Review — UDIT 2026-27",
    "title": {"kicker": "Concept review", "h1": "Front-End II", "subtitle": "Systems of interfaces",
              "lede": "<strong>Critical coding</strong>: decide, measure, defend.",
              "byline": "Rubén Vega Balbás, PhD · UDIT 2026-27"},
    "howto": {"h2": "How to use this deck", "intro": "Every concept arrives as a trio, and each trio ends with a yellow- or red-light query. The <strong>Board thread</strong> on each slide keeps the spoken arc and the points that must not be skipped:", **HOWTO_TRIAD,
              "outro_h2": "Before you start",
              "outro": "<p>This deck assumes the FE I component model (props, state, hooks); it does not re-teach it.</p><p>Exams are built so that test-wise guessing fails: equalized option lengths, no always/never tells, no item that leaks another, local course anchors.</p>"},
    "flow": [
        {"epigraph": {"movement": "Before the systems", "quote": ["arch-007", "arch-074"]}},
        {"epigraph": {"movement": "Movement I · Rendering boundaries", "quote": ["img-027", "img-100"]}},
        {"trio": {
            "num": 1, "concept_title": "Islands architecture",
            "concept_body": "<p>A static <strong>ocean</strong> of HTML; interactive <strong>islands</strong> hydrate only where needed.</p><p><code>client:load</code> · <code>client:idle</code> · <code>client:visible</code> · <code>client:only</code>: each one is a <strong>cost decision</strong>, not a fashion.</p>",
            "source_href": "/lessons/en/feii/unit-2-astro-fundamentals/", "source_text": "Unit 2 · Islands architecture and SSR", "source_text_es": "Unidad 2 · Arquitectura de islas y SSR",
            "code_title": "Static by default",
            "blocks": [ex("Unit 2", "astro", "---\nimport Counter from '../components/Counter.jsx';\n---\n<article>\n  <h1>Static by default</h1>\n  <Counter client:visible />\n</article>")],
            "scenario": "A marketing page hydrates three below-the-fold carousels with <code>client:load</code>.",
            "question": "Which Vital likely suffers first, and which directive would you try before deleting features?",
            "practices": ["vinyl"]}},
        {"trio": {
            "num": 2, "concept_title": "SSG vs SSR",
            "concept_body": "<ul><li><strong>SSG</strong>: build-time HTML; great for stable content</li><li><strong>SSR</strong>: request-time HTML; needed for per-user, fresh or gated content</li><li>Hybrid is a product decision, not a default “SSR because modern”</li></ul>",
            "source_href": "/lessons/en/feii/unit-2-astro-fundamentals/", "source_text": "Unit 2 · Islands architecture and SSR", "source_text_es": "Unidad 2 · Arquitectura de islas y SSR",
            "code_title": "Decision checklist (conceptual)",
            "blocks": [ex("decision checklist", "js", "// SSG if: public, cacheable, same for all visitors\n// SSR if: cookie/session, per-request data, SEO of private-ish pages")],
            "scenario": "Your IoT dashboard needs the latest sensor reading on first paint for a logged-in operator.",
            "question": "SSG with a client fetch, SSR, or island-only, and what fails in each wrong choice?"}},
        {"trio": {
            "num": 3, "concept_title": "Multi-framework islands",
            "concept_body": "<p>React, Vue and Svelte can coexist as islands; the <strong>component model</strong> transfers.</p><p>Cost: multiple runtimes. Justify each island’s framework; don’t collect frameworks.</p>",
            "source_href": "/lessons/en/feii/unit-3-astro-advanced/", "source_text": "Unit 3 · Multi-framework integration", "source_text_es": "Unidad 3 · Integración multi-framework",
            "code_title": "Two frameworks, two islands",
            "blocks": [ex("one page, two runtimes", "astro", "---\nimport ReactWidget from './ReactWidget.jsx';\nimport SvelteWidget from './SvelteWidget.svelte';\n---\n<ReactWidget client:idle />\n<SvelteWidget client:visible />")],
            "question": "When is a second framework in the same Astro app a teaching win, and when is it technical debt you must reject in review?"}},
        {"trio": {
            "num": 4, "concept_title": "PWA cache strategies",
            "concept_body": "<table><thead><tr><th>Strategy</th><th>Good for</th></tr></thead><tbody><tr><td>cache-first</td><td>App shell, static assets</td></tr><tr><td>network-first</td><td>Fresh API JSON</td></tr><tr><td>stale-while-revalidate</td><td>Mostly-fresh content with instant paint</td></tr></tbody></table><p>Manifest + service worker = installable and resilient, not “offline magic” without a strategy map.</p>",
            "source_href": "/lessons/en/feii/unit-4-pwa-offline/", "source_text": "Unit 4 · Progressive Web Apps and offline", "source_text_es": "Unidad 4 · PWA y offline",
            "code_title": "A strategy per route",
            "blocks": [ex("service worker fetch handler sketch", "js", "if (url.pathname.startsWith('/api/')) {\n  return networkFirst(req);\n}\nreturn cacheFirst(req); // shell / assets")],
            "scenario": "Sensor-stream JSON is cached cache-first “for speed”.",
            "question": "What UX lie do you tell the operator after the device state changes?"}},
        {"epigraph": {"movement": "Movement II · Evidence before confidence", "quote": ["arch-027", "arch-072"]}},
        {"trio": {
            "num": 5, "concept_title": "Testing that earns its cost",
            "concept_body": "<p>Unit (Vitest) · Component (RTL) · E2E (Playwright).</p><p>FE II judgement: <strong>what risk does this test buy down?</strong> Trophy and Pyramid continue from FE I: don’t contradict that literacy, add the cost/benefit.</p>",
            "source_href": "/lessons/en/feii/unit-5-testing-strategy/", "source_text": "Unit 5 · Testing strategy", "source_text_es": "Unidad 5 · Estrategia de testing",
            "code_title": "Query by role",
            "blocks": [ex("RTL priority", "jsx", "render(<SaveButton />);\nawait user.click(screen.getByRole('button', { name: /guardar/i }));\nexpect(mockSave).toHaveBeenCalled();")],
            "scenario": "A PR adds 40 snapshot tests for class names and zero assertions on save failure.",
            "question": "What do you say in AI-assisted review?"}},
        {"trio": {
            "num": 6, "concept_title": "AI review, human in the loop",
            "concept_body": "<p>AI suggests; <strong>you</strong> ACCEPT or REJECT, with reasons.</p><p>Evidence: prompt, suggestion, decision, verification. Cognitive offloading without a defence earns a shallow grade.</p>",
            "source_href": "/lessons/en/feii/unit-6-ai-code-review/", "source_text": "Unit 6 · AI-assisted code review", "source_text_es": "Unidad 6 · Revisión de código con IA",
            "code_title": "Decision log shape",
            "blocks": [ex("one decision-log entry", "md", "REJECT — suggested `client:load` on all islands “for consistency”.\nReason: below-fold widgets; use `client:visible`. Measured LCP risk.\nVerification: Lighthouse before/after on Unit 7 budget page.")],
            "scenario": "The assistant’s patch calls a service-worker method you have never seen, and cites “the Astro 7 docs” as its source.",
            "question": "How do you falsify the claim in under two minutes?"}},
        {"trio": {
            "num": 7, "concept_title": "Performance as a design constraint",
            "concept_body": "<p>Core Web Vitals and <strong>performance budgets</strong> from day one, not an end audit.</p><p>Less JS work → less energy: ethics continuity with the course tagline.</p>",
            "source_href": "/lessons/en/feii/unit-7-performance/", "source_text": "Unit 7 · Performance engineering", "source_text_es": "Unidad 7 · Ingeniería de rendimiento",
            "code_title": "Budget gate mindset",
            "blocks": [ex("CI budget gate", "js", "// fail CI if main bundle > budget OR LCP regresses > threshold")],
            "question": "Why make the performance budget a <strong>mandatory</strong> CI gate from Unit 7 onward, instead of an end-of-term audit? What behaviour does each design invite?",
            "practices": ["vinyl"]}},
        {"epigraph": {"movement": "Movement III · Same model, new surfaces", "quote": ["arch-004", "arch-065"]}},
        {"trio": {
            "num": 8, "concept_title": "R3F transfer",
            "concept_body": "<p>Same component model (props, state, hooks) → a WebGL scene graph.</p><p>Album-cover exercise: the interface layer moves; the thinking stays.</p>",
            "source_href": "/lessons/en/feii/unit-8-r3f-fundamentals/", "source_text": "Unit 8 · React Three Fiber", "source_text_es": "Unidad 8 · React Three Fiber",
            "code_title": "A clickable mesh",
            "blocks": [ex("Unit 8", "jsx", "<Canvas>\n  <mesh onClick={() => setActive((v) => !v)}>\n    <boxGeometry />\n    <meshStandardMaterial color={active ? 'red' : 'blue'} />\n  </mesh>\n</Canvas>")],
            "scenario": "A teammate rewrites state into imperative Three.js outside React “because R3F is slow.”",
            "question": "What transferable skill did they throw away, and when is an escape hatch justified?",
            "practices": ["vinyl", "rust"]}},
        {"trio": {
            "num": 9, "concept_title": "KTX2 literacy",
            "concept_body": "<p>ETC1S vs UASTC: <strong>file size ≠ GPU memory at runtime</strong>.</p><p>Choose with a reason tied to the cover shader and the album brief, not a default “compress harder”.</p>",
            "source_href": "/lessons/en/feii/ktx2-basis/", "source_text": "KTX2/Basis · texture choice from first principles", "source_text_es": "KTX2/Basis · elección de textura",
            "code_title": "Two packings, one decision",
            "blocks": [ex("texture pipeline", "text", "source PNG/EXR\n  → KTX2 ETC1S  (smaller file, different quality profile)\n  → KTX2 UASTC  (often heavier file / different GPU tradeoff)\nDocument why this cover uses which.")],
            "scenario": "Shipping the smallest file still runs a mid-tier phone out of memory at runtime.",
            "question": "Which misconception about KTX2 does the student still hold?",
            "practices": ["vinyl"]}},
        {"trio": {
            "num": 10, "concept_title": "Stateful streams",
            "concept_body": "<p>WebSocket: a bidirectional, stateful connection. REST and GraphQL: request/response, largely stateless.</p><p>Placeholder teaching endpoint: <code>ws://localhost:8000/device-stream</code> sending <code>{ deviceId, sensorType, value, timestamp }</code>, honest about being a placeholder until the BE II synergy lands.</p>",
            "source_href": "/lessons/en/feii/unit-10-iot-python-backend/", "source_text": "Unit 10 · IoT control panel", "source_text_es": "Unidad 10 · Panel IoT",
            "code_title": "One socket, same component model",
            "blocks": [ex("device stream", "js", "const ws = new WebSocket('ws://localhost:8000/device-stream');\nws.onmessage = (ev) => {\n  const reading = JSON.parse(ev.data);\n  setLatest(reading); // component model unchanged\n};")],
            "question": "Polling REST every 50 ms “to feel realtime” vs one WebSocket: compare battery, server sockets, and failure UX when the lab API is down.",
            "practices": ["rust"]}},
        {"epigraph": {"movement": "Movement IV · Defend the diff", "quote": ["wis-005", "wis-031"]}},
        {"trio": {
            "num": 11, "concept_title": "Capstone evidence",
            "concept_body": "<p><code>decisions.md</code> · <code>iterations.md</code> · an AI declaration per unit and tool · an oral defence of <strong>your diff</strong>.</p><p>Verify and narrate: polish without explanation fails the construct.</p>",
            "source_href": "/lessons/en/feii/unit-12-capstone-defence/", "source_text": "Unit 12 · Capstone oral defence", "source_text_es": "Unidad 12 · Defensa oral del capstone",
            "code_title": "Defence prep",
            "blocks": [ex("rehearse it on one of your own commits", "text", "Pick one commit.\nExplain: intent → alternative rejected → how you proved it.\nModify live if asked.", kind="template")],
            "scenario": "You cannot explain why you chose network-first for <code>/api/sensors</code> but cache-first for <code>/</code>.",
            "question": "Are you ready for the oral, yes or no, and what do you review tonight?",
            "practices": ["vinyl", "rust"]}},
        {"trio": {
            "num": 12, "concept_title": "FE I → FE II boundary",
            "concept_body": "<p>FE I: <em>can I build and ship this?</em></p><p>FE II: <em>should it be this way, and can I prove it?</em></p><p>Do not re-litigate hooks and router basics in the exam: apply them inside islands, PWA, 3D and streams.</p>",
            "source_href": "/lessons/en/feii/unit-1-kickoff/", "source_text": "Unit 1 · From FE I React to production architecture", "source_text_es": "Unidad 1 · De React en FE I a arquitectura de producción",
            "practices": ["vinyl", "rust"]}},
    ],
    "close": {"h2": "Exam stance", **LIGHTS,
              "note": "Green, yellow and red light questions all appear. Red light means the answer is <strong>not</strong> already memorized: you construct it from course models.",
              "finale": "Decide the boundary. Measure the cost. Defend the diff.",
              "link_text": "How to pass Front-End II",
              "link_href": {"en": "/tracks/en/feii/how-to-pass-this-track/", "es": "/tracks/feii/how-to-pass-this-track/"},
              "exam_text": "Training exam (web)",
              "exam_text_es": "Examen de entrenamiento (web)",
              "exam_href": "/exam/feii-training/",
              "practices": ["vinyl", "rust"]},
}

# Board threads (merged onto trios by num). Keep the spoken arc short; bullets are the non-negotiables.
THREADS = {
    "fei": {
        1: board(
            "Start from where the work is allowed to run: Pages can only serve what was already computed; the browser may vary a plan; LAN Python is for teaching analysis, never for the public deploy.",
            "Ask “Python now, or an already-emitted model?” before any new endpoint.",
            "D-23: no FastAPI from the Pages deploy.",
            "Trace one format-chip click through fetch → plan → paint.",
        ),
        2: board(
            "Name the owners out loud: Astro owns routes and the zero-JS shell; Svelte is an island on named routes only; <code>packages/matrix</code> stays vanilla ESM so FE I literacy still reads it.",
            "D-21: island boundary — matrix must not import Svelte.",
            "A second island on a gallery route is often cleaner than leaking framework into matrix.",
            "Competence check: can a student open matrix without a Svelte mental model?",
        ),
        3: board(
            "Keep three nouns distinct on the board: Work (immutable measured source), CompositionState (visitor frame/format), Recipe (tiny shareable query).",
            "Never put SVG or full <code>work.json</code> in the URL.",
            "D-27: live URL sync stays ~150 B class.",
            "If a QR “share” blows up, the first suspect is over-encoding.",
        ),
        4: board(
            "Liquid-fill maps fractions across the whole frame after a chip or corner drag — it is not letterboxing the original aspect, and it is not Phase-2 refit.",
            "D-30: full-frame fractions after interaction.",
            "Empty bands after <code>1:1</code> usually mean letterbox, not liquid-fill.",
            "Read the plan numbers before blaming paint.",
        ),
        5: board(
            "MVP interaction is only the outer frame corners. Internal Mondrian lines are geometry, not Figma handles.",
            "D-24: corner handles only.",
            "“Drag the black lines” is Phase 2 or another product — say which in the PR.",
            "Pointer capture belongs on the frame, not on every divider.",
        ),
        6: board(
            "One <code>deriveRenderPlan</code> must feed both SVG (canonical live/export) and CSS Grid (pedagogy/gallery). The numbers agree or CI fails.",
            "D-22: dual serialization / JS ≡ Python gate.",
            "Hand PNGs that drift from the plan fail the gate — who owns the review seat?",
            "Do not treat Grid as the live editor surface.",
        ),
        7: board(
            "Honesty starts at schema: planes and lines are separate; the public artefact is a measured SVG study, not a photo of the museum work.",
            "D-05 / D-32: schema authority + rights/uncertainty.",
            "Diagonals “because cool” without schema changes → reject or amend with evidence.",
            "Four validators agreeing is the habit, not a slogan.",
        ),
        8: board(
            "Hue armature rotates only chromatic planes via relative color and <code>--theta</code>; neutrals stay fixed. Invert filters are not a variation.",
            "D-07: chromatic rotate; black/white/gray fixed.",
            "Whole-composition invert breaks pedagogy and rights narrative.",
            "Show the CSS custom property on the board before the demo.",
        ),
        9: board(
            "GSAP ScrollTrigger lives on <code>/about/</code> storytelling only — keep it off the editor and kiosk paths for touch, bundle, and idle reasons.",
            "D-29: About-only parallax.",
            "Reusing About motion on <code>/create/</code> is a product risk, not a taste call.",
            "Name bundle and kiosk idle explicitly when rejecting the reuse PR.",
        ),
        10: board(
            "Return to the durable CSS core under every Mondrian decision: one-axis Flex vs two-axis Grid, cascade for custom properties, visible focus, rem, ethics from Module 1.",
            "Focus rings are ethics, not decoration — no <code>!important</code> “cleanup” that kills them.",
            "Event delegation is the DOM pattern they must still explain without a framework.",
            "Tie accessibility back to the course claim, not a late checklist.",
        ),
        11: board(
            "Async UI is three honest states: loading, success, error. <code>fetch</code> does not throw on HTTP 404 — status transitions do.",
            "Always model the failure path in the UI before celebrating the happy path.",
            "Modules (<code>import</code>/<code>export</code>) are FE I literacy; bundlers are optional tooling.",
            "A stuck spinner after 404 is almost always a status bug.",
        ),
        12: board(
            "Cohort process is part of the craft: seats, CODEOWNERS, ACCEPT/REJECT with reasons, and an oral defence of one bound or one number — not demo polish.",
            "D-19: human remains responsible for AI decisions.",
            "If they cannot explain liquid-fill area equality, send them to the plan math, not the script.",
            "Cross-lane review on schema/matrix is the non-negotiable habit.",
        ),
    },
    "feii": {
        1: board(
            "Static HTML is the ocean; islands hydrate only where interaction earns its JS cost. Directives are budget decisions, not fashion labels.",
            "Name each directive and what it costs on first paint.",
            "Below-the-fold <code>client:load</code> is the classic LCP/TBT trap.",
            "Prefer <code>client:visible</code> / <code>client:idle</code> before deleting features.",
        ),
        2: board(
            "SSG vs SSR is a product question: same-for-everyone cacheable HTML at build time, versus per-request HTML when identity or freshness is load-bearing.",
            "Hybrid is deliberate, not “SSR because modern.”",
            "Logged-in live sensor first paint → SSR (or justify the failure modes of SSG + client fetch).",
            "Write the checklist on the board before the case study.",
        ),
        3: board(
            "Multi-framework islands prove the component model transfers — and they multiply runtimes. Each extra framework needs a reason, not a collection.",
            "Teaching win: same props/state story across React and Svelte islands.",
            "Debt: two runtimes for one widget with no pedagogical payoff.",
            "Reject “we already had the Vue package” without a boundary story.",
        ),
        4: board(
            "PWA resilience is a strategy map per route class: shell/assets vs fresh API JSON vs stale-while-revalidate content — not blanket offline magic.",
            "cache-first on live sensors lies to the operator.",
            "Manifest + SW without a strategy table is incomplete.",
            "Walk one request through the chosen strategy aloud.",
        ),
        5: board(
            "Tests earn their cost by buying down a named risk. Snapshots of class names rarely do; role-based interaction and failure paths often do.",
            "Ask “what risk does this test buy down?” on every PR.",
            "Trophy/Pyramid literacy continues from FE I — add cost/benefit, don’t contradict it.",
            "Zero assertions on save failure is a review fail even with many snapshots.",
        ),
        6: board(
            "AI suggests; the human ACCEPT/REJECTs with evidence: prompt, suggestion, decision, verification. Cognitive offloading without a defence is a shallow grade.",
            "Falsify unknown APIs and invented “docs” citations in under two minutes.",
            "Decision logs are graded artefacts, not diary fluff.",
            "Consistency is not a reason to hydrate everything.",
        ),
        7: board(
            "Performance budgets are a design constraint from Unit 7 onward: Core Web Vitals and CI gates shape behaviour; end-of-term audits invite last-minute theatre.",
            "Mandatory CI gate changes what students ship week to week.",
            "Less JS work → less energy — keep the ethics line audible.",
            "Contrast budget-from-day-one vs audit-at-the-end on the board.",
        ),
        8: board(
            "R3F is the same component model moved onto a scene graph: props, state, hooks still explain the click. Imperative Three.js escapes need a measured reason.",
            "Transfer skill > premature escape hatch.",
            "Album-cover brief: interface layer moves, thinking stays.",
            "“R3F is slow” is not evidence — measure, then justify.",
        ),
        9: board(
            "KTX2 literacy: file size is not GPU memory at runtime. ETC1S vs UASTC is a reasoned choice tied to the cover shader and brief.",
            "Smallest download can still OOM a mid-tier phone.",
            "Document why this cover uses which packing.",
            "Kill the misconception “compress harder = always better.”",
        ),
        10: board(
            "WebSockets are stateful and bidirectional; REST/GraphQL are largely request/response. The teaching stream is an honest placeholder until BE II synergy lands.",
            "Polling every 50 ms is not realtime architecture — compare battery, sockets, failure UX.",
            "Keep the React state update path visible: message → <code>setLatest</code>.",
            "Say out loud that the endpoint is a lab contract, not production magic.",
        ),
        11: board(
            "Capstone evidence is the defence: decisions, iterations, AI declarations, and narrating your own diff. Polish without explanation fails the construct.",
            "If they cannot defend network-first vs cache-first choices, they are not ready.",
            "Rehearse one real commit: intent → rejected alternative → proof.",
            "Live modification under question is expected.",
        ),
        12: board(
            "Draw the boundary once: FE I asks whether you can build and ship; FE II asks whether it should be this way and whether you can prove it. Do not re-teach hooks in the FE II exam — apply them inside new surfaces.",
            "Exam items live in islands, PWA, 3D, streams — not React 101.",
            "Keep the one-sentence premise on the board for the whole session.",
            "Point back to Unit 1 kickoff when students drift into FE I retreads.",
        ),
    },
}


THREADS_ES = json.loads(
    (Path(__file__).with_name("cr_threads_es.json")).read_text(encoding="utf-8")
)


def attach_threads(deck: dict, key: str, lang: str = "en") -> dict:
    source = THREADS[key] if lang == "en" else {
        int(num): html for num, html in THREADS_ES[key].items()
    }
    for item in deck["flow"]:
        trio = item.get("trio")
        if not trio:
            continue
        thread = source.get(trio["num"])
        if thread:
            trio["thread"] = thread
    if lang == "es" and key in THREADS_ES.get("howto", {}):
        deck["howto"]["intro"] = THREADS_ES["howto"][key]
    return deck


DECKS = {"fei": attach_threads(FEI, "fei"), "feii": attach_threads(FEII, "feii")}


def liquid_url(path: str) -> str:
    return "{{ '" + path + "' | relative_url }}"


def kicker(lang, num, role, topic=None):
    parts = [f'<span class="cr-kicker__num">{num:02d}</span>', f'<span class="cr-kicker__role">{CHROME[lang][role]}</span>']
    if topic:
        parts.append(f'<span class="cr-kicker__topic">{topic}</span>')
    parts.append('<span class="cr-steps" aria-hidden="true"><i></i><i></i><i></i></span>')
    return f'<p class="cr-kicker">{"".join(parts)}</p>'


def thread_block(lang, trio):
    thread = trio.get("thread")
    if not thread:
        return ""
    label = CHROME[lang]["thread"]
    return (
        f'<aside class="cr-thread" aria-label="{html.escape(label)}">'
        f'<p class="cr-thread__label">{label}</p>{thread}</aside>'
    )


def _resolve_lesson(lang, href, text_en, text_es=None):
    label = text_es if lang == "es" and text_es else text_en
    suffix = ""
    if lang == "es":
        es_href = href.replace("/lessons/en/", "/lessons/es/", 1)
        es_page = TRACKS.parent / es_href.strip("/") / "index.md"
        if es_page.exists():
            href = es_href
        else:
            suffix = " (EN)"
    return (
        f'<a href="{liquid_url(href)}" target="_blank" rel="noopener noreferrer">'
        f'{label}{suffix}</a>'
    )


def _practice_link(lang, item):
    label = item["text_es"] if lang == "es" and item.get("text_es") else item["text"]
    href = item["href"]
    if item.get("external"):
        return (
            f'<a href="{html.escape(href, quote=True)}" target="_blank" rel="noopener noreferrer">'
            f'{html.escape(label)}</a>'
        )
    # Site-relative track/lesson pages via Liquid; keep EN track when no ES twin.
    if lang == "es" and href.startswith("/tracks/en/"):
        rel = href.removeprefix("/tracks/en/")
        twin_md = TRACKS / "es" / rel / "index.md"
        twin_html = TRACKS / "es" / rel / "index.html"
        if twin_md.exists() or twin_html.exists():
            # ES track permalinks drop the /en/ segment when published that way.
            candidate = f"/tracks/{rel}"
            href = candidate
        else:
            label = f"{label} (EN)"
    return (
        f'<a href="{liquid_url(href)}" target="_blank" rel="noopener noreferrer">'
        f'{label}</a>'
    )


def practice_items(lang, keys):
    items = []
    for key in keys or []:
        for link in PRACTICE[key]["links"]:
            items.append(f"<li>{_practice_link(lang, link)}</li>")
    return "".join(items)


def practice_block(lang, keys):
    items = practice_items(lang, keys)
    if not items:
        return ""
    return (
        f'<p class="cr-source cr-source--practice">{CHROME[lang]["practice"]}</p>'
        f'<ul class="cr-refs cr-refs--practice">{items}</ul>'
    )


def practice_slide(lang):
    copy = PRACTICE_SLIDE[lang]
    vinyl = practice_items(lang, ["vinyl"])
    rust = practice_items(lang, ["rust"])
    return (
        f'<div class="cr cr-howto cr-practice-labs"><h2>{copy["h2"]}</h2>{copy["lede"]}'
        f'<h3>{copy["vinyl_h"]}</h3><ul class="cr-refs cr-refs--practice">{vinyl}</ul>'
        f'<h3>{copy["rust_h"]}</h3><ul class="cr-refs cr-refs--practice">{rust}</ul></div>'
    )


def source_block(lang, trio):
    """Lesson + experiment practice links on every trio slide; always target=_blank."""
    sources = trio.get("sources")
    if not sources and trio.get("source_href"):
        sources = [{
            "href": trio["source_href"],
            "text": trio.get("source_text", ""),
            "text_es": trio.get("source_text_es"),
        }]
    parts = []
    if sources:
        links = [
            _resolve_lesson(lang, item["href"], item["text"], item.get("text_es"))
            for item in sources
        ]
        items = "".join(f"<li>{link}</li>" for link in links)
        parts.append(
            f'<p class="cr-source">{CHROME[lang]["source"]}</p>'
            f'<ul class="cr-refs">{items}</ul>'
        )
    parts.append(practice_block(lang, trio.get("practices")))
    return "".join(parts)


def code_blocks(lang, blocks):
    out = []
    for block in blocks:
        src = block["src"]
        if "{{" in src or "{%" in src:
            raise SystemExit(f"Liquid opener inside code block: {src[:60]!r}")
        out.append(f'<p class="cr-code-label"><strong>{CHROME[lang][block["kind"]]}</strong> · {block["label"]}</p>'
                   f'<pre><code class="language-{block["lang"]}">{html.escape(src, quote=False)}</code></pre>')
    return "".join(out)


def epigraph(lang, item):
    qid = item["quote"][0 if lang == "en" else 1]
    quote = TTOD.read_quote(qid)
    open_q, close_q = CHROME[lang]["q"]
    return (f'<div class="cr cr--epigraph"><p class="cr-movement">{item["movement"]}</p>'
            f'<blockquote class="cr-epigraph"><p>{open_q}{html.escape(quote.text, quote=False)}{close_q}</p>'
            f'<footer>— Tao of Development, <code>{qid}</code></footer></blockquote></div>'), qid


def build_slides(deck, lang):
    d = DECKS[deck]
    t, h, c = d["title"], d["howto"], d["close"]
    slides = [
        f'<div class="cr cr-title"><p class="cr-kicker"><span class="cr-kicker__role">{t["kicker"]}</span></p>'
        f'<h1>{t["h1"]}</h1><p class="cr-subtitle">{t["subtitle"]}</p><p class="cr-lede">{t["lede"]}</p>'
        f'<p class="cr-byline">{t["byline"]}</p></div>',
        f'<div class="cr cr-howto"><h2>{h["h2"]}</h2><p>{h["intro"]}</p><ol class="cr-triad">'
        + "".join(f'<li><span class="cr-role cr-role--{role}">{CHROME[lang][role]}</span> {h[role]}</li>' for role in ("concept", "code", "query"))
        + f'</ol>{"" if h.get("outro_h2") else h["outro"]}</div>',
    ]
    if h.get("outro_h2"):
        slides.append(f'<div class="cr cr-howto"><h2>{h["outro_h2"]}</h2>{h["outro"]}</div>')
    slides.append(practice_slide(lang))
    quotes = []
    for item in d["flow"]:
        if "epigraph" in item:
            html_slide, qid = epigraph(lang, item["epigraph"])
            slides.append(html_slide)
            quotes.append(qid)
            continue
        trio = item["trio"]
        refs = source_block(lang, trio)
        thread = thread_block(lang, trio)
        slides.append(f'<div class="cr cr--concept">{kicker(lang, trio["num"], "concept")}<h2>{trio["concept_title"]}</h2>'
                      f'{trio["concept_body"]}{thread}{refs}</div>')
        if trio.get("blocks"):
            slides.append(f'<div class="cr cr--code">{kicker(lang, trio["num"], "code", trio["concept_title"])}<h2>{trio["code_title"]}</h2>'
                          f'{code_blocks(lang, trio["blocks"])}{trio.get("code_after", "")}{thread}{refs}</div>')
        if trio.get("question"):
            scenario = f'<p class="cr-scenario">{trio["scenario"]}</p>' if trio.get("scenario") else ""
            slides.append(f'<div class="cr cr--query">{kicker(lang, trio["num"], "query", trio["concept_title"])}{scenario}'
                          f'<h2 class="cr-query">{trio["question"]}</h2>{thread}{refs}</div>')
    close_practice = practice_block(lang, c.get("practices"))
    exam_label = c.get("exam_text_es") if lang == "es" and c.get("exam_text_es") else c.get("exam_text")
    exam_link = ""
    if c.get("exam_href") and exam_label:
        exam_link = (
            f'<p class="cr-source"><a href="{liquid_url(c["exam_href"])}" target="_blank" '
            f'rel="noopener noreferrer">{exam_label} →</a></p>'
        )
    slides.append(
        f'<div class="cr cr-close"><h2>{c["h2"]}</h2><ul class="cr-lights">'
        f'<li class="cr-light cr-light--green">{c["green"]}</li><li class="cr-light cr-light--yellow">{c["yellow"]}</li>'
        f'<li class="cr-light cr-light--red">{c["red"]}</li></ul><p>{c["note"]}</p><p class="cr-finale">{c["finale"]}</p>'
        f'<p class="cr-source"><a href="{liquid_url(c["link_href"][lang])}" target="_blank" rel="noopener noreferrer">{c["link_text"]} →</a></p>'
        f'{exam_link}{close_practice}</div>')
    return {"title": d["deck_title"], "slides": [{"content": s} for s in slides]}, quotes


def walk(node, path=""):
    if isinstance(node, dict):
        for key, value in node.items():
            child = f"{path}.{key}" if path else key
            if isinstance(value, str) and key in TRANSLATABLE:
                yield child, value
            elif isinstance(value, (dict, list)):
                yield from walk(value, child)
    elif isinstance(node, list):
        for index, value in enumerate(node):
            yield from walk(value, f"{path}[{index}]")


def assign(node, path, value):
    tokens = re.findall(r"[^.\[\]]+|\[\d+\]", path)
    for token in tokens[:-1]:
        node = node[int(token[1:-1])] if token.startswith("[") else node[token]
    last = tokens[-1]
    if last.startswith("["):
        node[int(last[1:-1])] = value
    else:
        node[last] = value


def write_deck(deck, lang):
    data, quotes = build_slides(deck, lang)
    blob = json.dumps(data, ensure_ascii=False, indent="\t")
    liquid = re.findall(r"\{\{.*?\}\}|\{%.*?%\}", blob)
    if any("relative_url" not in tag for tag in liquid):
        raise SystemExit(f"Unexpected Liquid in {deck}/{lang}: {liquid}")
    out = TRACKS / lang / "udit" / f"2627-{deck}" / "concepts-review" / "data" / "content.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(FRONTMATTER + blob + "\n", encoding="utf-8")
    print(f"{deck}/{lang}: {len(data['slides'])} slides · quotes {quotes} → {out}")


if __name__ == "__main__":
    if sys.argv[1:] != ["build", "en"] and sys.argv[1:] != ["build", "es"]:
        raise SystemExit("usage: cr_content.py build en|es")
    lang = sys.argv[2]
    if lang == "en":
        fields = {deck: dict(walk(data)) for deck, data in DECKS.items()}
        Path("/tmp/cr-fields-en.json").write_text(json.dumps(fields, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"fields: {sum(len(v) for v in fields.values())} strings → /tmp/cr-fields-en.json")
    else:
        translated = json.loads(Path("/tmp/cr-fields-es.json").read_text(encoding="utf-8"))
        for deck in DECKS:
            DECKS[deck] = copy.deepcopy(DECKS[deck])
            for path, value in translated[deck].items():
                assign(DECKS[deck], path, value)
            # Board-thread twins are source-authored ES (Ollama may be busy); re-apply after field merge.
            attach_threads(DECKS[deck], deck, lang="es")
    for deck in DECKS:
        write_deck(deck, lang)
