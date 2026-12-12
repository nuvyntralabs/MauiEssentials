#!/usr/bin/env python3
"""Add net10.0 beside net11.0 in multi-target lists. Keep net11.0.

Single-target <TargetFramework>net11.0</TargetFramework> is left unchanged.
Line endings are preserved.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

SKIP_DIRS = {".git", "bin", "obj", "artifacts", "node_modules", ".vs", "TestResults"}
SUFFIXES = {".csproj", ".fsproj", ".vbproj", ".props", ".targets", ".yml", ".yaml", ".md", ".txt", ".json"}

TFM = re.compile(r"^net11\.0(?:-[A-Za-z0-9.]+)?$")
TFMISH = re.compile(r"^(?:\$\([^)]+\)|net(?:8|9|10|11)\.0(?:-[A-Za-z0-9.]+)?)$")
LIST = re.compile(
    r"(`?net(?:8|9|10|11)\.0(?:-[A-Za-z0-9.]+)?`?"
    r"(?:\s*[,;]\s*`?(?:\$\([^)]+\)|net(?:8|9|10|11)\.0(?:-[A-Za-z0-9.]+)?)`?)+)"
)
TARGET_FRAMEWORKS = re.compile(
    r"(<TargetFrameworks\b[^>]*>)(.*?)(</TargetFrameworks>)",
    re.DOTALL,
)


def bare(token: str) -> str:
    return token.strip().strip("`")


def expand_parts(parts: list[str]) -> list[str] | None:
    cleaned = [bare(part) for part in parts]
    if len(cleaned) < 2 or not all(TFMISH.fullmatch(part) for part in cleaned):
        return None
    if not any(TFM.fullmatch(part) for part in cleaned):
        return None
    existing = set(cleaned)
    expanded: list[str] = []
    seen: set[str] = set()
    for part in cleaned:
        if TFM.fullmatch(part):
            twin = "net10.0" + part[len("net11.0") :]
            if twin not in existing and twin not in seen:
                expanded.append(twin)
                seen.add(twin)
        if part not in seen:
            expanded.append(part)
            seen.add(part)
    if expanded == cleaned:
        return None
    return expanded


def wrap(original_token: str, value: str) -> str:
    if original_token.strip().startswith("`"):
        return f"`{value}`"
    return value


def expand_list(text: str) -> str:
    def replace(match: re.Match[str]) -> str:
        raw = match.group(0)
        delimiter = ";" if raw.count(";") >= raw.count(",") and ";" in raw else ","
        pieces = [piece.strip() for piece in raw.split(delimiter)]
        expanded = expand_parts(pieces)
        if expanded is None:
            return raw
        backtick = pieces[0].strip().startswith("`")
        rendered = [f"`{part}`" if backtick else part for part in expanded]
        joiner = ";" if delimiter == ";" else (", " if ", " in raw else ",")
        return joiner.join(rendered)

    return LIST.sub(replace, text)


def expand_target_frameworks(text: str) -> str:
    def replace(match: re.Match[str]) -> str:
        inner = match.group(2)
        if ";" not in inner:
            return match.group(0)
        pieces = [piece.strip() for piece in inner.split(";")]
        expanded = expand_parts(pieces)
        if expanded is None:
            return match.group(0)
        return match.group(1) + ";".join(expanded) + match.group(3)

    return TARGET_FRAMEWORKS.sub(replace, text)


def add_sdk_10(text: str) -> str:
    if "10.0.x" in text or "11.0.x" not in text:
        return text
    lines = text.splitlines(keepends=True)
    rewritten: list[str] = []
    for line in lines:
        stripped = line.strip().strip('"').strip("'")
        newline = "\r\n" if line.endswith("\r\n") else "\n" if line.endswith("\n") else ""
        body = line[:-len(newline)] if newline else line
        if stripped == "11.0.x":
            indent = body[: len(body) - len(body.lstrip())]
            rewritten.append(f"{indent}10.0.x{newline}{body}{newline}")
            continue
        match = re.match(r'^(\s*)dotnet-version:\s*"11\.0\.x"\s*$', body)
        if match:
            indent = match.group(1)
            rewritten.append(
                f"{indent}dotnet-version: |{newline}{indent}  10.0.x{newline}{indent}  11.0.x{newline}"
            )
            continue
        match = re.match(r"^(\s*)dotnet-version:\s*11\.0\.x\s*$", body)
        if match:
            indent = match.group(1)
            rewritten.append(
                f"{indent}dotnet-version: |{newline}{indent}  10.0.x{newline}{indent}  11.0.x{newline}"
            )
            continue
        rewritten.append(line)
    return "".join(rewritten)


def add_pack_head(text: str) -> str:
    lines = text.splitlines(keepends=True)
    for index, line in enumerate(lines):
        body = line.rstrip("\r\n")
        if not re.search(r"frameworks:\s*net11\.0\s*$", body):
            continue
        window = "".join(lines[index : index + 5])
        if "pack: true" not in window:
            continue
        newline = "\r\n" if line.endswith("\r\n") else "\n" if line.endswith("\n") else ""
        lines[index] = body.replace("net11.0", "net10.0,net11.0", 1) + newline
    return "".join(lines)


def prose(text: str) -> str:
    text = text.replace(
        "`net8.0`, `net9.0`, and `net11.0`",
        "`net8.0`, `net9.0`, `net10.0`, and `net11.0`",
    )
    text = text.replace(
        "net8.0, net9.0, and net11.0",
        "net8.0, net9.0, net10.0, and net11.0",
    )
    text = text.replace(
        "tfm: [net8.0, net9.0, net11.0]",
        "tfm: [net8.0, net9.0, net10.0, net11.0]",
    )
    return text


def process(path: Path) -> bool:
    data = path.read_bytes()
    if b"\0" in data:
        return False
    text = data.decode("utf-8")
    updated = expand_target_frameworks(text)
    updated = expand_list(updated)
    updated = prose(updated)
    if path.suffix.lower() in {".yml", ".yaml"}:
        updated = add_pack_head(updated)
        updated = add_sdk_10(updated)
    if updated == text:
        return False
    path.write_bytes(updated.encode("utf-8"))
    return True


def main() -> int:
    roots = [Path(arg).resolve() for arg in sys.argv[1:]]
    for root in roots:
        for path in root.rglob("*"):
            if not path.is_file() or path.suffix.lower() not in SUFFIXES:
                continue
            if path.name == "CHANGELOG.md":
                continue
            if any(part in SKIP_DIRS for part in path.parts):
                continue
            if process(path):
                print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
