"""A tiny web app that needs one secret: DEMO_PASSWORD.

It shows that labctl delivered the secret without anyone seeing it: the page behind
basic authentication (user "demo") only opens with the right password, and the app
never prints the value. Standard library only.
"""

import base64
import hmac
import os
import socket
import sys
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PASSWORD = os.environ.get("DEMO_PASSWORD", "")
if not PASSWORD:
    sys.exit("DEMO_PASSWORD is not set: the secret was not delivered")

STARTED = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
PAGE = """<!doctype html>
<html><head><meta charset="utf-8"><title>labctl demo</title>
<style>body{{font-family:system-ui,sans-serif;max-width:40rem;margin:4rem auto;padding:0 1rem}}</style>
</head><body>
<h1>It works (v2)</h1>
<p>Deployed by labctl. The password you just typed reached this app as a secret
reference; no agent saw its value.</p>
<p>Container <code>{host}</code>, started {started}.</p>
</body></html>
"""


def authorised(header: str | None) -> bool:
    if not header or not header.startswith("Basic "):
        return False
    try:
        user, _, given = base64.b64decode(header[6:]).decode().partition(":")
    except ValueError:
        return False
    return hmac.compare_digest(user.encode(), b"demo") & hmac.compare_digest(
        given.encode(), PASSWORD.encode()
    )


class Handler(BaseHTTPRequestHandler):
    server_version = "labctl-demo"
    sys_version = ""

    def send(self, status: int, body: str, ctype: str = "text/plain; charset=utf-8", extra=()):
        data = body.encode()
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        for k, v in extra:
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/healthz":
            return self.send(200, "ok\n")
        if self.path != "/":
            return self.send(404, "not found\n")
        if not authorised(self.headers.get("Authorization")):
            return self.send(401, "sign in as demo\n", extra=[("WWW-Authenticate", 'Basic realm="labctl demo"')])
        page = PAGE.format(host=socket.gethostname(), started=STARTED)
        return self.send(200, page, "text/html; charset=utf-8")

    def log_message(self, fmt, *args):
        # Request lines only; headers (and so the password) are never logged.
        sys.stderr.write("%s %s\n" % (self.log_date_time_string(), fmt % args))


if __name__ == "__main__":
    print("demo app listening on :8080 (password set, value not shown)", flush=True)
    ThreadingHTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
