---
layout: track
title: 'Learning Tracks — WEB ATELIER (UDIT)'
description: 'Thematic learning paths that group canonical lessons into complete, structured courses.'
lang: en
permalink: /tracks/en/
status: in progress
---

# Learning Tracks

Thematic learning paths that group canonical lessons into complete, structured experiences. Each track sequences lessons from the [canonical lesson library]({{ '/lessons/en/' | relative_url }}) — it never duplicates their content.

## 🎯 Current studio projects

Live cohort products. **FE I** owns Neoplastix; **FE II** owns album covers, TTOD, and Tidal Orrery. Assignment pages index each product and link out to the authoritative brief.

| Project | Course | Assignment | Live |
| ------- | ------ | ---------- | ---- |
{% for project in site.data.studio_projects.projects -%}
| **{{ project.title.en }}** — {{ project.subtitle.en }} | {{ project.course }} | [Assignment →]({{ project.assignment_path | relative_url }}) | [Open →]({{ project.live_url }}) |
{% endfor %}

Hub: [Studio project assignments]({{ '/lessons/en/assignments/' | relative_url }}).

## 🎓 UDIT Degree Courses 2026–27

Taught in the **Grado en Desarrollo Full-Stack** and the **Grado en Ciencia de Datos e IA**.

### Exam prep

Open these before a midterm or final: concept deck, interactive training exam, and how-to-pass guide.

| Course | Concept review | Training exam | How to pass |
| --- | --- | --- | --- |
| **Front-End I** | [Concept review →]({{ '/tracks/en/fei/concepts-review/' | relative_url }}) | [Training exam →]({{ '/exam/fei-training/' | relative_url }}) | [How to pass →]({{ '/tracks/en/fei/how-to-pass-this-track/' | relative_url }}) |
| **Front-End II** | [Concept review →]({{ '/tracks/en/feii/concepts-review/' | relative_url }}) | [Training exam →]({{ '/exam/feii-training/' | relative_url }}) | [How to pass →]({{ '/tracks/en/feii/how-to-pass-this-track/' | relative_url }}) |

### Studio pilot: Rust/Wasm Music Visualizer

Three four-hour studios connecting Rust/Wasm, Web Audio and GPU 3D through a separately versioned experiment repository. The route is [indexed here]({{ '/tracks/en/udit/rust-wasm-music-visualizer/' | relative_url }}); its six canonical lessons are [listed in the lesson library]({{ '/lessons/en/rust-wasm-music-visualizer/' | relative_url }}).

### Desarrollo Web: Front-End I

**Duration:** annual, 6 ECTS (150 h · 30 h lab)
**Year:** 2nd
**Arc:** Semester 1 vanilla HTML/CSS/JS without frameworks → Semester 2 modern React with AI-assisted development

Front-end fundamentals as the human-facing interaction layer: semantic structure, the DOM, state, accessibility, and API interaction — taught twice, once framework-free and once with React, so the durable concepts are visibly independent of the framework.

- [View track →]({{ '/tracks/en/fei/' | relative_url }})
- [**Concept review** →]({{ '/tracks/en/fei/concepts-review/' | relative_url }})
- [**Training exam** →]({{ '/exam/fei-training/' | relative_url }})
- [How to pass it →]({{ '/tracks/en/fei/how-to-pass-this-track/' | relative_url }})
- [React sequence →]({{ '/lessons/en/react/' | relative_url }})
- [Índice ES →]({{ '/tracks/fei/' | relative_url }})

---

### Front-End II — Desarrollo Web: Front-End II

**Duration:** one semester, 6 ECTS (150 h · 30 h lab)
**Year:** 3rd
**Arc:** Production architecture → resilience & quality → the interface-layer frontier → capstone

Where Front-End I closes. Meta-framework architecture (Astro islands), PWA/offline, testing strategy and AI-assisted code review, performance engineering, and the frontier where "front-end = website" stops being true: 3D/WebGL interfaces, IoT/robotics control panels, and Python-backed services.

- [View track →]({{ '/tracks/en/feii/' | relative_url }})
- [**Concept review** →]({{ '/tracks/en/feii/concepts-review/' | relative_url }})
- [**Training exam** →]({{ '/exam/feii-training/' | relative_url }})
- [How to pass it →]({{ '/tracks/en/feii/how-to-pass-this-track/' | relative_url }})
- [12-unit sequence →]({{ '/lessons/en/feii/' | relative_url }})
- [Índice ES →]({{ '/tracks/feii/' | relative_url }})

---

## 🌍 Other locales

Spanish-language tracks — including _Ilustración Aplicada_ and _HELIOS DECK_ — are listed at [Cursos de Aprendizaje]({{ '/tracks/es/' | relative_url }}).

---

## What are learning tracks?

- **Group canonical lessons** into a coherent taught sequence
- **Define clear objectives** and concrete deliverables
- **Follow the ATELIER methodology** — Exploration → Conceptualization → Production → Exhibition → Reflection
- **Connect theory and practice** through real, published projects
- **Declare AI assistance** openly, following the [AI Practical Guide]({{ '/methodology/en/ai-practical-guide/' | relative_url }})
- **Architecture primer** (not nested under React): [AI-assisted development]({{ '/lessons/en/ai-assisted-development/' | relative_url }})

---

**Authorship:** Rubén Vega Balbás, PhD (UDIT) · ORCID: [0000-0001-6862-9081](https://orcid.org/0000-0001-6862-9081)
**License:** Content CC BY-NC-SA 4.0

_Critical Coding for a Better Living._
