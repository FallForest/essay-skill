#!/usr/bin/env python3
"""One-command pipeline: repository -> evidence -> thesis markdown -> thesis DOCX."""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path


def run_step(cmd: list[str]) -> None:
    print("[RUN]", " ".join(cmd))
    subprocess.run(cmd, check=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", required=True, help="Repository path")
    parser.add_argument("--meta", required=True, help="Thesis metadata JSON path")
    parser.add_argument(
        "--template",
        default="",
        help="Optional .doc/.docx thesis template path",
    )
    parser.add_argument(
        "--outdir",
        default="thesis-output",
        help="Output directory for generated artifacts",
    )
    args = parser.parse_args()

    skill_scripts = Path(__file__).resolve().parent
    repo = Path(args.repo).resolve()
    meta = Path(args.meta).resolve()
    outdir = Path(args.outdir).resolve()
    outdir.mkdir(parents=True, exist_ok=True)

    evidence_json = outdir / "repo-evidence.json"
    thesis_md = outdir / "thesis-draft.md"
    thesis_docx = outdir / "thesis-draft.docx"
    normalized_template = outdir / "template.normalized.docx"

    run_step(
        [
            sys.executable,
            str(skill_scripts / "extract_repo_evidence.py"),
            "--repo",
            str(repo),
            "--output",
            str(evidence_json),
        ]
    )
    run_step(
        [
            sys.executable,
            str(skill_scripts / "build_thesis_markdown.py"),
            "--evidence",
            str(evidence_json),
            "--meta",
            str(meta),
            "--output",
            str(thesis_md),
        ]
    )

    template_docx = ""
    if args.template:
        run_step(
            [
                sys.executable,
                str(skill_scripts / "convert_template_to_docx.py"),
                "--input",
                str(Path(args.template).resolve()),
                "--output",
                str(normalized_template),
            ]
        )
        template_docx = str(normalized_template)

    md_to_docx_cmd = [
        sys.executable,
        str(skill_scripts / "markdown_to_docx.py"),
        "--markdown",
        str(thesis_md),
        "--output",
        str(thesis_docx),
    ]
    if template_docx:
        md_to_docx_cmd.extend(["--template-docx", template_docx])
    run_step(md_to_docx_cmd)

    print(f"[OK] Done. Thesis artifacts in: {outdir}")


if __name__ == "__main__":
    main()
