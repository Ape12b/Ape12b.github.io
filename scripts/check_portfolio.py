#!/usr/bin/env python3
"""Offline regression check for the public portfolio and print résumé.

No network calls, third-party dependencies, credentials, or writes.
Run with: python scripts/check_portfolio.py
"""
from __future__ import annotations

import argparse
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
import re

PAGES = ("index.html", "resume.html", "about.html")
REQUIRED_FILM_URLS = {
    "https://www.youtube.com/@KalpaView",
    "https://www.youtube.com/watch?v=Yllzo6jfpV8",
    "https://www.youtube.com/playlist?list=PLNo4X9ovPCWA",
    "https://www.youtube.com/playlist?list=PLNFo_cyM45VY",
    "https://www.youtube.com/@KalpaView/shorts",
}
CSS_URL = re.compile(r"url\(\s*['\"]?([^)'\"\s]+)['\"]?\s*\)", re.I)


class Page(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.ids: list[str] = []
        self.refs: list[tuple[str, str, int]] = []
        self.idrefs: list[tuple[str, str, int]] = []
        self.links: set[str] = set()
        self.errors: list[str] = []
        self.in_style = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = dict(attrs)
        line, _ = self.getpos()
        if a.get("id"):
            self.ids.append(a["id"])
        for attr in ("aria-controls", "aria-labelledby", "aria-describedby", "for"):
            if a.get(attr):
                self.idrefs.extend((attr, ref, line) for ref in a[attr].split())
        for attr in ("href", "src", "poster"):
            if a.get(attr):
                self.refs.append((attr, a[attr], line))
        if tag == "a" and a.get("href"):
            self.links.add(a["href"])
            if a.get("target") == "_blank" and not (
                {"noopener", "noreferrer"} & set((a.get("rel") or "").split())
            ):
                self.errors.append(f"line {line}: new-tab link lacks noopener/noreferrer")
        if tag == "img" and "alt" not in a:
            self.errors.append(f"line {line}: img missing alt attribute")
        if tag == "meta" and (a.get("http-equiv") or "").lower() == "refresh":
            match = re.search(r"\burl\s*=\s*(.+)$", a.get("content") or "", re.I)
            if match:
                self.refs.append(("redirect", match.group(1).strip(" '\""), line))
        if a.get("style"):
            self.refs.extend(("CSS url", x, line) for x in CSS_URL.findall(a["style"]))
        if tag == "style":
            self.in_style = True

    def handle_endtag(self, tag: str) -> None:
        if tag == "style":
            self.in_style = False

    def handle_data(self, data: str) -> None:
        if self.in_style:
            self.refs.extend(("CSS url", x, self.getpos()[0]) for x in CSS_URL.findall(data))


def inspect(root: Path) -> list[str]:
    root = root.resolve()
    errors: list[str] = []
    pages: dict[Path, Page] = {}

    def parse(path: Path) -> Page:
        if path not in pages:
            page = Page()
            page.feed(path.read_text(encoding="utf-8"))
            page.close()
            pages[path] = page
        return pages[path]

    def resolve_reference(path: Path, reference: str) -> tuple[Path, str] | None:
        url = urlsplit(reference)
        if url.scheme or url.netloc:
            return None  # External URLs require separate live/browser verification.
        candidate = (
            root / unquote(url.path.lstrip("/")) if url.path.startswith("/")
            else path.parent / unquote(url.path) if url.path else path
        ).resolve()
        if candidate.is_dir():
            candidate = candidate / "index.html"
        return candidate, unquote(url.fragment)

    for filename in PAGES:
        path = root / filename
        if not path.is_file():
            errors.append(f"{filename}: required page missing")
            continue
        page = parse(path)
        errors.extend(f"{filename}: {message}" for message in page.errors)
        for ident, count in Counter(page.ids).items():
            if count > 1:
                errors.append(f"{filename}: duplicate id {ident!r}")
        for attr, ident, line in page.idrefs:
            if ident not in page.ids:
                errors.append(f"{filename}:{line}: {attr} references absent id {ident!r}")
        for attr, reference, line in page.refs:
            if reference.startswith(("data:", "javascript:")):
                continue
            resolved = resolve_reference(path, reference)
            if resolved is None:
                continue
            target, fragment = resolved
            if not target.is_relative_to(root):
                errors.append(f"{filename}:{line}: {attr} escapes repository: {reference}")
            elif not target.is_file():
                errors.append(f"{filename}:{line}: missing local {attr}: {reference}")
            elif fragment and target.suffix.lower() in (".html", ".htm"):
                if fragment not in parse(target).ids:
                    errors.append(f"{filename}:{line}: unresolved fragment {reference}")
        if filename == "index.html":
            for required in sorted(REQUIRED_FILM_URLS - page.links):
                errors.append(f"{filename}: missing clickable Kalpa View link: {required}")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    errors = inspect(args.root)
    if errors:
        print("\n".join(errors))
        return 1
    print(f"PASS: {len(PAGES)} pages, local references, accessibility IDs and {len(REQUIRED_FILM_URLS)} film destinations.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
