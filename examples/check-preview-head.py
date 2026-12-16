"""Check sharing metadata in an HTML response read from stdin."""

import argparse
from html.parser import HTMLParser
import sys
from urllib.parse import urlsplit


REQUIRED = ("og:title", "og:type", "og:image", "og:url")
PAGE_REQUIRED = REQUIRED + ("og:description", "og:site_name", "twitter:card")
OG_IMAGE_PROPERTIES = {"og:image", "og:image:url", "og:image:secure_url"}
INERT_TAGS = {"template"}
TEXT_TAGS = {"title", "script", "style", "noframes", "noscript"}
HEAD_TAGS = {"html", "head", "base", "basefont", "bgsound", "link", "meta"} | INERT_TAGS | TEXT_TAGS


def valid_public_url(value):
    if any(character.isspace() for character in value):
        return False
    try:
        url = urlsplit(value)
        return url.scheme in {"http", "https"} and bool(url.hostname) and url.port != 0
    except ValueError:
        return False


class PreviewHead(HTMLParser):
    # These bodies may contain tag-like text inside an inert template.
    CDATA_CONTENT_ELEMENTS = (*TEXT_TAGS, "iframe", "noembed", "textarea", "xmp")

    def __init__(self):
        super().__init__()
        self.started = False
        self.in_head = False
        self.inert = []
        self.text_tag = None
        self.values = {}
        self.canonicals = []
        self.images = {"og:image": [], "twitter:image": []}
        self.has_site_name = False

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
            fields = {}
            for name, value in attrs:
                fields.setdefault(name, value)
            key = (fields.get("property") or "").strip().lower()
            name = (fields.get("name") or "").strip().lower()
            content = (fields.get("content") or "").strip()
            if "og:site_name" in (key, name):
                self.has_site_name = True
            if key in OG_IMAGE_PROPERTIES:
                self.images["og:image"].append(content)
            if "twitter:image" in (key, name):
                self.images["twitter:image"].append(content)
            if key == "og:image:url":
                key = "og:image"
            if key in PAGE_REQUIRED:
                self.values.setdefault(key, content)
            if name == "twitter:card":
                self.values.setdefault("twitter:card", content)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag):
        if tag == self.text_tag:
            self.text_tag = None
        elif self.text_tag:
            return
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
    parser.add_argument("--image-url", help="expected absolute URL for the Open Graph and Twitter images")
    parser.add_argument("--no-site-name", action="store_true", help="require the response head to omit og:site_name")
    args = parser.parse_args()
    if args.page_url is not None and not valid_public_url(args.page_url):
        parser.error("--page-url must be an absolute HTTP or HTTPS URL")
    if args.image_url is not None and not valid_public_url(args.image_url):
        parser.error("--image-url must be an absolute HTTP or HTTPS URL")

    head = PreviewHead()
    head.feed(sys.stdin.read())
    required = PAGE_REQUIRED if args.page_url is not None else REQUIRED
    if args.no_site_name:
        required = tuple(key for key in required if key != "og:site_name")
    missing = [key for key in required if not head.values.get(key)]
    problems = []
    if missing:
        problems.append("Missing in response head: " + ", ".join(missing))
    if args.no_site_name and head.has_site_name:
        problems.append("Unexpected og:site_name in the response head.")
    if args.page_url is not None:
        if len(head.canonicals) != 1:
            problems.append(f"Expected one canonical link in the response head, found {len(head.canonicals)}.")
        elif head.canonicals[0] != args.page_url:
            problems.append(f"Expected canonical URL {args.page_url}, found {head.canonicals[0]!r}.")
        og_url = head.values.get("og:url")
        if og_url and og_url != args.page_url:
            problems.append(f"Expected og:url {args.page_url}, found {og_url!r}.")
    if args.image_url is not None:
        for key, images in head.images.items():
            if not images:
                if key not in missing:
                    problems.append(f"Missing in response head: {key}")
                continue
            for image in images:
                if image != args.image_url:
                    problems.append(f"Expected {key} {args.image_url}, found {image!r}.")
    if problems:
        raise SystemExit("\n".join(problems))
    if args.image_url is not None:
        print("PASS: Open Graph and Twitter images match the expected URL.")
    elif args.page_url is not None:
        print("PASS: the canonical, Open Graph values and Twitter card match the page requirements.")
    else:
        print("PASS: all four Open Graph values are in the response head.")
