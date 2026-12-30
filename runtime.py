"""Static application contract, path confinement, and deterministic checks."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import html
import json
import os
import re
import subprocess

SLUG = re.compile(r"[a-z0-9][a-z0-9-]{0,63}")
SOURCE = {".html", ".css", ".js", ".mjs", ".json", ".csv", ".txt", ".svg"}
INPUT = {".json", ".csv", ".txt", ".md"}
LIMIT = 256 * 1024
CSP = ("default-src 'none'; script-src 'self'; style-src 'self'; "
       "img-src 'self' data:; font-src 'self'; connect-src 'self'; "
       "object-src 'none'; base-uri 'none'; form-action 'none'; worker-src 'none'")


def safe_path(root: Path, name: str) -> Path:
    rel = Path(name)
    if rel.is_absolute() or any(p.startswith(".") for p in rel.parts):
        raise ValueError("Use non-hidden, relative paths without '..'.")
    target = (root / rel).resolve()
    if not target.is_relative_to(root.resolve()):
        raise ValueError("Path escapes application directory.")
    return target


def files(root: Path, allowed: set[str]) -> list[str]:
    return sorted(p.relative_to(root).as_posix() for p in root.rglob("*")
                  if p.is_file() and not p.is_symlink()
                  and p.resolve().is_relative_to(root.resolve())
                  and p.suffix.lower() in allowed
                  and not any(part.startswith(".") for part in p.relative_to(root).parts))


class HTMLCheck(HTMLParser):
    def __init__(self, root, page):
        super().__init__()
        self.root, self.page = root, page
        self.errors = []
        self.has_head = False

    def handle_starttag(self, tag, pairs):
        attrs = dict(pairs)
        if tag == "head":
            self.has_head = True
        if tag in {"base", "iframe", "object", "embed", "style"} or (
            tag == "script" and not attrs.get("src")
        ):
            self.errors.append(f"Unsupported tag or inline code: {tag}")
        if tag == "meta" and attrs.get("http-equiv", "").lower() in {"refresh", "content-security-policy"}:
            self.errors.append("Runtime owns CSP; meta refresh is not allowed.")
        if any(k == "style" or k.startswith("on") for k in attrs):
            self.errors.append("Use external CSS classes and JS event listeners.")
        refs = []
        if tag in {"script", "img", "audio", "video", "source"} and attrs.get("src"):
            refs.append(attrs["src"])
        if tag == "link" and attrs.get("href"):
            refs.append(attrs["href"])
        for raw in refs:
            if tag == "img" and raw.startswith("data:image/"):
                continue
            parsed = urlsplit(raw)
            if parsed.scheme or parsed.netloc or parsed.path.startswith("/"):
                self.errors.append(f"Use relative local asset paths: {raw}")
                continue
            target = (self.page.parent / unquote(parsed.path)).resolve()
            if not target.is_relative_to(self.root.resolve()) or not target.is_file():
                self.errors.append(f"Missing or out-of-app asset: {raw}")


def validate(root: Path) -> list[str]:
    errors = []
    if not (root / "index.html").is_file():
        errors.append("Create index.html at the application root.")
    for name in files(root, SOURCE):
        p = safe_path(root, name)
        try:
            text = p.read_text(encoding="utf-8")
            if len(text.encode()) > LIMIT:
                errors.append(f"{name}: exceeds 256 KiB")
            if p.suffix.lower() == ".html":
                checker = HTMLCheck(root, p)
                checker.feed(text)
                errors.extend(f"{name}: {e}" for e in checker.errors)
                if not checker.has_head:
                    errors.append(f"{name}: include a <head> element.")
            elif p.suffix.lower() == ".json":
                json.loads(text)
            elif p.suffix.lower() in {".js", ".mjs"}:
                # Parse only; generated JS is NOT executed in the secret-bearing job.
                result = subprocess.run(
                    ["node", "--input-type=module", "--check"], input=text,
                    capture_output=True, text=True, timeout=10,
                    env={"PATH": os.environ.get("PATH", "")}
                )
                if result.returncode:
                    errors.append(f"{name}: {result.stderr[-1600:]}")
        except (ValueError, OSError, subprocess.TimeoutExpired) as exc:
            errors.append(f"{name}: {exc}")
    return errors


def secure_html(root: Path):
    """Insert a browser-level policy. Not a complete isolation boundary."""
    meta = '<meta http-equiv="Content-Security-Policy" content="' + CSP + '">'
    for name in files(root, {".html"}):
        p = safe_path(root, name)
        text = p.read_text(encoding="utf-8")
        favicon = '<link rel="icon" href="data:,">'
        text, count = re.subn(r"(<head\b[^>]*>)", lambda m: m[0] + "\n" + meta + favicon,
                              text, count=1, flags=re.IGNORECASE)
        if not count:
            raise ValueError(f"{name}: missing head")
        p.write_text(text, encoding="utf-8")


def catalog(dist: Path, names: list[str]):
    links = "\n".join(f'<li><a href="./{name}/">{html.escape(name.replace("-", " ").title())}</a></li>'
                      for name in names)
    (dist / "index.html").write_text(
        '<!doctype html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        '<title>App Factory</title><link rel="stylesheet" href="./catalog.css"></head>'
        '<body><main><h1>App Factory</h1><ul>' + links + '</ul></main></body></html>',
        encoding="utf-8")
    (dist / "catalog.css").write_text(
        "body{font:16px system-ui;background:#f6f7f3;color:#202924;margin:0}"
        "main{max-width:700px;margin:60px auto;padding:24px}h1{font-size:34px}"
        "ul{padding:0;list-style:none}li{margin:12px 0}a{display:block;background:white;"
        "padding:20px;border:1px solid #d5dbd5;border-radius:10px;text-decoration:none;color:inherit}"
        "a:hover{border-color:#28715c}", encoding="utf-8")
    (dist / "catalog.json").write_text(json.dumps(names), encoding="utf-8")


def package(apps: Path, dist: Path, selected: str) -> list[str]:
    """Package all source-backed apps so deployment never removes other apps."""
    import shutil
    if not SLUG.fullmatch(selected):
        raise ValueError("Invalid application slug.")
    if not (apps / selected / "src" / "index.html").is_file():
        raise ValueError(f"{selected}: missing src/index.html. Create it first.")
    if dist.exists():
        shutil.rmtree(dist)
    dist.mkdir(parents=True)
    names = []
    for app in sorted(apps.iterdir()):
        src = app / "src"
        if not (src / "index.html").is_file():
            continue  # Ignore prompt-only application folders.
        if not SLUG.fullmatch(app.name) or app.is_symlink() or src.is_symlink():
            raise ValueError(f"Invalid app source: {app.name}")
        errors = validate(src)
        if errors:
            raise ValueError(f"{app.name}: " + "; ".join(errors))
        out = dist / app.name
        out.mkdir()
        for name in files(src, SOURCE):
            target = safe_path(out, name)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(safe_path(src, name), target)
        secure_html(out)
        names.append(app.name)
    catalog(dist, names)
    return names


if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    names = package(root / "apps", root / "dist", os.environ.get("APP_NAME", "budgeting"))
    print("Packaged:", ", ".join(names))
