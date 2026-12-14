"""Check the four Open Graph values in an HTML response read from stdin."""

from html.parser import HTMLParser
import sys


REQUIRED = ("og:title", "og:type", "og:image", "og:url")
INERT_TAGS = {"template", "noscript"}
TEXT_TAGS = {"title", "script", "style", "noframes"}
HEAD_TAGS = {"html", "base", "basefont", "bgsound", "link", "meta"} | INERT_TAGS | TEXT_TAGS


class PreviewHead(HTMLParser):
    CDATA_CONTENT_ELEMENTS = ("script", "style", "title", "noframes")

    def __init__(self):
        super().__init__()
        self.started = False
        self.in_head = False
        self.inert = []
        self.text_tag = None
        self.values = {}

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
        elif tag == "meta":
            fields = dict(attrs)
            key = (fields.get("property") or "").strip().lower()
            if key == "og:image:url":
                key = "og:image"
            if key in REQUIRED:
                self.values.setdefault(key, (fields.get("content") or "").strip())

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
    head = PreviewHead()
    head.feed(sys.stdin.read())
    missing = [key for key in REQUIRED if not head.values.get(key)]
    if missing:
        raise SystemExit("Missing in response head: " + ", ".join(missing))
    print("PASS: all four Open Graph values are in the response head.")
