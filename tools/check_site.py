#!/usr/bin/env python3
"""Check the generated site: links, metadata, schema, accessibility basics.

Run after tools/build_site.py. Exits non-zero on any failure so CI can gate.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

PUBLIC = Path(__file__).resolve().parents[1] / "public"
failures: list[str] = []
warnings: list[str] = []


def check(condition: bool, message: str) -> None:
    if not condition:
        failures.append(message)


def route_exists(href: str) -> bool:
    path = href.split("#")[0].split("?")[0]
    if path in ("", "/"):
        return (PUBLIC / "index.html").exists()
    target = PUBLIC / path.lstrip("/")
    return target.is_file() or (target / "index.html").is_file()


def main() -> int:
    pages = sorted(PUBLIC.rglob("index.html")) + [PUBLIC / "404.html"]
    check(len(pages) >= 25, f"expected at least 25 pages, found {len(pages)}")
    titles: dict[str, str] = {}
    descriptions: dict[str, str] = {}

    for page in pages:
        rel = str(page.relative_to(PUBLIC))
        html = page.read_text(encoding="utf-8")

        title = re.search(r"<title>([^<]+)</title>", html)
        check(bool(title), f"{rel}: missing <title>")
        if title:
            text = title.group(1)
            check(len(text) <= 70, f"{rel}: title too long ({len(text)} chars)")
            check(text not in titles, f"{rel}: duplicate title also on {titles.get(text)}")
            titles[text] = rel

        desc = re.search(r'<meta name="description" content="([^"]+)"', html)
        check(bool(desc), f"{rel}: missing meta description")
        if desc:
            text = desc.group(1)
            check(80 <= len(text) <= 175, f"{rel}: description length {len(text)} outside 80-175")
            check(text not in descriptions, f"{rel}: duplicate description also on {descriptions.get(text)}")
            descriptions[text] = rel

        check(html.count("<h1") == 1, f"{rel}: expected exactly one <h1>, found {html.count('<h1')}")
        check('<html lang="en">' in html, f"{rel}: missing lang")
        check('name="viewport"' in html, f"{rel}: missing viewport")
        check('property="og:title"' in html, f"{rel}: missing Open Graph title")
        check("manus" not in html.lower(), f"{rel}: stale Manus reference")
        check("lorem" not in html.lower(), f"{rel}: lorem ipsum present")
        check("[placeholder]" not in html.lower(), f"{rel}: placeholder text present")

        for block in re.findall(r'<script type="application/ld\+json">(.+?)</script>', html, re.S):
            try:
                json.loads(block)
            except json.JSONDecodeError as exc:
                failures.append(f"{rel}: invalid JSON-LD ({exc})")

        ids = re.findall(r'\sid="([^"]+)"', html)
        dupes = {i for i in ids if ids.count(i) > 1}
        check(not dupes, f"{rel}: duplicate ids {sorted(dupes)}")

        label_fors = set(re.findall(r'<label[^>]+for="([^"]+)"', html))
        for input_id in re.findall(r'<(?:input|select|textarea)[^>]+\sid="([^"]+)"', html):
            if input_id.endswith("-error"):
                continue
            check(input_id in label_fors, f"{rel}: input #{input_id} has no label")

        for href in re.findall(r'href="(/[^"]*)"', html):
            check(route_exists(href), f"{rel}: broken internal link {href}")
        for src in re.findall(r'src="(/assets/[^"?]+)', html):
            check((PUBLIC / src.lstrip("/")).is_file(), f"{rel}: missing asset {src}")

        words = len(re.sub(r"<[^>]+>", " ", html).split())
        if rel not in ("404.html",) and words < 350:
            warnings.append(f"{rel}: thin page ({words} words)")

    for asset in ("assets/css/site.css", "assets/js/app.mjs", "assets/js/calculators.mjs",
                  "assets/mark.svg", "assets/og.svg", "manifest.webmanifest",
                  "sw.js", "robots.txt", "_headers", "_redirects"):
        check((PUBLIC / asset).is_file(), f"missing {asset}")
    check(not (PUBLIC / "manus-routes.json").exists(), "manus-routes.json should not ship")

    css = (PUBLIC / "assets/css/site.css").read_text(encoding="utf-8")
    check(".faq-section" in css, "FAQ section unstyled")
    check("prefers-reduced-motion" in css, "reduced-motion support missing")
    check('data-theme="dark"' in css, "dark theme missing")

    js = (PUBLIC / "assets/js/app.mjs").read_text(encoding="utf-8")
    check("innerHTML" not in js, "app.mjs must not use innerHTML")

    for warning in warnings:
        print(f"WARN  {warning}")
    if failures:
        for failure in failures:
            print(f"FAIL  {failure}")
        print(f"\n{len(failures)} failure(s) across {len(pages)} pages.")
        return 1
    print(f"OK    {len(pages)} pages checked: links, metadata, schema, labels, assets.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
