"""Loopback-only STEP ON preview. Run: python server.py --open --port 3000."""
import argparse
from html.parser import HTMLParser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
import json
from pathlib import Path
import re
import threading
from urllib.parse import unquote, urlsplit
import webbrowser

ROOT = Path(__file__).resolve().parent
PUBLIC_BASE = "https://hyoj4377.github.io/stepon-website/"
LOCAL_BASE = "/stepon-website/"
PUBLIC_FILES = {
    "index.html", "assets/favicon.svg", "assets/favicon.png",
    "assets/phone-consultation/phone.css", "assets/phone-consultation/phone.js",
    "assets/stepon-logo.png", "assets/seo/logo.webp",
    *{f"assets/images/{name}.{extension}"
      for name in ("main-study", "home-tutoring", "online-tutoring", "study-management", "parent-consulting")
      for extension in ("png", "webp")}
}
manifest = ROOT / "data/seo/generated.json"
if manifest.exists():
    PUBLIC_FILES.update(json.loads(manifest.read_text(encoding="utf-8"))["files"])


class LocalLinks(HTMLParser):
    """Change navigation/resource attributes only; preserve authored HTML and SEO."""
    def __init__(self, text):
        super().__init__(convert_charrefs=False)
        self.text = text
        self.offsets = [0]
        self.edits = []
        for match in re.finditer("\n", text):
            self.offsets.append(match.end())

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == "link":
            if not set(attributes.get("rel", "").lower().split()) & {"icon", "stylesheet", "apple-touch-icon"}:
                return
            key = "href"
        elif tag == "a":
            key = "href"
        elif tag in {"img", "script", "source"}:
            key = "src"
        else:
            return
        value = attributes.get(key, "")
        if not value.startswith(PUBLIC_BASE):
            return
        raw = self.get_starttag_text()
        pattern = re.compile(r"\b" + key + r"\s*=\s*([\"'])(.*?)\1", re.I | re.S)
        match = pattern.search(raw)
        if match and match.group(2).startswith(PUBLIC_BASE):
            line, column = self.getpos()
            start = self.offsets[line - 1] + column + match.start(2)
            self.edits.append((start, start + len(PUBLIC_BASE), LOCAL_BASE))

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)


def local_html(text):
    parser = LocalLinks(text)
    parser.feed(text)
    for start, end, value in reversed(parser.edits):
        text = text[:start] + value + text[end:]
    return text


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def translate_path(self, path):
        # Keep the public-file allowlist; never serve Git, drafts or configuration.
        clean = unquote(urlsplit(path).path)
        if any(part in {".", ".."} for part in clean.split("/")):
            return str(ROOT / "__not_public__")
        for name in sorted(PUBLIC_FILES, key=len, reverse=True):
            routes = {name}
            if name.endswith("/index.html"):
                routes.add(name.removesuffix("index.html"))
            if any(clean == "/" + route or clean.endswith("/" + route) for route in routes):
                return str(ROOT / name)
        if clean in {"/", "/stepon-website/", "/preview/3000/"}:
            return str(ROOT / "index.html")
        return str(ROOT / "__not_public__")

    def send_head(self):
        path = Path(self.translate_path(self.path))
        if path.is_file() and path.suffix == ".html":
            content = local_html(path.read_text(encoding="utf-8")).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(content)))
            self.end_headers()
            return BytesIO(content)
        return super().send_head()

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        super().end_headers()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=3000)
    parser.add_argument("--open", action="store_true", help="Open the local homepage in your default browser")
    args = parser.parse_args(argv)
    try:
        server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    except OSError as error:
        parser.exit(1, f"Cannot start local server: {error}\nTry another port: python server.py --open --port 3001\n")
    address = f"http://127.0.0.1:{server.server_port}/stepon-website/"
    print(f"STEP ON local preview: {address}\nPress Ctrl+C in this window to stop.", flush=True)
    if args.open:
        threading.Thread(target=webbrowser.open, args=(address,), daemon=True).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
