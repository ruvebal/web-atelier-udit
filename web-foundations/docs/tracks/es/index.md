---
layout: track
title: 'Cursos de Aprendizaje — WEB ATELIER (UDIT)'
description: 'Rutas de aprendizaje temáticas que agrupan lecciones canónicas en cursos especializados.'
lang: es
status: in progress
---

# Cursos de Aprendizaje

Bienvenido a los cursos de WEB ATELIER. Aquí encontrarás rutas de aprendizaje temáticas que agrupan lecciones canónicas en experiencias completas y estructuradas.

## 🎯 Proyectos actuales del atelier

**FE I** → Neoplastix; **FE II** → portadas, TTOD y Tidal Orrery. Cada tarea en Web Atelier enlaza al brief autoritativo en el producto / repo.

| Proyecto | Curso | Tarea | Demo |
| -------- | ----- | ----- | ---- |
{% for project in site.data.studio_projects.projects -%}
| **{{ project.title.es }}** — {{ project.subtitle.es }} | {{ project.course }} | [Tarea →]({% if project.assignment_path_es %}{{ project.assignment_path_es | relative_url }}{% else %}{{ project.assignment_path | relative_url }}{% endif %}) | [Abrir →]({{ project.live_url }}) |
{% endfor %}

Índice: [Tareas de proyectos del atelier]({{ '/lessons/es/assignments/' | relative_url }}).

## 📚 Cursos Disponibles

### Prep. de examen

Ábrelas antes de un parcial o final: deck de conceptos, examen de entrenamiento (web) y guía de aprobación.

| Asignatura | Repaso de conceptos | Examen de entrenamiento | Cómo aprobar |
| --- | --- | --- | --- |
| **Front-End I** | [Repaso →]({{ '/tracks/fei/concepts-review/' | relative_url }}) | [Entrenamiento →]({{ '/exam/fei-training/' | relative_url }}) | [Cómo aprobar →]({{ '/tracks/fei/how-to-pass-this-track/' | relative_url }}) |
| **Front-End II** | [Repaso →]({{ '/tracks/feii/concepts-review/' | relative_url }}) | [Entrenamiento →]({{ '/exam/feii-training/' | relative_url }}) | [Cómo aprobar →]({{ '/tracks/feii/how-to-pass-this-track/' | relative_url }}) |

### Desarrollo Web: Front-End I

**Duración:** anual, 6 ECTS (150 h · 30 h laboratorio)
**Público:** Grado en Desarrollo Full-Stack y Grado en Ciencia de Datos e IA
**Objetivo:** Construir la base durable del front-end: HTML, CSS, JavaScript, React, accesibilidad, rendimiento y proyecto publicado

- [Ver track →]({{ '/tracks/fei/' | relative_url }})
- [**Repaso de conceptos** →]({{ '/tracks/fei/concepts-review/' | relative_url }})
- [**Examen de entrenamiento** →]({{ '/exam/fei-training/' | relative_url }})
- [Cómo aprobar →]({{ '/tracks/fei/how-to-pass-this-track/' | relative_url }})
- [EN →]({{ '/tracks/en/fei/' | relative_url }})

---

### Front-End II — Desarrollo Web: Front-End II

**Duración:** semestral, 6 ECTS (150 h · 30 h laboratorio)
**Público:** Grado en Desarrollo Full-Stack y Grado en Ciencia de Datos e IA
**Objetivo:** Pasar de interfaces a sistemas de interfaces: Astro, PWA, testing, performance, R3F, shaders e IoT/Python

- [Ver track →]({{ '/tracks/feii/' | relative_url }})
- [**Repaso de conceptos** →]({{ '/tracks/feii/concepts-review/' | relative_url }})
- [**Examen de entrenamiento** →]({{ '/exam/feii-training/' | relative_url }})
- [Cómo aprobar →]({{ '/tracks/feii/how-to-pass-this-track/' | relative_url }})
- [EN →]({{ '/tracks/en/feii/' | relative_url }})

---

### 🎨 Ilustración Aplicada: Productos Digitales Web-App

**Duración:** 4 sesiones (16 horas)
**Público:** Estudiantes de Ilustración Aplicada
**Objetivo:** Convertir tu lenguaje visual en un producto web publicado

[Ver Curso →]({{ '/tracks/es/ilustracion-webapp/' | relative_url }})

---

### ◈ HELIOS DECK — Observatorio Cósmico de Datos Geofísicos

**Duración:** 8 sprints (~16 semanas)
**Público:** Estudiantes de Desarrollo Web Fullstack
**Objetivo:** Construir un dashboard de clima espacial con React Router v7 SSR, SQLite, WebSockets y APIs públicas

[Ver Curso →]({{ '/tracks/es/geo-physical-aggregator/' | relative_url }})

---

## 🚧 Próximamente

Estamos trabajando en nuevos cursos especializados:

- UX/UI Design
- Accesibilidad Web

---

## 🎯 ¿Qué es un Curso?

Un **curso** es una ruta de aprendizaje que:

- **Agrupa lecciones canónicas** en una secuencia coherente
- **Define objetivos claros** y entregables concretos
- **Sigue la metodología ATELIER** (Exploración, Conceptualización, Producción, Exhibición, Reflexión)
- **Conecta teoría y práctica** con proyectos reales
- **Adapta el contenido** a perfiles específicos (ilustradores, diseñadores, desarrolladores)

---

## 🔄 Metodología ATELIER

Todos nuestros cursos siguen la metodología ATELIER:

1. **Exploración** — Investigación y referentes
2. **Conceptualización** — Ideas y wireframes
3. **Producción** — Desarrollo y creación
4. **Exhibición** — Presentación y feedback
5. **Reflexión** — Análisis y mejora continua

[Más sobre la metodología →]({{ '/methodology/es/' | relative_url }})
