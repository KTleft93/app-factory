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
from importlib.util import spec_from_file_location, module_from_spec

ROOT = Path(__file__).resolve().parent


def run_app_test(name, page, dist):
    """Load a trusted test from checkout, never generated source."""
    path = ROOT / "apps" / name / "tests" / "test_app.py"
    if not path.is_file():
        print(f"NOTICE: {name} has only generic startup coverage.")
        return
    spec = spec_from_file_location(f"test_{name}", path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    module.test_app(page, dist / name)


def format_page_error(error):
    """Keep exception text and the JavaScript stack, when Playwright supplies it."""
    message = str(error)
    stack = getattr(error, "stack", None)
    if stack and stack != message:
        return f"{message}\n{stack}" if message not in stack else str(stack)
    return message


def format_console_error(message):
    location = getattr(message, "location", {}) or {}
    url = location.get("url", "")
    line = location.get("lineNumber")
    column = location.get("columnNumber")
    # Playwright console locations are zero-based; convert to source line numbers.
    if url and isinstance(line, int) and isinstance(column, int):
        return f"{message.text} ({url}:{line + 1}:{column + 1})"
    return f"{message.text} ({url})" if url else message.text


def smoke(dist: Path, report: Path = Path("verify-report.json")):
    report.unlink(missing_ok=True)
    if os.getenv("OPENAI_API_KEY"):
        raise RuntimeError("Do not run generated application code with the API key present.")
    names = json.loads((dist / "catalog.json").read_text())
    from runtime import SLUG
    if not isinstance(names, list) or not names or any(not isinstance(n, str) or not SLUG.fullmatch(n) for n in names):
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
                js_errors = []
                prefix = f"/project-preview/{name}/"

                def record_error(message):
                    # Bound report size and suppress duplicate diagnostics.
                    message = str(message)[:4000]
                    if message not in errors and len(errors) < 20:
                        errors.append(message)

                def capture_page_error(error):
                    detail = format_page_error(error)[:4000]
                    if detail not in js_errors and len(js_errors) < 10:
                        js_errors.append(detail)
                    record_error(detail)
                    # Escape line breaks so generated text cannot be interpreted
                    # as a GitHub Actions workflow command on a separate line.
                    print("Browser runtime error: " + json.dumps(detail), flush=True)

                def capture_console(message):
                    if message.type == "error":
                        record_error(format_console_error(message))

                def capture_response(response):
                    if response.status >= 400:
                        record_error(f"HTTP {response.status}: {response.url}")

                def guard(route):
                    parsed = urlsplit(route.request.url)
                    if (f"{parsed.scheme}://{parsed.netloc}" == origin
                            and parsed.path.startswith(prefix)):
                        route.continue_()
                    else:
                        record_error("Blocked request: " + route.request.url[:300])
                        route.abort()

                context.route("**/*", guard)
                page.on("pageerror", capture_page_error)
                page.on("console", capture_console)
                page.on("response", capture_response)
                phase = "startup"
                try:
                    response = page.goto(origin + prefix, wait_until="load", timeout=20000)
                    if not response or response.status != 200:
                        raise RuntimeError("Initial page failed to load.")
                    # Catch synchronous startup exceptions immediately rather
                    # than waiting 15s for a ready flag that can never be set.
                    if js_errors:
                        raise RuntimeError("Startup JavaScript exception: " + js_errors[0])
                    page.wait_for_selector('body[data-app-ready="true"]', timeout=15000)
                    page.wait_for_timeout(750)
                    if not page.locator("body").inner_text().strip():
                        record_error("No visible application text.")
                    if errors:
                        raise RuntimeError("; ".join(errors))
                    print(f"PASS: {name} loaded, rendered and initialized.")
                    phase = "functional"
                    run_app_test(name, page, dist)
                    if errors:
                        raise RuntimeError("; ".join(errors))
                except Exception as exc:
                    detail = {
                        "app": name,
                        "phase": phase,
                        "error": str(exc)[:4000],
                        "primary_error": js_errors[0] if js_errors else (errors[0] if errors else str(exc)[:4000]),
                        "browser_errors": errors,
                        "javascript_exceptions": js_errors,
                    }
                    # Limit each record and serialize Unicode without escaping
                    # it into much larger sequences; cap the report as a whole.
                    detail["browser_errors"] = [e[:2000] for e in errors[:12]]
                    detail["javascript_exceptions"] = [e[:2000] for e in js_errors[:5]]
                    payload = json.dumps(detail, indent=2, ensure_ascii=False)
                    if len(payload.encode("utf-8")) > 100 * 1024:
                        detail["browser_errors"] = [e[:1000] for e in errors[:5]]
                        detail["javascript_exceptions"] = [e[:1000] for e in js_errors[:3]]
                        payload = json.dumps(detail, indent=2, ensure_ascii=False)
                    report.write_text(payload, encoding="utf-8")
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
