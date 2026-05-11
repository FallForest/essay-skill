---
name: cs-graduation-thesis-docx
description: Generate a computer-science graduation thesis in Word format from an existing code repository, with a school template and evidence-driven chapter drafting. Use when the user has a real repo and needs a `.docx` thesis draft (Chinese undergraduate CS format), including repository evidence extraction, thesis markdown drafting, template conversion from `.doc` to `.docx`, and final DOCX assembly.
---

# CS Graduation Thesis DOCX

## Overview
Generate a graduation-thesis DOCX from a code repository with a repeatable pipeline.
Keep content grounded in repository facts, then format into Word using the provided thesis template.

## Quick Start
1. Prepare thesis metadata JSON from `references/thesis-metadata.example.json`.
2. Run one-command pipeline:

```bash
py scripts/generate_thesis_from_repo.py \
  --repo "C:/path/to/repo" \
  --meta "C:/path/to/thesis-metadata.json" \
  --template "C:/path/to/thesis-template.doc" \
  --outdir "C:/path/to/output"
```

3. Edit generated `thesis-draft.md` and re-run DOCX conversion:

```bash
py scripts/markdown_to_docx.py \
  --markdown "C:/path/to/output/thesis-draft.md" \
  --template-docx "C:/path/to/output/template.normalized.docx" \
  --output "C:/path/to/output/thesis-final.docx"
```

## Workflow

### 1. Extract repository evidence
Run `scripts/extract_repo_evidence.py` first when the repository is the primary information source.

Output includes:
- language distribution
- key directories
- framework signals
- README/docs excerpts

### 2. Build thesis markdown draft
Run `scripts/build_thesis_markdown.py` to generate an evidence-grounded chapter draft.

Always do these after initial generation:
- Replace placeholder sections (literature review, experiments, references).
- Expand module-level implementation details from real code paths.
- Add real charts/tables from experiments.

### 3. Normalize template format
If template is `.doc`, convert it to `.docx` with `scripts/convert_template_to_docx.py`.

If LibreOffice is unavailable and template is `.doc`, ask the user to provide a `.docx` template or install LibreOffice.

### 4. Generate final Word document
Run `scripts/markdown_to_docx.py` with the normalized template.
Use heading markdown (`#`, `##`, `###`) to control chapter levels.

## Editing Guidance For Codex
When using this skill in a real thesis task:

1. Read repository docs and architecture outputs first (especially `.code_readme/` if present).
2. Keep every claim traceable to code, config, logs, or experiment artifacts.
3. Avoid fabricating metrics or results; mark unknowns explicitly and ask for missing data.
4. Preserve school formatting by relying on template styles and final manual polish.
5. Use `references/thesis-polish-checklist.md` before delivery.

## Script Inventory
- `scripts/generate_thesis_from_repo.py`: End-to-end pipeline.
- `scripts/extract_repo_evidence.py`: Repository facts extraction.
- `scripts/build_thesis_markdown.py`: Draft markdown generation.
- `scripts/convert_template_to_docx.py`: `.doc`/`.docx` template normalization.
- `scripts/markdown_to_docx.py`: Markdown to DOCX conversion.

## Assets
- `assets/thesis-template.doc`: user-provided school template copied into this skill.
