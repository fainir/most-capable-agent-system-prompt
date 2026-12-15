"""Check sharing metadata in an HTML response read from stdin."""

import argparse
from html.parser import HTMLParser
import sys
from urllib.parse import urlsplit


REQUIRED = ("og:title", "og:type", "og:image", "og:url")
PAGE_REQUIRED = REQUIRED + ("og:description", "og:site_name", "twitter:card")
INERT_TAGS = {"template", "noscript"}
TEXT_TAGS = {"title", "script", "style", "noframes"}
HEAD_TAGS = {"html", "base", "basefont", "bgsound", "link", "meta"} | INERT_TAGS | TEXT_TAGS


def valid_public_url(value):
    if any(character.isspace() for character in value):
        return False
    try:
        url = urlsplit(value)
        return url.scheme in {"http", "https"} and bool(url.hostname) and url.port != 0
    except ValueError:
        return False


class PreviewHead(HTMLParser):
    CDATA_CONTENT_ELEMENTS = ("script", "style", "title", "noframes")

    def __init__(self):
        super().__init__()
        self.started = False
        self.in_head = False
        self.inert = []
        self.text_tag = None
        self.values = {}
        self.canonicals = []

    def handle_starttag(self, tag, attrs):
        if not self.started and tag in {"head", "body"}:
            self.started = True
            self.in_head = tag == "head"
            return
        if not self.in_head or self.text_tag:
            return
        if tag in INERT_TAGS:
            self.inert.append(tag)
        if self.inert:
            return
        if tag not in HEAD_TAGS:
            self.in_head = False
        elif tag in TEXT_TAGS:
            self.text_tag = tag
        elif tag == "link":
            fields = {}
            for name, value in attrs:
                fields.setdefault(name, value)
            rel = (fields.get("rel") or "").lower().split()
            if "canonical" in rel:
                self.canonicals.append((fields.get("href") or "").strip())
        elif tag == "meta":
            fields = dict(attrs)
            key = (fields.get("property") or "").strip().lower()
            content = (fields.get("content") or "").strip()
            if key == "og:image:url":
                key = "og:image"
            if key in PAGE_REQUIRED:
                self.values.setdefault(key, content)
            if (fields.get("name") or "").strip().lower() == "twitter:card":
                self.values.setdefault("twitter:card", content)

    def handle_endtag(self, tag):
        if tag == self.text_tag:
            self.text_tag = None
        elif self.inert:
            if tag == self.inert[-1]:
                self.inert.pop()
        elif tag in {"head", "body", "html", "br"}:
            self.in_head = False

    def handle_data(self, data):
        if self.in_head and not self.inert and not self.text_tag and data.strip():
            self.in_head = False


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--page-url", help="expected absolute canonical URL from the sitemap")
    args = parser.parse_args()
    if args.page_url is not None and not valid_public_url(args.page_url):
        parser.error("--page-url must be an absolute HTTP or HTTPS URL")

    head = PreviewHead()
    head.feed(sys.stdin.read())
    required = PAGE_REQUIRED if args.page_url is not None else REQUIRED
    missing = [key for key in required if not head.values.get(key)]
    problems = []
    if missing:
        problems.append("Missing in response head: " + ", ".join(missing))
    if args.page_url is not None:
        if len(head.canonicals) != 1:
            problems.append(f"Expected one canonical link in the response head, found {len(head.canonicals)}.")
        elif head.canonicals[0] != args.page_url:
            problems.append(f"Expected canonical URL {args.page_url}, found {head.canonicals[0]!r}.")
        og_url = head.values.get("og:url")
        if og_url and og_url != args.page_url:
            problems.append(f"Expected og:url {args.page_url}, found {og_url!r}.")
    if problems:
        raise SystemExit("\n".join(problems))
    if args.page_url is not None:
        print("PASS: the canonical, Open Graph values and Twitter card match the page requirements.")
    else:
        print("PASS: all four Open Graph values are in the response head.")
