#!/usr/bin/env python3
"""Validate article metadata, translation links and local Markdown links."""

from __future__ import annotations

import datetime as dt
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
ARTICLES = ROOT / "articles"
REQUIRED = {"id", "lang", "slug", "title", "description", "status", "created_at", "updated_at", "tags"}
OPTIONAL = {"published_at", "translation_of", "source_updated_at", "external_urls"}
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")
LINK = re.compile(r"(?<!!)\[[^\]]+\]\(([^)]+)\)|!\[[^\]]*\]\(([^)]+)\)")


def check_date(value: str) -> bool:
    try:
        return dt.date.fromisoformat(value).isoformat() == value
    except ValueError:
        return False


def parse_metadata(path: Path, errors: list[str]) -> tuple[dict[str, str], str]:
    body = path.read_text(encoding="utf-8")
    lines = body.splitlines()
    if not lines or lines[0] != "---":
        errors.append(f"{path.relative_to(ROOT)}: Front Matter ausente")
        return {}, body
    try:
        end = lines.index("---", 1)
    except ValueError:
        errors.append(f"{path.relative_to(ROOT)}: Front Matter sem fechamento")
        return {}, body
    data: dict[str, str] = {}
    for number, line in enumerate(lines[1:end], 2):
        match = re.fullmatch(r"([a-z_]+):\s*(.*)", line)
        if not match:
            errors.append(f"{path.relative_to(ROOT)}:{number}: campo inválido")
            continue
        key, value = match.groups()
        if key in data:
            errors.append(f"{path.relative_to(ROOT)}:{number}: campo duplicado: {key}")
        data[key] = value.strip().strip('"')
    return data, "\n".join(lines[end + 1 :])


def check_article(path: Path, errors: list[str]) -> dict[str, str]:
    label = str(path.relative_to(ROOT))
    data, body = parse_metadata(path, errors)
    if not data:
        return {}
    for key in sorted(REQUIRED - data.keys()):
        errors.append(f"{label}: falta {key}")
    for key in sorted(data.keys() - REQUIRED - OPTIONAL):
        errors.append(f"{label}: campo desconhecido: {key}")
    if len(path.relative_to(ARTICLES).parts) != 3:
        errors.append(f"{label}: caminho esperado: articles/<idioma>/<slug>/index.md")
    else:
        lang, slug, _ = path.relative_to(ARTICLES).parts
        if data.get("lang") != lang or lang not in {"pt-BR", "en"}:
            errors.append(f"{label}: idioma inválido ou diferente do diretório")
        if data.get("slug") != slug:
            errors.append(f"{label}: slug diferente do diretório")
    for key in ("id", "slug"):
        if key in data and not SLUG.fullmatch(data[key]):
            errors.append(f"{label}: {key} deve usar minúsculas, números e hífens")
    if data.get("status") not in {"draft", "review", "approved", "published"}:
        errors.append(f"{label}: status inválido")
    for key in ("created_at", "updated_at", "published_at", "source_updated_at"):
        if key in data and not check_date(data[key]):
            errors.append(f"{label}: {key} deve ser uma data YYYY-MM-DD válida")
    if all(key in data and check_date(data[key]) for key in ("created_at", "updated_at")):
        if data["updated_at"] < data["created_at"]:
            errors.append(f"{label}: updated_at anterior a created_at")
    if data.get("status") == "published" and "published_at" not in data:
        errors.append(f"{label}: published_at obrigatório para published")
    if ("translation_of" in data) != ("source_updated_at" in data):
        errors.append(f"{label}: translation_of e source_updated_at devem aparecer juntos")
    if "translation_of" in data and data["translation_of"] not in {"pt-BR", "en"} - {data.get("lang")}:
        errors.append(f"{label}: translation_of inválido")
    for key in ("tags", "external_urls"):
        if key in data:
            value = data[key]
            if not (value.startswith("[") and value.endswith("]")):
                errors.append(f"{label}: {key} deve ser lista em colchetes")
            elif key == "tags" and not value[1:-1].strip():
                errors.append(f"{label}: tags não pode estar vazia")
            elif key == "external_urls":
                for url in value[1:-1].split(","):
                    if url.strip() and urlsplit(url.strip()).scheme not in {"http", "https"}:
                        errors.append(f"{label}: URL externa inválida: {url.strip()}")
    headings = re.findall(r"^# (.+)$", body, re.MULTILINE)
    if len(headings) != 1 or headings[0] != data.get("title"):
        errors.append(f"{label}: use um único H1 igual a title")
    for match in LINK.finditer(body):
        target = (match.group(1) or match.group(2)).split()[0].strip("<>")
        parsed = urlsplit(target)
        if parsed.scheme or target.startswith(("#", "//", "mailto:")):
            continue
        local = (path.parent / unquote(parsed.path)).resolve()
        if not local.is_relative_to(ROOT) or not local.exists():
            errors.append(f"{label}: link interno inexistente: {target}")
    return data


def main() -> int:
    errors: list[str] = []
    warnings: list[str] = []
    seen: dict[tuple[str, str], tuple[Path, dict[str, str]]] = {}
    paths = sorted(ARTICLES.rglob("index.md"))
    for path in paths:
        data = check_article(path, errors)
        if not data or "id" not in data or "lang" not in data:
            continue
        key = data["id"], data["lang"]
        if key in seen:
            errors.append(f"{path.relative_to(ROOT)}: id e idioma duplicados")
        seen[key] = path, data
    for (article_id, lang), (path, data) in seen.items():
        source_lang = data.get("translation_of")
        if not source_lang:
            continue
        source = seen.get((article_id, source_lang))
        if not source:
            errors.append(f"{path.relative_to(ROOT)}: origem da tradução ausente")
        elif source[1].get("translation_of"):
            errors.append(f"{path.relative_to(ROOT)}: origem também é tradução")
        elif data.get("source_updated_at") != source[1].get("updated_at"):
            warnings.append(f"{path.relative_to(ROOT)}: tradução precisa ser conferida com a origem")
    for warning in warnings:
        print(f"AVISO: {warning}")
    for error in errors:
        print(f"ERRO: {error}")
    print(f"{len(paths)} artigo(s), {len(errors)} erro(s), {len(warnings)} aviso(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
