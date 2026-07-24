"""Extraction helpers for prompt template variables.

Two placeholder syntaxes are recognised on each line:

  {{ name }}   double brace, common in Jinja style prompts
  {name}       single brace, common in str.format prompts

The double brace pattern is tested first and the single brace pattern uses a
negative lookaround so that ``{{ a }}`` yields one variable rather than two.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence

DOUBLE_BRACE = re.compile(r"\{\{\s*([A-Za-z_][A-Za-z0-9_]*)\s*\}\}")
SINGLE_BRACE = re.compile(r"(?<!\{)\{\s*([A-Za-z_][A-Za-z0-9_]*)\s*\}(?!\})")

PROMPT_SUFFIXES = (".md", ".txt", ".prompt")


@dataclass(frozen=True)
class Variable:
    """One placeholder occurrence inside a prompt file."""

    name: str
    path: str
    line: int
    syntax: str

    def as_dict(self) -> dict:
        return {
            "name": self.name,
            "path": self.path,
            "line": self.line,
            "syntax": self.syntax,
        }


def scan_text(text: str, path: str = "<text>") -> list[Variable]:
    """Return every placeholder found in ``text``, in file order."""

    found: list[Variable] = []
    for lineno, line in enumerate(text.splitlines(), start=1):
        for match in DOUBLE_BRACE.finditer(line):
            found.append(Variable(match.group(1), path, lineno, "double"))
        for match in SINGLE_BRACE.finditer(line):
            found.append(Variable(match.group(1), path, lineno, "single"))
    return found


def scan_file(path: str | Path) -> list[Variable]:
    target = Path(path)
    return scan_text(target.read_text(encoding="utf-8"), str(target))


def expand(paths: Sequence[str]) -> list[Path]:
    """Resolve arguments into files, walking directories recursively."""

    files: list[Path] = []
    for raw in paths:
        candidate = Path(raw)
        if candidate.is_dir():
            files.extend(
                sorted(p for p in candidate.rglob("*") if p.suffix in PROMPT_SUFFIXES)
            )
        else:
            files.append(candidate)
    return files


def scan_paths(paths: Sequence[str]) -> list[Variable]:
    collected: list[Variable] = []
    for file_path in expand(paths):
        collected.extend(scan_file(file_path))
    return collected


def read_declarations(path: str | Path | None) -> list[str]:
    """Read one declared variable name per line; ``#`` starts a comment."""

    if path is None:
        return []
    names: list[str] = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        names.append(stripped)
    return names


def summarize(variables: list[Variable], declared: Sequence[str]) -> dict:
    """Reduce occurrences to the used / unused / undeclared report rows."""

    used = sorted({v.name for v in variables})
    declared_sorted = sorted(set(declared))
    used_set = set(used)
    declared_set = set(declared_sorted)
    unused = [name for name in declared_sorted if name not in used_set]
    undeclared = [name for name in used if name not in declared_set] if declared_sorted else []
    return {
        "used": used,
        "declared": declared_sorted,
        "unused": unused,
        "undeclared": undeclared,
        "occurrences": len(variables),
    }
