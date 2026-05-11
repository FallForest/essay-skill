#!/usr/bin/env python3
"""Extract structured repository evidence for CS graduation thesis drafting."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


EXT_TO_LANG = {
    ".py": "Python",
    ".ts": "TypeScript",
    ".tsx": "TypeScript React",
    ".js": "JavaScript",
    ".jsx": "JavaScript React",
    ".java": "Java",
    ".go": "Go",
    ".rs": "Rust",
    ".cpp": "C++",
    ".c": "C",
    ".cs": "C#",
    ".vue": "Vue",
    ".kt": "Kotlin",
    ".swift": "Swift",
    ".php": "PHP",
}

TEXT_EXTS = {
    ".md",
    ".txt",
    ".json",
    ".yaml",
    ".yml",
    ".toml",
    ".xml",
    ".py",
    ".ts",
    ".tsx",
    ".js",
    ".jsx",
    ".java",
    ".go",
    ".rs",
    ".c",
    ".cpp",
    ".cs",
}

IGNORE_DIRS = {
    ".git",
    ".idea",
    ".vscode",
    "node_modules",
    "dist",
    "build",
    "target",
    ".next",
    ".nuxt",
    "__pycache__",
    ".venv",
    "venv",
}


@dataclass
class RepoEvidence:
    project_name: str
    root: str
    total_files: int
    source_files: int
    language_distribution: dict[str, int]
    key_directories: list[str]
    framework_signals: list[str]
    readme_excerpt: str
    docs_excerpt: str

    def to_dict(self) -> dict:
        return {
            "project_name": self.project_name,
            "root": self.root,
            "total_files": self.total_files,
            "source_files": self.source_files,
            "language_distribution": self.language_distribution,
            "key_directories": self.key_directories,
            "framework_signals": self.framework_signals,
            "readme_excerpt": self.readme_excerpt,
            "docs_excerpt": self.docs_excerpt,
        }


def iter_files(root: Path) -> Iterable[Path]:
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        if any(part in IGNORE_DIRS for part in path.parts):
            continue
        yield path


def read_excerpt(path: Path, max_chars: int = 2000) -> str:
    try:
        text = path.read_text(encoding="utf-8", errors="ignore").strip()
    except OSError:
        return ""
    return text[:max_chars]


def detect_frameworks(root: Path) -> list[str]:
    hits: list[str] = []
    package_json = root / "package.json"
    if package_json.exists():
        text = read_excerpt(package_json, 20_000).lower()
        if "react" in text:
            hits.append("React")
        if "vue" in text:
            hits.append("Vue")
        if "nestjs" in text:
            hits.append("NestJS")
        if "express" in text:
            hits.append("Express")
    pyproject = root / "pyproject.toml"
    if pyproject.exists():
        text = read_excerpt(pyproject, 20_000).lower()
        if "fastapi" in text:
            hits.append("FastAPI")
        if "django" in text:
            hits.append("Django")
        if "flask" in text:
            hits.append("Flask")
    requirements = root / "requirements.txt"
    if requirements.exists():
        text = read_excerpt(requirements, 20_000).lower()
        if "torch" in text:
            hits.append("PyTorch")
        if "tensorflow" in text:
            hits.append("TensorFlow")
    if (root / "pom.xml").exists():
        hits.append("Maven")
    if (root / "go.mod").exists():
        hits.append("Go Modules")
    if (root / "Cargo.toml").exists():
        hits.append("Cargo")
    return sorted(set(hits))


def collect(root: Path) -> RepoEvidence:
    files = list(iter_files(root))
    lang_counter: Counter[str] = Counter()
    source_files = 0

    for f in files:
        ext = f.suffix.lower()
        if ext in EXT_TO_LANG:
            source_files += 1
            lang_counter[EXT_TO_LANG[ext]] += 1

    top_dirs = []
    for p in root.iterdir():
        if p.is_dir() and p.name not in IGNORE_DIRS:
            top_dirs.append(p.name)
    top_dirs = sorted(top_dirs)[:20]

    readme = ""
    for candidate in ("README.md", "readme.md", "README.MD"):
        path = root / candidate
        if path.exists():
            readme = read_excerpt(path)
            break

    docs_excerpt = ""
    docs_dir = root / "docs"
    if docs_dir.exists():
        docs_texts = []
        for md in sorted(docs_dir.rglob("*.md"))[:5]:
            docs_texts.append(f"# {md.relative_to(root)}\n{read_excerpt(md, 600)}")
        docs_excerpt = "\n\n".join(docs_texts)[:3000]

    return RepoEvidence(
        project_name=root.name,
        root=str(root),
        total_files=len(files),
        source_files=source_files,
        language_distribution=dict(lang_counter.most_common()),
        key_directories=top_dirs,
        framework_signals=detect_frameworks(root),
        readme_excerpt=readme,
        docs_excerpt=docs_excerpt,
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", required=True, help="Path to repository root")
    parser.add_argument("--output", required=True, help="Output JSON file")
    args = parser.parse_args()

    root = Path(args.repo).resolve()
    output = Path(args.output).resolve()
    output.parent.mkdir(parents=True, exist_ok=True)

    evidence = collect(root)
    output.write_text(
        json.dumps(evidence.to_dict(), indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(f"[OK] Wrote evidence: {output}")


if __name__ == "__main__":
    main()
