#!/usr/bin/env python3
"""Convert thesis markdown to DOCX, optionally using a DOCX template."""

from __future__ import annotations

import argparse
import re
from pathlib import Path


def require_docx():
    try:
        from docx import Document  # type: ignore
    except ModuleNotFoundError as exc:
        raise SystemExit(
            "python-docx is required. Install with: py -m pip install python-docx"
        ) from exc
    return Document


def normalize_text(line: str) -> str:
    return line.strip().replace("\t", "    ")


def write_doc(markdown: str, output: Path, template_docx: Path | None) -> None:
    Document = require_docx()
    doc = Document(str(template_docx)) if template_docx else Document()

    for raw in markdown.splitlines():
        line = normalize_text(raw)
        if not line:
            doc.add_paragraph("")
            continue

        if line.startswith("### "):
            doc.add_heading(line[4:].strip(), level=3)
        elif line.startswith("## "):
            doc.add_heading(line[3:].strip(), level=2)
        elif line.startswith("# "):
            doc.add_heading(line[2:].strip(), level=1)
        elif line.startswith("- "):
            doc.add_paragraph(line[2:].strip(), style="List Bullet")
        elif re.match(r"^\d+\.\s+", line):
            content = re.sub(r"^\d+\.\s+", "", line).strip()
            doc.add_paragraph(content, style="List Number")
        else:
            doc.add_paragraph(line)

    output.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(output))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--markdown", required=True, help="Input markdown path")
    parser.add_argument("--output", required=True, help="Output DOCX path")
    parser.add_argument(
        "--template-docx",
        default="",
        help="Optional DOCX template path. Recommended for school formatting.",
    )
    args = parser.parse_args()

    markdown_path = Path(args.markdown).resolve()
    output_path = Path(args.output).resolve()
    template_docx = Path(args.template_docx).resolve() if args.template_docx else None

    markdown = markdown_path.read_text(encoding="utf-8")
    write_doc(markdown, output_path, template_docx)
    print(f"[OK] Wrote DOCX: {output_path}")


if __name__ == "__main__":
    main()
