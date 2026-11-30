#!/usr/bin/env python3
"""Checks running web pages against METADATA.md.

    python3 scripts/metadata.py --profile public|unlisted|private --brand NAME URL [URL ...]

The first URL is a home page; --homes N makes it the first N (0 for none). Prints every problem and exits 1 if there is
any. Reads only what the server sends: no JavaScript runs. Standard library only.
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.request
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit

SEPARATOR = " · "
TITLE_MAX = 65
DESCRIPTION = (50, 160)
IMAGE_SIZE = ("1200", "630")
IMAGE_MAX_BYTES = 600_000
MANIFEST_FIELDS = ("id", "name", "short_name", "description", "lang", "start_url", "scope", "display", "background_color", "theme_color", "icons")


class Page(HTMLParser):
    def __init__(self, text: str) -> None:
        super().__init__(convert_charrefs=True)
        self.lang = ""
        self.titles: list[str] = []
        self.meta: dict[str, list[str]] = {}
        self.links: list[dict[str, str]] = []
        self.json_ld: list[str] = []
        self._svg = 0
        self._into: list[str] | None = None
        self.feed(text)

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = {k: v or "" for k, v in attrs}
        if tag == "html":
            self.lang = values.get("lang", "")
        elif tag == "svg":
            self._svg += 1
        elif tag == "title" and not self._svg:
            self.titles.append("")
            self._into = self.titles
        elif tag == "meta":
            key = values.get("name") or values.get("property")
            if key:
                self.meta.setdefault(key.lower(), []).append(values.get("content", ""))
        elif tag == "link":
            self.links.append(values)
        elif tag == "script" and values.get("type") == "application/ld+json":
            self.json_ld.append("")
            self._into = self.json_ld

    def handle_endtag(self, tag: str) -> None:
        if tag == "svg":
            self._svg = max(0, self._svg - 1)
        elif tag in ("title", "script"):
            self._into = None

    def handle_data(self, data: str) -> None:
        if self._into is not None:
            self._into[-1] += data

    def one(self, key: str) -> str:
        return (self.meta.get(key) or [""])[0].strip()

    def link(self, rel: str) -> str:
        return next((l.get("href", "") for l in self.links if rel in l.get("rel", "").lower().split()), "")


def check_title(title: str, brand: str, home: bool, private: bool) -> list[str]:
    found = []
    if not title:
        return ["no title"]
    if len(title) > TITLE_MAX:
        found.append(f"title has {len(title)} characters, {TITLE_MAX} at most: {title}")
    parts = title.split(SEPARATOR)
    if home and not private:
        if parts[0] != brand or len(parts) != 2:
            found.append(f"home title is not '{brand}{SEPARATOR}short line': {title}")
    elif title != brand or not private:
        if parts[-1] != brand or not 2 <= len(parts) <= 3:
            found.append(f"title is not 'Page{SEPARATOR}{brand}': {title}")
    if any(mark in title for mark in (" | ", " - ", " – ", " — ")):
        found.append(f"title uses a separator other than '{SEPARATOR}': {title}")
    return found


def check_page(page: Page, url: str, headers: dict[str, str], *, brand: str, profile: str, home: bool) -> list[str]:
    private = profile == "private"
    title = page.titles[0].strip() if page.titles else ""
    description = page.one("description")
    found = check_title(title, brand, home, private)
    if len(page.titles) > 1:
        found.append(f"{len(page.titles)} titles in the page")
    if not page.lang:
        found.append("no <html lang>")
    elif page.lang == "pt":
        found.append("<html lang> is 'pt', not 'pt-BR'")
    if not DESCRIPTION[0] <= len(description) <= DESCRIPTION[1]:
        found.append(f"description has {len(description)} characters, not {DESCRIPTION[0]} to {DESCRIPTION[1]}")
    for key in ("theme-color", "color-scheme"):
        if not page.one(key):
            found.append(f"no {key}")
    for key in ("application-name", "apple-mobile-web-app-title"):
        if page.one(key) != brand:
            found.append(f"{key} is '{page.one(key)}', not '{brand}'")
    for rel in ("icon", "apple-touch-icon", "manifest"):
        if not page.link(rel):
            found.append(f"no {rel} link")

    robots = f"{page.one('robots')},{headers.get('x-robots-tag', '')}".lower()
    if profile == "public" and "noindex" in robots:
        found.append("a public page has noindex")
    if profile != "public" and not ("noindex" in robots and "nofollow" in robots):
        found.append("no 'noindex, nofollow'")
    if profile != "public" and "noindex" not in headers.get("x-robots-tag", "").lower():
        found.append("no X-Robots-Tag: noindex, nofollow header")

    if private:
        if page.one("og:title") or page.one("og:image"):
            found.append("a private page has a link preview")
        return found

    canonical = page.link("canonical")
    if not canonical.startswith("https://") or urlsplit(canonical).query:
        found.append(f"canonical is not a clean https address: '{canonical}'")
    elif (urlsplit(canonical).path or "/") != (urlsplit(url).path or "/"):
        found.append(f"canonical points to another page: {canonical}")
    for key, value in (("og:type", None), ("og:locale", None), ("og:site_name", brand), ("og:title", title), ("og:description", description), ("og:url", canonical), ("twitter:card", "summary_large_image")):
        got = page.one(key)
        same = got.rstrip("/") == value.rstrip("/") if key == "og:url" and value else got == value
        if not got or (value is not None and not same):
            found.append(f"{key} is '{got}'" + (f", not '{value}'" if value else ""))
    if not page.one("og:image").startswith("https://"):
        found.append(f"og:image is not an https address: '{page.one('og:image')}'")
    if (page.one("og:image:width"), page.one("og:image:height")) != IMAGE_SIZE:
        found.append("og:image is not declared as 1200x630")
    if not page.one("og:image:alt"):
        found.append("no og:image:alt")
    if home:
        try:
            documents = [json.loads(text) for text in page.json_ld]
        except ValueError:
            documents = []
        if not documents:
            found.append("no valid JSON-LD on the home page")
    return found


def check_manifest(data: dict, brand: str, theme: str) -> list[str]:
    found = [f"manifest has no {field}" for field in MANIFEST_FIELDS if not data.get(field)]
    for field in ("name", "short_name"):
        if data.get(field) != brand:
            found.append(f"manifest {field} is '{data.get(field)}', not '{brand}'")
    if str(data.get("theme_color", "")).lower() != theme.lower():
        found.append(f"manifest theme_color is '{data.get('theme_color')}', the page's is '{theme}'")
    sizes = " ".join(icon.get("sizes", "") for icon in data.get("icons") or [])
    found += [f"manifest has no {size} icon" for size in ("192x192", "512x512") if size not in sizes]
    return found


def get(url: str) -> tuple[int, dict[str, str], bytes]:
    request = urllib.request.Request(url, headers={"User-Agent": "metadata-check"})
    try:
        with urllib.request.urlopen(request, timeout=20) as answer:
            return answer.status, {k.lower(): v for k, v in answer.headers.items()}, answer.read(5_000_000)
    except urllib.error.HTTPError as error:
        return error.code, {k.lower(): v for k, v in error.headers.items()}, b""


def check_site(page: Page, url: str, *, brand: str, profile: str) -> list[str]:
    found = []
    if page.link("manifest"):
        status, _, body = get(urljoin(url, page.link("manifest")))
        try:
            data = json.loads(body) if status == 200 else None
        except ValueError:
            data = None
        found += check_manifest(data, brand, page.one("theme-color")) if isinstance(data, dict) else [f"manifest answers {status} or is not JSON"]
    image = page.one("og:image")
    if profile != "private" and image.startswith("https://"):
        parts = urlsplit(image)
        status, headers, body = get(urljoin(url, f"{parts.path}?{parts.query}" if parts.query else parts.path))
        kind = headers.get("content-type", "").split(";")[0]
        if status != 200 or kind not in ("image/png", "image/jpeg") or len(body) > IMAGE_MAX_BYTES:
            found.append(f"share image answers {status}, {kind}, {len(body)} bytes")
    if profile == "public":
        for path, word in (("/robots.txt", b"Sitemap:"), ("/sitemap.xml", b"<urlset")):
            status, _, body = get(urljoin(url, path))
            if status != 200 or word not in body:
                found.append(f"{path} answers {status} without '{word.decode()}'")
    return found


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--profile", choices=("public", "unlisted", "private"), required=True)
    parser.add_argument("--brand", required=True)
    parser.add_argument("--homes", type=int, default=1, help="how many of the first URLs are home pages (one per language)")
    parser.add_argument("urls", nargs="+")
    options = parser.parse_args()
    total, titles = 0, {}
    for index, url in enumerate(options.urls):
        try:
            status, headers, body = get(url)
            page = Page(body.decode("utf-8", "replace"))
            found = check_page(page, url, headers, brand=options.brand, profile=options.profile, home=index < options.homes)
            if status != 200:
                found.insert(0, f"answers {status}")
            if index == 0:
                found += check_site(page, url, brand=options.brand, profile=options.profile)
            title = page.titles[0].strip() if page.titles else ""
            if title and title in titles and options.profile != "private":
                found.append(f"same title as {titles[title]}")
            titles.setdefault(title, url)
        except (OSError, ValueError) as error:
            title, found = "", [f"could not be checked: {error}"]
        print(f"{'ok  ' if not found else 'FAIL'} {url}  {title}")
        for problem in found:
            print(f"     - {problem}")
        total += len(found)
    print(f"{len(options.urls)} pages, {total} problems")
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
