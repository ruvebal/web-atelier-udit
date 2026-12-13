# Canvas QTI export rules (QTI 1.2, Classic Quizzes / New Quizzes)

How `scripts/yaml-to-canvas-qti.js` builds a zip that Canvas imports with points,
types and feedback intact, and how to check it before upload. Written 2026-12 from
Canvas's own exporter source (`instructure/canvas-lms`, `lib/cc/qti/qti_items.rb`,
`qti_generator.rb`, `qti_manifest.rb`) and the Canvas import guide.

---

## Why QTI 1.2, and why Canvas's own flavour

- Canvas imports **QTI 1.2 and 2.1** zips through *Settings → Import Course Content →
  QTI .zip file*. ([Canvas guide](https://community.canvaslms.com/docs/DOC-2868))
- Every QTI 1.2 import runs through Instructure's QTIMigrationTool, and Canvas then
  reads its own metadata fields (`question_type`, `points_possible`) back. The safest
  package is therefore **the one Canvas exports itself** (non-CC QTI 1.2). That is what
  this script emits.
- The same zip imports into **New Quizzes** when the institution enables "Import
  existing content as New Quizzes content" and the course has New Quizzes on. Canvas
  notes two conversions on that path: multiple-dropdown questions show as matching,
  and quizzes drawing from banks lose those random questions.
- Blackboard's QTI 2.1 package (`yaml-to-qti.js`) is **not** reused: its `MAXSCORE`
  convention and bank layout are Blackboard-specific, and Canvas would default points.

## Package layout

```text
imsmanifest.xml                         ← must be at the zip root (same rule as Blackboard)
g<md5>/g<md5>.xml                       ← <questestinterop> → <assessment> → <section ident="root_section"> → <item>…
g<md5>/assessment_meta.xml              ← Canvas quiz settings (cccv1p0 namespace)
non_cc_assessments/                     ← empty, as in Canvas exports
```

Manifest resources:

| Resource | `type` | Points to |
|---|---|---|
| quiz | `imsqti_xmlv1p2` | `g<md5>/g<md5>.xml`, depends on the meta resource |
| meta | `associatedcontent/imscc_xmlv1p1/learning-application-resource` | `g<md5>/assessment_meta.xml` |

Identifiers are stable md5 hashes of the source file name, title and question id, so
re-exporting the same bank gives the same idents and diffs stay readable.

## Item rules

Each `<item>` carries `<itemmetadata>` fields Canvas reads back:

| Field | Value |
|---|---|
| `question_type` | Canvas type (table below) |
| `points_possible` | from `points` (dot decimal, e.g. `0.5`, `2.0`) |
| `original_answer_ids` | the choice `ident`s, comma-separated |
| `assessment_question_identifierref` | stable id for the bank copy |

Scoring uses `SCORE` 0–100 (percentage of the item), never raw points.
Question and feedback HTML goes in `<mattext texttype="text/html">`, XML-escaped
(Canvas's own convention; not CDATA). Choice text is `text/plain`.

| exam-forge `type` | Canvas `question_type` | Notes |
|---|---|---|
| `multichoice` (`single: true`) | `multiple_choice_question` | one key, `varequal` → `SCORE 100` |
| `multichoice` (`single: false`) | `multiple_answers_question` | all-or-nothing `<and>` with `<not>` for wrong options (Canvas then applies its own partial credit setting) |
| `truefalse` | `true_false_question` | labels `Verdadero/Falso` (es) or `True/False` (en) |
| `matching` | `matching_question` | one `response_lid` per premise; equal answers share a match id; `SCORE` added per correct pair |
| `gapselect` | `multiple_dropdowns_question` | **native** in Canvas (Blackboard degrades it to essay). `[[n]]` follows Moodle semantics: option *n* counted across all groups is the key, and the dropdown lists every option in its group. The stem gets `[gap1]`, `[gap2]`… |
| `essay` | `essay_question` | manually graded |

`dc-question-bank/v1` (Digital Creativity) and `ct-question-bank/v1` (Creativity Techniques,
same shape) map `mcq` → `multiple_choice_question`
(the key is placed at a stable pseudo-random position, and Canvas shuffle is on) and
`short` / `case` → `essay_question`. Points default to `mcq:1, short:1, case:2`;
override with `--points=mcq:1,short:2,case:3`. Filter with `--units=I1,I3` or
`--ids=…`. Link items to lessons with `--lesson-base=https://ruvebal.github.io/digital-creativity-uem`.

## Feedback and what students see

- After-response feedback is the same text the Moodle and Blackboard exporters emit
  (`generalfeedback`, or correct-answer feedback + `lesson_ref` link), as `general_fb`.
  Per-answer `feedback` becomes `<id>_fb`.
- **Essay rubrics are never put in the zip.** Canvas has no grader-only field, so
  `grader_info` (exam-forge) and the model `answer` of DC `short`/`case` items go to a
  sibling `<base>-grader-notes.md` next to the package. Keep it private.
- `assessment_meta.xml` imports the quiz **unpublished** (`available=false`), with
  `show_correct_answers=false`, 1 attempt, and the time limit from
  `metadata.duration_minutes` (`--time-limit`, `--attempts`, `--no-shuffle` override).
- Anti-AI material stays where `exam-authoring.mdc` puts it. Canvas sanitises HTML on
  import, so do not rely on hidden spans or styles surviving in a Canvas copy.

## Validate before upload

```bash
python3 .cursor/skills/exam-forge/scripts/validate-canvas-qti.py out/my-exam-canvas-qti.zip
```

Standard library only. It checks: manifest at the zip root, every referenced file
present, no path escapes, well-formed XML, QTI 1.2 namespace, unique idents, Canvas
type and points metadata, every `varequal` points at a real choice, one key per
single-answer item, one scoring rule per matching/dropdown group, dropdown blanks
present in the stem, every `displayfeedback` resolves, HTML tags balanced, and
`assessment_meta` points equal the sum of items.

Two optional deeper checks, using files from
[`instructure/QTIMigrationTool`](https://github.com/instructure/QTIMigrationTool)
(clone it once, anywhere):

```bash
# DTD: validate the assessment against the IMS QTI ASI 1.2.1 DTD (needs xmllint)
python3 validate-canvas-qti.py my.zip --dtd=~/src/QTIMigrationTool/schemas/ims_qtiasiv1p2p1.dtd

# Canvas converter dry run: runs the same migrate.py Canvas runs on import and checks
# it emits one QTI 2.1 item per source item. This executes that repo's Python code.
python3 validate-canvas-qti.py my.zip --canvas-tool=~/src/QTIMigrationTool
```

`export-exam.sh` runs the structural check automatically; set `CANVAS_DTD=…` to add
the DTD layer.

## Import in Canvas

1. Course → **Settings → Import Course Content**.
2. Content type: **QTI .zip file**. Choose the `*-canvas-qti.zip`.
3. Optional: pick a question bank, and choose to import as New Quizzes content if
   your institution offers that option.
4. Open the imported quiz (unpublished), check points and settings, publish.

## Common failures

| Symptom | Cause |
|---|---|
| "No quizzes found" / empty import | zip made from the parent folder (manifest not at root), or content type set to *Canvas Course Export* instead of *QTI .zip file* |
| Points look wrong after import | `points_possible` missing or non-numeric in a hand-edited package; re-export and re-check |
| Dropdown question shows as matching | expected on the New Quizzes path |
| HTML shows as text | HTML put in `text/plain` mattext, or double-escaped |
