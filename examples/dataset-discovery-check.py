#!/usr/bin/env python3
"""Check a generated dataset site's discovery files and preview metadata."""

import argparse
from datetime import datetime
from html.parser import HTMLParser
import json
from pathlib import Path
import sys
from urllib.parse import unquote, urlsplit
import xml.etree.ElementTree as ET


SITEMAP = "{http://www.sitemaps.org/schemas/sitemap/0.9}"


class Metadata(HTMLParser):
    def __init__(self):
        super().__init__()
        self.canonical = []
        self.attributes = {}
        self.scripts = []
        self.title = ""
        self.in_title = False
        self.json_ld = None

    def handle_starttag(self, tag, attributes):
        values = dict(attributes)
        if tag == "link" and "canonical" in (values.get("rel") or "").lower().split():
            self.canonical.append(values.get("href"))
        if tag == "meta":
            key = (values.get("name") or values.get("property") or "").lower()
            self.attributes.setdefault(key, []).append(values.get("content") or "")
        if tag == "title":
            self.in_title = True
        if tag == "script" and values.get("type") == "application/ld+json":
            self.json_ld = []

    def handle_endtag(self, tag):
        if tag == "script" and self.json_ld is not None:
            self.scripts.append("".join(self.json_ld))
            self.json_ld = None
        if tag == "title":
            self.in_title = False

    def handle_data(self, data):
        if self.in_title:
            self.title += data
        if self.json_ld is not None:
            self.json_ld.append(data)

    def noindex(self, key="robots"):
        excluded = {"noindex", "none"}
        return any(excluded.intersection(value.lower().replace(",", " ").split())
                   for value in self.attributes.get(key, []))


def html_metadata(root, route):
    parts = urlsplit(route)
    if not route.startswith("/") or parts.netloc or parts.path != route:
        raise ValueError(f"Expected a local HTML route: {route}")
    relative = unquote(parts.path).lstrip("/")
    file = (root / relative / "index.html" if route.endswith("/") else root / relative).resolve()
    if not file.is_relative_to(root):
        raise ValueError(f"HTML route escapes the build directory: {route}")
    parsed = Metadata()
    parsed.feed(file.read_text(encoding="utf-8"))
    return parsed


def nodes(value):
    if isinstance(value, list):
        for item in value:
            yield from nodes(item)
    elif isinstance(value, dict):
        yield value
        yield from nodes(value.get("@graph"))


def https_url(value):
    if not isinstance(value, str):
        return False
    try:
        parsed = urlsplit(value)
        port = parsed.port
    except ValueError:
        return False
    return parsed.scheme == "https" and bool(parsed.hostname) and parsed.username is None and port != 0


def has_type(item, name):
    kind = item.get("@type")
    return kind == name or (isinstance(kind, list) and name in kind)


def check_dataset(board):
    datasets = []
    for script in board.scripts:
        for item in nodes(json.loads(script)):
            if has_type(item, "Dataset"):
                datasets.append(item)
    for item in datasets:
        distributions = item.get("distribution")
        downloads = distributions if isinstance(distributions, list) else [distributions]
        required = ("name", "description", "url", "dateModified", "license", "publisher", "variableMeasured", "citation")
        if all(item.get(field) for field in required) and any(
            isinstance(download, dict) and has_type(download, "DataDownload")
            and https_url(download.get("contentUrl"))
            and download.get("encodingFormat") for download in downloads
        ):
            return []
    return ["Board needs Dataset JSON-LD with attribution and a typed HTTPS download."]


def release_errors(root, origin, routes, preview=False):
    errors = []
    pages = {}
    for route in routes:
        pages[route] = html_metadata(root, route)
        if preview:
            if not pages[route].noindex():
                errors.append(f"{route}: preview needs robots noindex.")
    if preview:
        return errors

    sitemap_url = origin + "/sitemap.xml"
    robots = (root / "robots.txt").read_text(encoding="utf-8")
    advertised = [line.partition(":")[2].strip() for line in robots.splitlines()
                  if line.partition(":")[0].strip().lower() == "sitemap"]
    if sitemap_url not in advertised:
        errors.append(f"robots.txt needs to advertise {sitemap_url}.")

    sitemap = ET.parse(root / "sitemap.xml").getroot()
    if sitemap.tag != SITEMAP + "urlset":
        errors.append("sitemap.xml needs a sitemap urlset.")
    urls = {}
    for entry in sitemap.findall(SITEMAP + "url"):
        location = entry.findtext(SITEMAP + "loc", "").strip()
        if not location.startswith(origin + "/") or location in urls:
            errors.append("Sitemap includes a duplicate URL or a URL outside the public origin.")
        urls[location] = entry.findtext(SITEMAP + "lastmod", "").strip()

    titles, descriptions = set(), set()
    for route, page in pages.items():
        expected = origin + route
        if page.canonical != [expected]:
            errors.append(f"{route}: expected one canonical URL, {expected}.")
        if page.noindex() or page.noindex("googlebot"):
            errors.append(f"{route}: production page has noindex.")
        title = page.title.strip()
        description = next(iter(page.attributes.get("description", [])), "").strip()
        if not title or not description or title in titles or description in descriptions:
            errors.append(f"{route}: supply a unique title and description.")
        titles.add(title)
        descriptions.add(description)
        if not any(page.attributes.get("og:image", [])):
            errors.append(f"{route}: supply a social preview image.")
        if expected not in urls:
            errors.append(f"{route}: missing from sitemap.")
        else:
            try:
                datetime.fromisoformat(urls[expected].replace("Z", "+00:00"))
            except ValueError:
                errors.append(f"{route}: sitemap needs a valid lastmod date.")

    if not (root / "llms.txt").read_text(encoding="utf-8").strip():
        errors.append("llms.txt needs a public discovery summary.")
    feed = ET.parse(root / "feed.xml").getroot()
    if feed.tag not in ("rss", "{http://www.w3.org/2005/Atom}feed"):
        errors.append("feed.xml needs an RSS or Atom root.")
    return errors + check_dataset(pages["/"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("build", type=Path)
    parser.add_argument("--origin", required=True, help="Production HTTPS origin")
    parser.add_argument("--page", action="append", default=[], help="Also check this built HTML route")
    parser.add_argument("--preview", action="store_true", help="Check noindex on the sampled HTML pages")
    options = parser.parse_args()
    origin = options.origin.rstrip("/")
    if not https_url(origin) or urlsplit(origin).path or urlsplit(origin).query or urlsplit(origin).fragment:
        parser.error("--origin must be an HTTPS origin such as https://data.example.test")
    routes = list(dict.fromkeys(["/", *options.page]))
    try:
        errors = release_errors(options.build.resolve(), origin, routes, options.preview)
    except (OSError, ValueError, ET.ParseError) as error:
        errors = [str(error)]
    for error in errors:
        print(error, file=sys.stderr)
    if not errors:
        print(f"Passed {'preview' if options.preview else 'release'} checks for {len(routes)} HTML route(s).")
    return bool(errors)


if __name__ == "__main__":
    raise SystemExit(main())
