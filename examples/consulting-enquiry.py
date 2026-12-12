#!/usr/bin/env python3
"""A local consulting enquiry fixture with a server-rendered form."""

import argparse
from html import escape
from http.server import BaseHTTPRequestHandler, HTTPServer
import re
from secrets import token_urlsafe
from urllib.parse import parse_qs, urlsplit


OFFERS = {
    "migration": "Desktop application migration assessment",
    "architecture": "Cross-platform architecture review",
    "workshop": "Team workshop",
    "talk": "Conference talk",
}
FIELDS = [
    ("email", "Reply email", "email", 254, True),
    ("budget", "Budget or range", "text", 80, False),
    ("timeline", "Timeline", "text", 120, False),
    ("brief", "What would you like help with?", "text", 500, True),
]


class Preview(BaseHTTPRequestHandler):
    def show(self, *, offer="", fields=None, reference=None, message="", status=200):
        fields = fields or {}
        links = "".join(
            f'<li><a href="/hire?offer={key}#enquiry">{title}</a></li>'
            for key, title in OFFERS.items()
        )
        body = f"<h1>Consulting enquiries</h1><p>Local fixture. Use example details.</p><ul>{links}</ul>"
        body += '<section id="enquiry"><h2>Enquiry</h2>'
        if message:
            body += f'<p role="status">{escape(message)}</p>'
        if self.server.paused:
            body += "<p>New enquiries are paused.</p>"
        elif status != 201:
            if reference is None:
                reference = token_urlsafe(18)
                self.server.references.add(reference)
            options = '<option value="">Choose a service</option>' + "".join(
                f'<option value="{key}"{" selected" if key == offer else ""}>{title}</option>'
                for key, title in OFFERS.items()
            )
            inputs = "".join(
                f'<label for="{name}">{label}{" (optional)" if not required else ""}</label>'
                f'<input id="{name}" name="{name}" type="{kind}" maxlength="{limit}" '
                f'value="{escape(fields.get(name, ""), quote=True)}"{" required" if required else ""}>'
                for name, label, kind, limit, required in FIELDS
            )
            body += (
                f'<form method="post" action="/hire#enquiry">'
                f'<input type="hidden" name="reference" value="{escape(reference, quote=True)}">'
                f'<label for="offer">Service</label><select id="offer" name="offer" required>{options}</select>'
                f'{inputs}<button type="submit">Submit example enquiry</button></form>'
            )
        body += "</section>"
        page = f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Consulting enquiry fixture</title><style>
*{{box-sizing:border-box}} body{{margin:0;background:#f5f7fb;color:#17233f;font:1rem/1.5 system-ui,sans-serif}}
main{{width:min(100% - 2rem,44rem);margin:2rem auto 3rem}} section{{background:white;border:1px solid #c6d0e0;border-radius:.75rem;padding:1.1rem}}
li a{{display:inline-flex;align-items:center;min-height:44px}} a{{color:#173b90}}
label{{display:block;font-weight:600;margin:.8rem 0 .25rem}} input,select,button{{font:inherit;min-height:44px}}
input,select{{display:block;width:100%;padding:.45rem;border:1px solid #72809c;border-radius:.25rem}}
button{{margin-top:1rem;padding:.5rem .8rem;border:0;border-radius:.25rem;background:#213f91;color:white}}
:focus-visible{{outline:3px solid #197163;outline-offset:3px}} p[role=status]{{padding:.65rem;background:#eaf3ff}}
</style><main>{body}</main></html>"""
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(page.encode("utf-8"))

    def do_GET(self):
        url = urlsplit(self.path)
        if url.path != "/hire":
            self.send_error(404)
            return
        chosen = parse_qs(url.query, keep_blank_values=True).get("offer", [])
        offer = chosen[0] if len(chosen) == 1 and chosen[0] in OFFERS else ""
        self.show(offer=offer)

    def do_POST(self):
        if urlsplit(self.path).path != "/hire":
            self.send_error(404)
            return
        if self.server.paused:
            self.show(status=409)
            return
        length = self.headers.get("Content-Length", "")
        if not length.isdecimal() or len(length) > 4 or int(length) > 8_192:
            self.send_error(400)
            return
        values = parse_qs(self.rfile.read(int(length)).decode("utf-8", errors="replace"), keep_blank_values=True)
        if any(len(group) != 1 for group in values.values()):
            self.show(message="Choose one value for each field and try again.", status=422)
            return
        fields = {name: values.get(name, [""])[0].strip() for name, *_ in FIELDS}
        offer = values.get("offer", [""])[0]
        reference = values.get("reference", [""])[0]
        if reference not in self.server.references:
            self.show(offer=offer, fields=fields, message="This form expired. Review your answers and try again.", status=422)
            return
        if offer not in OFFERS or any(
            len(fields[name]) > limit or (required and not fields[name])
            for name, _, _, limit, required in FIELDS
        ) or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", fields["email"]):
            self.show(offer=offer, fields=fields, reference=reference,
                      message="Choose a service and give your reply email and a short brief.", status=422)
            return
        entry = (offer, fields)
        previous = self.server.receipts.setdefault(reference, entry)
        if previous != entry:
            self.show(offer=offer, fields=fields, message="This reference already has a receipt. Use the new form for changes.", status=409)
            return
        self.show(message=f"One local receipt for {OFFERS[offer]}.", status=201)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--paused", action="store_true", help="Keep offers readable and refuse new enquiries")
    options = parser.parse_args()
    with HTTPServer(("127.0.0.1", options.port), Preview) as server:
        server.paused = options.paused
        server.references = set()
        server.receipts = {}
        print(f"Open http://127.0.0.1:{server.server_port}/hire", flush=True)
        server.serve_forever()


if __name__ == "__main__":
    main()
