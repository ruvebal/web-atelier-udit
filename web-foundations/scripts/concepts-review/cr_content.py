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
           "template": "Template", "source": "Taught in", "q": ("“", "”")},
    "es": {"concept": "Concepto", "code": "Código clave", "query": "Pregunta crítica", "excerpt": "Extracto",
           "template": "Plantilla", "source": "Se enseña en", "q": ("«", "»")},
}

TRANSLATABLE = {
    "deck_title", "kicker", "subtitle", "lede", "h2", "intro", "concept", "code", "query", "outro",
    "movement", "concept_title", "concept_body", "code_title", "label", "code_after", "scenario",
    "question", "source_text", "green", "yellow", "red", "note", "finale", "link_text", "outro_h2",
}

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
    "howto": {"h2": "How to use this deck", "intro": "Every concept arrives as a trio:", **HOWTO_TRIAD,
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
            "question": "What breaks, and which decision (D-23) did they violate?"}},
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
            "question": "Why is importing Svelte inside <code>packages/matrix</code> a <strong>worse</strong> smell than putting a second island on <code>/gallery/</code>?"}},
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
            "question": "Which gate fails, and who reviews the PR (seat / CODEOWNERS)?"}},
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
            "question": "Why is “reuse the About parallax on the editor hero” a performance <em>and</em> product-risk decision, not a taste decision?"}},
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
            "question": "What do you study before the defence: the demo script, or the plan math?"}},
    ],
    "close": {"h2": "Exam stance", **LIGHTS,
              "note": "If a test-wise guesser could pass without Mondrian practice, the item would have failed. Ours are built not to.",
              "finale": "Study the stack. Trace one click through the topology. Defend one number.",
              "link_text": "How to pass Front-End I",
              "link_href": {"en": "/tracks/en/fei/how-to-pass-this-track/", "es": "/tracks/fei/how-to-pass-this-track/"}},
}

FEII = {
    "deck_title": "Front-End II · Concept Review — UDIT 2026-27",
    "title": {"kicker": "Concept review", "h1": "Front-End II", "subtitle": "Systems of interfaces",
              "lede": "<strong>Critical coding</strong>: decide, measure, defend.",
              "byline": "Rubén Vega Balbás, PhD · UDIT 2026-27"},
    "howto": {"h2": "How to use this deck", "intro": "Every concept arrives as a trio, and each trio ends with a yellow- or red-light query:", **HOWTO_TRIAD,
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
            "question": "Which Vital likely suffers first, and which directive would you try before deleting features?"}},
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
            "question": "Why make the performance budget a <strong>mandatory</strong> CI gate from Unit 7 onward, instead of an end-of-term audit? What behaviour does each design invite?"}},
        {"epigraph": {"movement": "Movement III · Same model, new surfaces", "quote": ["arch-004", "arch-065"]}},
        {"trio": {
            "num": 8, "concept_title": "R3F transfer",
            "concept_body": "<p>Same component model (props, state, hooks) → a WebGL scene graph.</p><p>Album-cover exercise: the interface layer moves; the thinking stays.</p>",
            "source_href": "/lessons/en/feii/unit-8-r3f-fundamentals/", "source_text": "Unit 8 · React Three Fiber", "source_text_es": "Unidad 8 · React Three Fiber",
            "code_title": "A clickable mesh",
            "blocks": [ex("Unit 8", "jsx", "<Canvas>\n  <mesh onClick={() => setActive((v) => !v)}>\n    <boxGeometry />\n    <meshStandardMaterial color={active ? 'red' : 'blue'} />\n  </mesh>\n</Canvas>")],
            "scenario": "A teammate rewrites state into imperative Three.js outside React “because R3F is slow.”",
            "question": "What transferable skill did they throw away, and when is an escape hatch justified?"}},
        {"trio": {
            "num": 9, "concept_title": "KTX2 literacy",
            "concept_body": "<p>ETC1S vs UASTC: <strong>file size ≠ GPU memory at runtime</strong>.</p><p>Choose with a reason tied to the cover shader and the album brief, not a default “compress harder”.</p>",
            "source_href": "/lessons/en/feii/ktx2-basis/", "source_text": "KTX2/Basis · texture choice from first principles", "source_text_es": "KTX2/Basis · elección de textura",
            "code_title": "Two packings, one decision",
            "blocks": [ex("texture pipeline", "text", "source PNG/EXR\n  → KTX2 ETC1S  (smaller file, different quality profile)\n  → KTX2 UASTC  (often heavier file / different GPU tradeoff)\nDocument why this cover uses which.")],
            "scenario": "Shipping the smallest file still runs a mid-tier phone out of memory at runtime.",
            "question": "Which misconception about KTX2 does the student still hold?"}},
        {"trio": {
            "num": 10, "concept_title": "Stateful streams",
            "concept_body": "<p>WebSocket: a bidirectional, stateful connection. REST and GraphQL: request/response, largely stateless.</p><p>Placeholder teaching endpoint: <code>ws://localhost:8000/device-stream</code> sending <code>{ deviceId, sensorType, value, timestamp }</code>, honest about being a placeholder until the BE II synergy lands.</p>",
            "source_href": "/lessons/en/feii/unit-10-iot-python-backend/", "source_text": "Unit 10 · IoT control panel", "source_text_es": "Unidad 10 · Panel IoT",
            "code_title": "One socket, same component model",
            "blocks": [ex("device stream", "js", "const ws = new WebSocket('ws://localhost:8000/device-stream');\nws.onmessage = (ev) => {\n  const reading = JSON.parse(ev.data);\n  setLatest(reading); // component model unchanged\n};")],
            "question": "Polling REST every 50 ms “to feel realtime” vs one WebSocket: compare battery, server sockets, and failure UX when the lab API is down."}},
        {"epigraph": {"movement": "Movement IV · Defend the diff", "quote": ["wis-005", "wis-031"]}},
        {"trio": {
            "num": 11, "concept_title": "Capstone evidence",
            "concept_body": "<p><code>decisions.md</code> · <code>iterations.md</code> · an AI declaration per unit and tool · an oral defence of <strong>your diff</strong>.</p><p>Verify and narrate: polish without explanation fails the construct.</p>",
            "source_href": "/lessons/en/feii/unit-12-capstone-defence/", "source_text": "Unit 12 · Capstone oral defence", "source_text_es": "Unidad 12 · Defensa oral del capstone",
            "code_title": "Defence prep",
            "blocks": [ex("rehearse it on one of your own commits", "text", "Pick one commit.\nExplain: intent → alternative rejected → how you proved it.\nModify live if asked.", kind="template")],
            "scenario": "You cannot explain why you chose network-first for <code>/api/sensors</code> but cache-first for <code>/</code>.",
            "question": "Are you ready for the oral, yes or no, and what do you review tonight?"}},
        {"trio": {
            "num": 12, "concept_title": "FE I → FE II boundary",
            "concept_body": "<p>FE I: <em>can I build and ship this?</em></p><p>FE II: <em>should it be this way, and can I prove it?</em></p><p>Do not re-litigate hooks and router basics in the exam: apply them inside islands, PWA, 3D and streams.</p>",
            "source_href": "/lessons/en/feii/unit-1-kickoff/", "source_text": "Unit 1 · From FE I React to production architecture", "source_text_es": "Unidad 1 · De React en FE I a arquitectura de producción", }},
    ],
    "close": {"h2": "Exam stance", **LIGHTS,
              "note": "Green, yellow and red light questions all appear. Red light means the answer is <strong>not</strong> already memorized: you construct it from course models.",
              "finale": "Decide the boundary. Measure the cost. Defend the diff.",
              "link_text": "How to pass Front-End II",
              "link_href": {"en": "/tracks/en/feii/how-to-pass-this-track/", "es": "/tracks/feii/how-to-pass-this-track/"}},
}

DECKS = {"fei": FEI, "feii": FEII}


def liquid_url(path: str) -> str:
    return "{{ '" + path + "' | relative_url }}"


def kicker(lang, num, role, topic=None):
    parts = [f'<span class="cr-kicker__num">{num:02d}</span>', f'<span class="cr-kicker__role">{CHROME[lang][role]}</span>']
    if topic:
        parts.append(f'<span class="cr-kicker__topic">{topic}</span>')
    parts.append('<span class="cr-steps" aria-hidden="true"><i></i><i></i><i></i></span>')
    return f'<p class="cr-kicker">{"".join(parts)}</p>'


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


def source_block(lang, trio):
    """Lesson references on every trio slide: one link or a short list, always target=_blank."""
    sources = trio.get("sources")
    if not sources and trio.get("source_href"):
        sources = [{
            "href": trio["source_href"],
            "text": trio.get("source_text", ""),
            "text_es": trio.get("source_text_es"),
        }]
    if not sources:
        return ""
    links = [
        _resolve_lesson(lang, item["href"], item["text"], item.get("text_es"))
        for item in sources
    ]
    # Always a list (even for one lesson) so every triad has a stable refs block + target=_blank.
    items = "".join(f"<li>{link}</li>" for link in links)
    return (
        f'<p class="cr-source">{CHROME[lang]["source"]}</p>'
        f'<ul class="cr-refs">{items}</ul>'
    )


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
    quotes = []
    for item in d["flow"]:
        if "epigraph" in item:
            html_slide, qid = epigraph(lang, item["epigraph"])
            slides.append(html_slide)
            quotes.append(qid)
            continue
        trio = item["trio"]
        refs = source_block(lang, trio)
        slides.append(f'<div class="cr cr--concept">{kicker(lang, trio["num"], "concept")}<h2>{trio["concept_title"]}</h2>'
                      f'{trio["concept_body"]}{refs}</div>')
        if trio.get("blocks"):
            slides.append(f'<div class="cr cr--code">{kicker(lang, trio["num"], "code", trio["concept_title"])}<h2>{trio["code_title"]}</h2>'
                          f'{code_blocks(lang, trio["blocks"])}{trio.get("code_after", "")}{refs}</div>')
        if trio.get("question"):
            scenario = f'<p class="cr-scenario">{trio["scenario"]}</p>' if trio.get("scenario") else ""
            slides.append(f'<div class="cr cr--query">{kicker(lang, trio["num"], "query", trio["concept_title"])}{scenario}'
                          f'<h2 class="cr-query">{trio["question"]}</h2>{refs}</div>')
    slides.append(
        f'<div class="cr cr-close"><h2>{c["h2"]}</h2><ul class="cr-lights">'
        f'<li class="cr-light cr-light--green">{c["green"]}</li><li class="cr-light cr-light--yellow">{c["yellow"]}</li>'
        f'<li class="cr-light cr-light--red">{c["red"]}</li></ul><p>{c["note"]}</p><p class="cr-finale">{c["finale"]}</p>'
        f'<p class="cr-source"><a href="{liquid_url(c["link_href"][lang])}" target="_blank" rel="noopener noreferrer">{c["link_text"]} →</a></p></div>')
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
    for deck in DECKS:
        write_deck(deck, lang)
