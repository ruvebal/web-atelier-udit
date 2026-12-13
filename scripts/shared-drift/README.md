# Shared-file drift check

`web-atelier-udit` is the canonical home for code that the sibling course repos
copy: the favicon-motion and neoplastic hero scripts, the Tailwind/PostCSS
config, the fractal pass-track background generators, the lesson-index
checkers, and the `exam-forge` skill.

The copies are intentional (each course site must build on its own for GitHub
Pages), but they drift silently. This folder makes the drift visible.

```bash
# siblings cloned next to web-atelier-udit (the usual ~/src layout)
scripts/shared-drift/check.sh

# siblings somewhere else, show a short diff for each drifted file
scripts/shared-drift/check.sh --diff ~/src

# CI-style: exit 1 if anything drifted or is missing
scripts/shared-drift/check.sh --strict ~/src
```

The check is read-only. It reports `DRIFT` or `MISSING` per copy and a summary.

## Editing the manifest

`manifest.tsv` has one row per copy: canonical path here, consumer repo, path
in that repo. Add a row when you copy a file into a sibling repo.

Leave a file out when a repo **forks it on purpose** (it carries repo-specific
paths or behaviour). `verify-publication-safety.mjs` and `kill-dev-ports.sh`
are left out for that reason: each course adapts them.

## Resolving drift

1. Decide which side is newer (`git log -1 -- <path>` in both repos).
2. If the copy is newer, port the change here first, then re-copy.
3. If this repo is newer, copy the file over in the sibling and commit there.
