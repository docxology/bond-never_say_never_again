# Manuscript — Never Say Never Again: REMOUNT

This directory holds the manuscript for the REMOUNT mission. Numbered prose
sections (`00_abstract.md` … `99_references.md`) are hydrated by
`scripts/z_generate_manuscript_variables.py`, which resolves every `{{TOKEN}}`
from `config.yaml` plus the live domain surface.

## Sections

| File | Contents |
|---|---|
| `00_abstract.md` | Abstract |
| `01_introduction.md` | Introduction |
| `02_methodology.md` | Methodology |
| `03_results.md` | Results |
| `04_conclusion.md` | Conclusion |
| `05_experimental_setup.md` | Experimental setup |
| `06_reproducibility.md` | Reproducibility |
| `07_scope_and_related_work.md` | Scope and related work |
| `99_references.md` | References |

Sidecars (not rendered):
- `SYNTAX.md` — citation and cross-reference syntax for Pandoc.
- `preamble.md` — LaTeX commands.
- `layer_contract.yaml` — the BOND suite layer contract for this package.
- `references.bib` — bibliography.
- `config.yaml.example` — richer copy-and-customize template.

Rule: computed metrics are injected as `{{TOKEN}}`s, never hand-authored in
prose. Rendering requires a local Pandoc pipeline; the strict token gate enforces
that no raw brace leaks into the PDF.

## Generated output and fixture roles

`output/manuscript/` (when present) is the generated render target: the
token-hydrated copies written by `scripts/z_generate_manuscript_variables.py`.
It is git-ignored, regenerable output and never a source copy — edit the
sections here, not there. This repository carries no `_template_resources/` or
other fixture manuscript tree.

## Render

Prerequisites: Python 3.11+ with `uv`; Pandoc 3.x and XeLaTeX for the PDF.

```bash
uv run python scripts/z_generate_manuscript_variables.py
```

Writes `output/data/manuscript_variables.json`, the token-resolved sections
to `output/manuscript/`, and the five figures to `output/figures/`. Build the
PDF from `output/manuscript/` with Pandoc: the sections link to the figures as
`../figures/<name>.png`, which resolves from `output/manuscript/` to
`output/figures/`. In the source tree those links point at generated output, so
they resolve only after the generator has run.
