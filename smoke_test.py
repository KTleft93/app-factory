"""Execute generated browser code in a fresh, secret-free CI job."""
import argparse
import functools
import json
import os
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright


def smoke(dist: Path, report: Path = Path("verify-report.json")):
    report.unlink(missing_ok=True)
    if os.getenv("OPENAI_API_KEY"):
        raise RuntimeError("Do not run generated application code with the API key present.")
    names = json.loads((dist / "catalog.json").read_text())
    if not names:
        raise RuntimeError("No apps to test.")
    # A repository-scoped Pages URL, not domain root, catches hard-coded root URLs.
    class Handler(SimpleHTTPRequestHandler):
        def do_GET(self):
            if not self.path.startswith("/project-preview/"):
                self.send_error(404)
                return
            self.path = self.path[len("/project-preview"):]
            super().do_GET()
        def log_message(self, *args):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(dist)))
    worker = Thread(target=server.serve_forever, daemon=True)
    worker.start()
    origin = f"http://127.0.0.1:{server.server_port}"
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(
                executable_path=os.getenv("CHROMIUM_EXECUTABLE") or None,
                headless=True,
            )
            for name in names:
                print(f"Verifying {name}...", flush=True)
                context = browser.new_context(service_workers="block")
                page = context.new_page()
                errors = []
                prefix = f"/project-preview/{name}/"

                def guard(route):
                    parsed = urlsplit(route.request.url)
                    if (f"{parsed.scheme}://{parsed.netloc}" == origin
                            and parsed.path.startswith(prefix)):
                        route.continue_()
                    else:
                        errors.append("Blocked request: " + route.request.url[:300])
                        route.abort()

                context.route("**/*", guard)
                page.on("pageerror", lambda e: errors.append(str(e)))
                page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
                page.on("response", lambda r: errors.append(f"HTTP {r.status}: {r.url}") if r.status >= 400 else None)
                try:
                    response = page.goto(origin + prefix, wait_until="load", timeout=20000)
                    if not response or response.status != 200:
                        raise RuntimeError("Initial page failed to load.")
                    page.wait_for_selector('body[data-app-ready="true"]', timeout=15000)
                    page.wait_for_timeout(750)
                    if not page.locator("body").inner_text().strip():
                        errors.append("No visible application text.")
                    if errors:
                        raise RuntimeError("; ".join(errors))
                    print(f"PASS: {name} loaded, rendered and initialized.")
                except Exception as exc:
                    detail = {
                        "app": name,
                        "error": str(exc)[:4000],
                        "browser_errors": [str(error)[:1000] for error in errors[:20]],
                    }
                    report.write_text(json.dumps(detail, indent=2), encoding="utf-8")
                    print(f"FAIL: {name}; diagnostic written to {report}", flush=True)
                    raise
                finally:
                    context.close()
            browser.close()
    finally:
        server.shutdown()
        server.server_close()
        worker.join()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--dist", type=Path, default=Path("dist"))
    parser.add_argument("--report", type=Path, default=Path("verify-report.json"))
    args = parser.parse_args()
    smoke(args.dist.resolve(), args.report)
