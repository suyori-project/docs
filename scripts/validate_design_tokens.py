#!/usr/bin/env python3
"""Validate Suyori design tokens against JSON Schema, WCAG contrast rules, and doc links."""

from __future__ import annotations

import copy
import json
import re
import sys
from pathlib import Path
from typing import Any

import jsonschema

ROOT = Path(__file__).resolve().parent.parent
SCHEMA_PATH = ROOT / "design" / "tokens.schema.json"
TOKENS_PATH = ROOT / "design" / "tokens.json"


def parse_hex_rgba(value: str) -> tuple[float, float, float, float]:
    raw = value.lstrip("#")
    r = int(raw[0:2], 16) / 255.0
    g = int(raw[2:4], 16) / 255.0
    b = int(raw[4:6], 16) / 255.0
    a = int(raw[6:8], 16) / 255.0 if len(raw) == 8 else 1.0
    return (r, g, b, a)


def composite_over(
    fg: tuple[float, float, float, float], bg: tuple[float, float, float]
) -> tuple[float, float, float]:
    fr, fg_c, fb, fa = fg
    br, bg_c, bb = bg
    return (
        fr * fa + br * (1.0 - fa),
        fg_c * fa + bg_c * (1.0 - fa),
        fb * fa + bb * (1.0 - fa),
    )


def relative_luminance(rgb: tuple[float, float, float]) -> float:
    def channel(c: float) -> float:
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    r, g, b = rgb
    return 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b)


def contrast_ratio(fg_hex: str, bg_hex: str, underlay_hex: str = "#09090B") -> float:
    under = parse_hex_rgba(underlay_hex)[:3]
    bg_rgb = composite_over(parse_hex_rgba(bg_hex), under)
    fg_rgb = composite_over(parse_hex_rgba(fg_hex), bg_rgb)
    l1 = relative_luminance(fg_rgb)
    l2 = relative_luminance(bg_rgb)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def resolve_dot_path(doc: dict[str, Any], path: str) -> Any:
    current: Any = doc
    for part in path.split("."):
        if not isinstance(current, dict) or part not in current:
            raise KeyError(path)
        current = current[part]
    return current


def check_contrast(tokens: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    colors = tokens["colors"]
    surfaces = [
        ("canvas.base", colors["canvas"]["base"]),
        ("canvas.subtle", colors["canvas"]["subtle"]),
        ("surface.elevated", colors["surface"]["elevated"]),
        ("surface.overlay", colors["surface"]["overlay"]),
    ]

    for text_key in ("primary", "secondary", "tertiary"):
        fg = colors["text"][text_key]
        for surface_name, bg in surfaces:
            ratio = contrast_ratio(fg, bg)
            if ratio < 4.5:
                errors.append(
                    f"text.{text_key} ({fg}) on {surface_name} ({bg}) has contrast {ratio:.2f}:1 (< 4.5:1)"
                )

    action = colors["action"]
    btn_ratio = contrast_ratio(action["primaryFg"], action["primaryBg"])
    if btn_ratio < 4.5:
        errors.append(
            f"action.primaryFg ({action['primaryFg']}) on action.primaryBg ({action['primaryBg']}) "
            f"has contrast {btn_ratio:.2f}:1 (< 4.5:1)"
        )

    brand = colors["brand"]
    brand_ratio = contrast_ratio(brand["accentFg"], brand["accent"])
    if brand_ratio < 4.5:
        errors.append(
            f"brand.accentFg ({brand['accentFg']}) on brand.accent ({brand['accent']}) "
            f"has contrast {brand_ratio:.2f}:1 (< 4.5:1)"
        )

    accent_canvas_ratio = contrast_ratio(brand["accent"], colors["canvas"]["base"])
    if accent_canvas_ratio < 4.5:
        errors.append(
            f"brand.accent ({brand['accent']}) on canvas.base has contrast {accent_canvas_ratio:.2f}:1 (< 4.5:1)"
        )

    for badge_name, badge in colors["badges"].items():
        for surface_name, underlay in (
            ("canvas.base", colors["canvas"]["base"]),
            ("surface.overlay", colors["surface"]["overlay"]),
        ):
            ratio = contrast_ratio(badge["fg"], badge["bg"], underlay_hex=underlay)
            if ratio < 4.5:
                errors.append(
                    f"badges.{badge_name} fg ({badge['fg']}) on bg ({badge['bg']}) over {surface_name} "
                    f"has contrast {ratio:.2f}:1 (< 4.5:1)"
                )

    return errors


def check_platform_mappings(tokens: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    mapping = tokens["platforms"]["android"]["material3Mapping"]
    for role, dot_path in mapping.items():
        try:
            value = resolve_dot_path(tokens, dot_path)
        except KeyError:
            errors.append(f"platforms.android.material3Mapping.{role} points to missing path `{dot_path}`")
            continue
        if not isinstance(value, str) or not value.startswith("#"):
            errors.append(
                f"platforms.android.material3Mapping.{role} (`{dot_path}`) must resolve to a hex color"
            )
    return errors


def check_negative_cases(validator: jsonschema.Draft202012Validator, tokens: dict[str, Any]) -> list[str]:
    errors: list[str] = []

    bad_hex = copy.deepcopy(tokens)
    bad_hex["colors"]["canvas"]["base"] = "obsidian"

    allow_emoji = copy.deepcopy(tokens)
    allow_emoji["icons"]["forbidUnicodeEmoji"] = False

    bordered_poster = copy.deepcopy(tokens)
    bordered_poster["media"]["poster"]["borderWidthPx"] = 1

    extra_top = copy.deepcopy(tokens)
    extra_top["unexpected"] = True

    cases = [
        ("invalid hex color rejected", bad_hex),
        ("forbidUnicodeEmoji=false rejected", allow_emoji),
        ("bordered poster rejected", bordered_poster),
        ("unexpected top-level key rejected", extra_top),
    ]
    for label, candidate in cases:
        if not list(validator.iter_errors(candidate)):
            errors.append(f"negative case unexpectedly passed: {label}")
        else:
            print(f"[negative ok] {label}")
    return errors


def check_markdown_links() -> list[str]:
    errors: list[str] = []
    link_re = re.compile(r"\[[^\]]+\]\(([^)#]+)(?:#[^)]+)?\)")
    for md_path in sorted(ROOT.rglob("*.md")):
        if ".git" in md_path.parts:
            continue
        text = md_path.read_text(encoding="utf-8")
        for match in link_re.finditer(text):
            target = match.group(1).strip()
            if not target or target.startswith(("http://", "https://", "mailto:")):
                continue
            resolved = (md_path.parent / target).resolve()
            if not resolved.exists():
                errors.append(
                    f"broken relative link in {md_path.relative_to(ROOT)}: `{target}`"
                )
    return errors


def main() -> int:
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    jsonschema.Draft202012Validator.check_schema(schema)
    print(f"[schema ok] {SCHEMA_PATH.relative_to(ROOT)}")

    tokens = json.loads(TOKENS_PATH.read_text(encoding="utf-8"))
    validator = jsonschema.Draft202012Validator(schema)
    schema_errors = sorted(validator.iter_errors(tokens), key=lambda err: list(err.path))
    if schema_errors:
        for err in schema_errors:
            loc = ".".join(str(part) for part in err.path) or "<root>"
            print(f"[FAIL] {loc}: {err.message}", file=sys.stderr)
        return 1
    print(f"[tokens ok] {TOKENS_PATH.relative_to(ROOT)} validates against schema")

    errors: list[str] = []
    errors.extend(check_contrast(tokens))
    if not errors:
        print("[contrast ok] all text, action, brand, and badge pairs satisfy >= 4.5:1 WCAG AA")

    mapping_errors = check_platform_mappings(tokens)
    errors.extend(mapping_errors)
    if not mapping_errors:
        print("[mappings ok] Android Material 3 token references resolved")

    errors.extend(check_negative_cases(validator, tokens))

    link_errors = check_markdown_links()
    errors.extend(link_errors)
    if not link_errors:
        print("[links ok] all relative markdown links resolve")

    if errors:
        for err in errors:
            print(f"[FAIL] {err}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
