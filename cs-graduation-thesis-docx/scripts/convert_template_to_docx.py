#!/usr/bin/env python3
"""Convert .doc/.docx template into a normalized .docx file."""

from __future__ import annotations

import argparse
import shutil
import subprocess
from pathlib import Path


def convert_with_soffice(input_file: Path, output_dir: Path) -> Path:
    cmd = [
        "soffice",
        "--headless",
        "--convert-to",
        "docx",
        "--outdir",
        str(output_dir),
        str(input_file),
    ]
    subprocess.run(cmd, check=True)
    return output_dir / f"{input_file.stem}.docx"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, help="Input .doc or .docx template")
    parser.add_argument("--output", required=True, help="Output .docx path")
    args = parser.parse_args()

    src = Path(args.input).resolve()
    dst = Path(args.output).resolve()
    dst.parent.mkdir(parents=True, exist_ok=True)

    if src.suffix.lower() == ".docx":
        shutil.copy2(src, dst)
        print(f"[OK] Copied template DOCX: {dst}")
        return

    if src.suffix.lower() != ".doc":
        raise SystemExit("Only .doc/.docx template files are supported.")

    try:
        tmp_converted = convert_with_soffice(src, dst.parent)
    except FileNotFoundError as exc:
        raise SystemExit(
            "Cannot find 'soffice'. Install LibreOffice or provide a .docx template directly."
        ) from exc
    except subprocess.CalledProcessError as exc:
        raise SystemExit(f"LibreOffice conversion failed: {exc}") from exc

    shutil.move(str(tmp_converted), dst)
    print(f"[OK] Converted template to DOCX: {dst}")


if __name__ == "__main__":
    main()
