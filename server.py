#!/usr/bin/env python3
"""Local static server for the self-contained VIA (BIOI edition) web app.

Usage:
    python server.py [port]          # default 8080, binds 127.0.0.1
    python server.py 8080 --no-proxy # disable online fallback for missing definitions

WebHID / WebUSB / WebSerial require a secure context: localhost is trusted by
Chromium-based browsers, so plain HTTP on 127.0.0.1 works for device pairing.
"""
import argparse
import mimetypes
import os
import posixpath
import sys
import urllib.parse
import urllib.request
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.abspath(__file__))
UPSTREAM = "https://bioi.io"

mimetypes.add_type("application/javascript", ".js")
mimetypes.add_type("application/wasm", ".wasm")
mimetypes.add_type("model/gltf-binary", ".glb")
mimetypes.add_type("font/ttf", ".ttf")
mimetypes.add_type("font/woff2", ".woff2")
mimetypes.add_type("application/manifest+json", ".webmanifest")

ONLINE_FALLBACK = True


class VIAHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=ROOT, **kwargs)

    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def do_GET(self):
        parsed = urllib.parse.urlsplit(self.path)
        path = urllib.parse.unquote(parsed.path)
        if path == "/":
            self.send_response(302)
            self.send_header("Location", "/via/")
            self.end_headers()
            return
        if path.startswith("/android-chrome-512x512.png"):
            path = "/via" + path
        if not path.startswith("/via/"):
            self.send_error(404, "Not Found")
            return
        rel = path[len("/via/"):].lstrip("/")
        if rel == "":
            rel = "index.html"
        rel = posixpath.normpath(rel).replace("\\", "/")
        if rel.startswith("..") or posixpath.isabs(rel):
            self.send_error(403, "Forbidden")
            return
        full = os.path.join(ROOT, rel)
        if not os.path.isfile(full):
            # SPA client-side route refresh
            if "." not in posixpath.basename(rel) and rel not in ("definitions", "assets"):
                self.path = "/index.html"
                return super().do_GET()
            # Optional online fallback for newly published keyboard definitions
            if ONLINE_FALLBACK and rel.startswith("definitions/") and rel.endswith(".json"):
                try:
                    url = f"{UPSTREAM}/via/{rel}"
                    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
                    with urllib.request.urlopen(req, timeout=15) as r:
                        data = r.read()
                    os.makedirs(os.path.dirname(full), exist_ok=True)
                    with open(full, "wb") as f:
                        f.write(data)
                    print(f"[fallback] cached {rel} ({len(data)} bytes)", flush=True)
                except Exception as e:
                    print(f"[fallback] failed {rel}: {e}", flush=True)
                    self.send_error(404, "Not Found")
                    return
                self.path = "/" + rel
                return super().do_GET()
            self.send_error(404, "Not Found")
            return
        self.path = "/" + rel
        return super().do_GET()

    def log_message(self, fmt, *args):
        sys.stderr.write("%s - %s\n" % (self.address_string(), fmt % args))


def main():
    global ONLINE_FALLBACK
    p = argparse.ArgumentParser()
    p.add_argument("port", nargs="?", type=int, default=8080)
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--no-proxy", action="store_true")
    args = p.parse_args()
    ONLINE_FALLBACK = not args.no_proxy
    srv = ThreadingHTTPServer((args.host, args.port), VIAHandler)
    print(f"VIA (BIOI edition) serving at http://{args.host}:{args.port}/via/", flush=True)
    print(f"Root: {ROOT}", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()


if __name__ == "__main__":
    main()
