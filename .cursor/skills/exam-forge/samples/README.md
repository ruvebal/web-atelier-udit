# exam-forge samples (public fixtures)

Invented demo banks for testing exporters. Not real exams: real banks stay in
`private/exams/` (gitignored).

| Source | Schema | Course | Canvas zip |
|---|---|---|---|
| `canvas-sample-fe.yml` | exam-forge (all 5 types, `es`) | Front-End (FE-I / FE-II) | `out/canvas-sample-fe-canvas-qti.zip` |
| `canvas-sample-dc.yml` | `dc-question-bank/v1` (`mcq`, `short`, `case`) | Digital Creativity (UEM) | `out/canvas-sample-dc-canvas-qti.zip` |

`out/*-grader-notes.md` shows what the exporter keeps out of the zip (essay rubrics,
DC model answers).

Regenerate and check (from this folder):

```bash
node ../scripts/yaml-to-canvas-qti.js --input=canvas-sample-fe.yml \
  --outdir=out/canvas-sample-fe-canvas-qti --zip=out/canvas-sample-fe-canvas-qti.zip
node ../scripts/yaml-to-canvas-qti.js --input=canvas-sample-dc.yml \
  --outdir=out/canvas-sample-dc-canvas-qti --zip=out/canvas-sample-dc-canvas-qti.zip \
  --lesson-base=https://ruvebal.github.io/digital-creativity-uem
python3 ../scripts/validate-canvas-qti.py out/canvas-sample-fe-canvas-qti.zip
python3 ../scripts/validate-canvas-qti.py out/canvas-sample-dc-canvas-qti.zip
```

The unzipped `out/*-canvas-qti/` folders are build output and not committed.
