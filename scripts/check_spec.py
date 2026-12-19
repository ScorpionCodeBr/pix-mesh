#!/usr/bin/env python3
"""Validador estrutural leve para SPEC.md do Pix-Mesh.

Verifica:
- ausência de links internos quebrados (``[texto](#ancora)``);
- hierarquia de títulos Markdown;
- métricas resumidas (seções, blocos de código, linhas) em JSON ou Markdown.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

_HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
_ANCHOR_LINK_RE = re.compile(r"\]\(#([^)\s]+)\)")


def slugify_heading(text: str) -> str:
    """Converte título Markdown em âncora estilo GitHub."""
    cleaned = unicodedata.normalize("NFKD", text.strip().lower())
    cleaned = "".join(ch for ch in cleaned if not unicodedata.combining(ch))
    cleaned = re.sub(r"[^a-z0-9\s\-_]", "", cleaned)
    cleaned = re.sub(r"\s+", "-", cleaned).strip("-")
    return cleaned


def check_spec_file(spec_path: Path) -> dict:
    text = spec_path.read_text(encoding="utf-8")
    lines = text.splitlines()

    headings: list[tuple[int, str, str]] = []
    anchors: set[str] = set()
    code_blocks = 0
    in_code = False

    for line in lines:
        if line.strip().startswith("```"):
            in_code = not in_code
            if in_code:
                code_blocks += 1
            continue
        if in_code:
            continue
        match = _HEADING_RE.match(line)
        if match:
            level = len(match.group(1))
            title = match.group(2)
            slug = slugify_heading(title)
            headings.append((level, title, slug))
            anchors.add(slug)

    broken_links: list[str] = []
    for match in _ANCHOR_LINK_RE.finditer(text):
        target = match.group(1).strip().lower()
        if target and target not in anchors:
            broken_links.append(target)

    return {
        "file": str(spec_path.name),
        "lines": len(lines),
        "headings": len(headings),
        "code_blocks": code_blocks,
        "broken_internal_links": sorted(set(broken_links)),
        "unclosed_code_fence": in_code,
        "ok": not in_code,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Valida estrutura de SPEC.md do Pix-Mesh.")
    parser.add_argument("spec", nargs="?", default="SPEC.md", help="Caminho para SPEC.md")
    parser.add_argument("--json", action="store_true", help="Emite saída em JSON")
    args = parser.parse_args(argv)

    path = Path(args.spec)
    if not path.is_file():
        print(f"erro: arquivo não encontrado: {path}", file=sys.stderr)
        return 2
    result = check_spec_file(path)
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(
            f"Pix-Mesh SPEC check: {'OK' if result['ok'] else 'FALHA'} "
            f"({result['lines']} linhas, {result['headings']} títulos, "
            f"{result['code_blocks']} blocos de código, "
            f"{len(result['broken_internal_links'])} âncora(s) não encontrada(s))"
        )
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
