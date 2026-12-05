"""Write an HTML bookmark folder from the page links in an OPML file."""

import argparse
import html
from pathlib import Path
import sys
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET


MAX_OPML_BYTES = 2 * 1024 * 1024


def is_web_url(url):
    try:
        parts = urlsplit(url)
        return (
            parts.scheme in {"http", "https"}
            and parts.hostname is not None
            and parts.username is None
            and not any(char.isspace() for char in url)
        )
    except ValueError:
        return False


def page_links(file):
    with file.open("rb") as source:
        raw = source.read(MAX_OPML_BYTES + 1)
    if len(raw) > MAX_OPML_BYTES:
        raise ValueError("Choose an OPML file at most 2 MiB in size.")
    document = raw.decode("utf-8-sig")
    if "<!DOCTYPE" in document.upper():
        raise ValueError("Choose an OPML export without a document type declaration.")
    root = ET.fromstring(document)
    body = root.find("body")
    if root.tag != "opml" or body is None:
        raise ValueError("Choose an OPML export with a body.")

    pages = {}
    for outline in body.iter("outline"):
        url = outline.get("htmlUrl", "").strip()
        if is_web_url(url):
            title = outline.get("text", "").strip() or outline.get("title", "").strip()
            pages.setdefault(url, title or url)
    if not pages:
        raise ValueError("This export has no HTTP or HTTPS page links in htmlUrl.")
    return pages


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("opml", type=Path, help="the OPML export to read")
    args = parser.parse_args()
    try:
        pages = page_links(args.opml)
    except (OSError, ValueError, ET.ParseError) as error:
        parser.exit(1, f"{error}\n")

    sys.stdout.reconfigure(encoding="utf-8")
    print('''<!DOCTYPE NETSCAPE-Bookmark-file-1>
<META HTTP-EQUIV="Content-Type" CONTENT="text/html; charset=UTF-8">
<META NAME="viewport" CONTENT="width=device-width, initial-scale=1">
<TITLE>Bookmarks</TITLE>
<H1>Bookmarks</H1>
<DL><p>
    <DT><H3>Game asset shortlist</H3>
    <DL><p>''')
    for url, title in pages.items():
        print(f'        <DT><A HREF="{html.escape(url)}">{html.escape(title)}</A>')
    print("    </DL><p>\n</DL><p>")


if __name__ == "__main__":
    main()
