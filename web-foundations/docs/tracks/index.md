---
layout: track
title: 'Learning Tracks / Cursos de Aprendizaje — WEB ATELIER (UDIT)'
description: 'Thematic learning paths that group canonical lessons into specialized courses. Available in multiple languages.'
lang: en
permalink: /tracks/
status: in progress
---

# Learning Tracks / Cursos de Aprendizaje

This hub centralizes **thematic learning paths** that group canonical lessons into complete, structured experiences. The resources below are organized by language.

## Available Locales

| Locale | Resource                                                             | Format        | Notes                                    |
| ------ | -------------------------------------------------------------------- | ------------- | ---------------------------------------- |
| **ES** | [Cursos de Aprendizaje]({{ '/tracks/es/' | relative_url }}) | HTML/Markdown | Rutas de aprendizaje en español          |
| **EN** | [Learning Tracks]({{ '/tracks/en/' | relative_url }})       | HTML/Markdown | UDIT degree courses (Front-End I and II) |

## 🎯 Current studio projects

Live cohort products (GitHub Pages / custom domain). Assignment indexes live in Web Atelier and link out to each product’s own brief.

| Project | Course | Assignment | Live | Repo |
| ------- | ------ | ---------- | ---- | ---- |
{% for project in site.data.studio_projects.projects -%}
| **{{ project.title.en }}** — {{ project.subtitle.en }} | {{ project.course }} | [Assignment →]({{ project.assignment_path | relative_url }}) | [Open →]({{ project.live_url }}) | [GitHub]({{ project.repo_url }}) |
{% endfor %}

Hub: [Studio project assignments]({{ '/lessons/en/assignments/' | relative_url }}).

## 🎓 UDIT Degree Courses 2026–27

| Course | Year | Load | Track | Sequence |
| ------ | ---- | ---- | ----- | -------- |
| **Desarrollo Web: Front-End I** | 2nd, annual | 6 ECTS · 150 h (30 h lab) | [/tracks/fei/]({{ '/tracks/fei/' | relative_url }}) | [React sequence]({{ '/lessons/en/react/' | relative_url }}) |
| **Desarrollo Web: Front-End II** | 3rd, 1 semester | 6 ECTS · 150 h (30 h lab) | [/tracks/feii/]({{ '/tracks/feii/' | relative_url }}) | [12-unit sequence]({{ '/lessons/en/feii/' | relative_url }}) |

Both are taught in the **Grado en Desarrollo Full-Stack** and the **Grado en Ciencia de Datos e IA**.

### Exam prep

| Course | Training exam | Concept review | How to pass |
| ------ | ------------- | -------------- | ----------- |
| **Front-End I** | [Training →]({{ '/exam/fei-training/' | relative_url }}) | [ES]({{ '/tracks/fei/concepts-review/' | relative_url }}) · [EN]({{ '/tracks/en/fei/concepts-review/' | relative_url }}) | [ES]({{ '/tracks/fei/how-to-pass-this-track/' | relative_url }}) · [EN]({{ '/tracks/en/fei/how-to-pass-this-track/' | relative_url }}) |
| **Front-End II** | [Training →]({{ '/exam/feii-training/' | relative_url }}) | [ES]({{ '/tracks/feii/concepts-review/' | relative_url }}) · [EN]({{ '/tracks/en/feii/concepts-review/' | relative_url }}) | [ES]({{ '/tracks/feii/how-to-pass-this-track/' | relative_url }}) · [EN]({{ '/tracks/en/feii/how-to-pass-this-track/' | relative_url }}) |

Hub: [Exámenes de entrenamiento]({{ '/exam/' | relative_url }}). Graded papers are not published online.

## What are Learning Tracks?

**Learning tracks** (or **cursos de aprendizaje**) are thematic learning paths that:

- **Group canonical lessons** into a coherent sequence
- **Define clear objectives** and concrete deliverables
- **Follow the ATELIER methodology** (Exploration, Conceptualization, Production, Exhibition, Reflection)
- **Connect theory and practice** with real projects
- **Adapt content** to specific profiles (illustrators, designers, developers)

## Alignment with Methodology

- **ATELIER Framework:** All tracks follow the Exploration → Conceptualization → Production → Exhibition → Reflection cycle
- **Canonical Lessons:** Tracks reference and sequence lessons from the [canonical lessons repository]({{ '/lessons/' | relative_url }})
- **Methodology Integration:** Each track aligns with the pedagogical framework described in the [methodology section]({{ '/methodology/' | relative_url }})

---

**Authorship:** Rubén Vega Balbás, PhD (UDIT) · ORCID: [0000-0001-6862-9081](https://orcid.org/0000-0001-6862-9081)
**License:** Content CC BY-NC-SA 4.0

_Critical Coding for a Better Living._
