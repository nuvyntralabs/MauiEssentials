#!/usr/bin/env python3
"""Add net11.0 beside net10.0 for multi-target projects.

A single <TargetFramework>net10.0</TargetFramework> becomes net11.0.
A TargetFrameworks list keeps every net10.0 TFM and adds the net11.0 twin.
Workflow SDK 10.0.x stays, and 11.0.x is added. Line endings are preserved.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

SKIP_DIRS = {
    ".git",
    "bin",
    "obj",
    "artifacts",
    "node_modules",
    ".vs",
    "TestResults",
}
TEXT_SUFFIXES = {
    ".cs",
    ".csproj",
    ".fsproj",
    ".vbproj",
    ".props",
    ".targets",
    ".yml",
    ".yaml",
    ".md",
    ".json",
    ".txt",
    ".sh",
    ".ps1",
    ".sln",
    ".slnx",
    ".xml",
    ".plist",
}


NET10 = re.compile(r"^net10\.0(?:-[A-Za-z0-9.]+)?$")
SINGLE = re.compile(
    r"(<TargetFramework\b[^>]*>)(\s*)(net10\.0(?:-[A-Za-z0-9.]+)?)(\s*)(</TargetFramework>)"
)


def add_net11_list(inner: str) -> str:
    if ";" not in inner:
        return inner
    parts = [part.strip() for part in inner.split(";")]
    existing = set(parts)
    expanded: list[str] = []
    for part in parts:
        expanded.append(part)
        if NET10.fullmatch(part):
            twin = "net11.0" + part[len("net10.0") :]
            if twin not in existing:
                expanded.append(twin)
                existing.add(twin)
    return ";".join(expanded)


def retarget_text(text: str, suffix: str) -> str:
    def frameworks(match: re.Match[str]) -> str:
        return match.group(1) + add_net11_list(match.group(2)) + match.group(3)

    updated = re.sub(
        r"(<TargetFrameworks\b[^>]*>)(.*?)(</TargetFrameworks>)",
        frameworks,
        text,
        flags=re.DOTALL,
    )
    def single(match: re.Match[str]) -> str:
        twin = "net11.0" + match.group(3)[len("net10.0") :]
        return f"{match.group(1)}{match.group(2)}{twin}{match.group(4)}{match.group(5)}"

    updated = SINGLE.sub(single, updated)
    if suffix in {".yml", ".yaml"} and "11.0.x" not in updated and "10.0.x" in updated:
        updated = updated.replace("10.0.x", "10.0.x\n            11.0.x", 1)
    return updated


def retarget(root: Path) -> list[str]:
    changed: list[str] = []
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        if path.name == "CHANGELOG.md":
            continue
        data = path.read_bytes()
        if b"\0" in data:
            continue
        text = data.decode("utf-8")
        updated = retarget_text(text, path.suffix.lower())
        if updated != text:
            path.write_bytes(updated.encode("utf-8"))
            changed.append(str(path))
    return changed


def main() -> int:
    roots = [Path(arg).resolve() for arg in sys.argv[1:]]
    if not roots:
        print("usage: retarget.py <directory>...", file=sys.stderr)
        return 2
    for root in roots:
        for path in retarget(root):
            print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
