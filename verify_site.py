"""Post-brand-rename integrity check for the webtools site.

Checks, for all HTML pages:
  - parses cleanly (html.parser), no stray unclosed tags from the rename
  - exactly one <h1>, a <title>, a meta description, a canonical link
  - no duplicate id attributes
  - every relative href/src on disk resolves
  - every JSON-LD block parses as JSON
  - every inline <script> parses as JavaScript (esprima)
Plus: brand consistency (new name present on every page, old name gone anywhere).
Run:  python3 verify_site.py
"""
from __future__ import annotations

import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

import esprima

ROOT = Path(__file__).resolve().parent
NEW = "KitLedger"
OLD = "ToolBench"
EXPECTED_PAGES = 16
# Pages that live in a subfolder: checked for structure and sitemap presence,
# but not for the main navigation or the flat page count.
SUBFOLDER_PAGES = ["secondmark/privacy.html", "korea-customs/privacy.html", "korea-customs/terms.html"]

# Every tool page must be reachable from the main navigation on every page.
TOOL_PAGES = [
    "youtube-rpm-calculator.html",
    "sponsor-rate-calculator.html",
    "freelance-margin-tax-calculator.html",
    "timezone-planner.html",
    "video-aspect-bitrate.html",
    "password-entropy-tool.html",
    "kpop-goods-customs-calculator.html",
    "kfood-menu-allergy-guide.html",
    "kbeauty-routine-ingredient-checker.html",
    "korea-entry-keta-earrival-checker.html",
    "vertical-shorts-safe-zone-checker.html",
]

failures: list[str] = []


def fail(msg: str) -> None:
    failures.append(msg)


class Page(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.ids: list[str] = []
        self.h1 = 0
        self.title = False
        self.desc = False
        self.canonical = False
        self.refs: list[str] = []
        self.scripts: list[str] = []
        self.jsonld: list[str] = []
        self._in_script = False
        self._script_attrs: dict[str, str] = {}
        self._buf: list[str] = []
        self._in_title = False
        self._stack: list[str] = []
        self.unsupported_tags: list[str] = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.append(a["id"])
        if tag == "h1":
            self.h1 += 1
        if tag == "title":
            self._in_title = True
            self.title = True
        if tag == "meta" and a.get("name") == "description":
            self.desc = True
        if tag == "link" and a.get("rel") == "canonical":
            self.canonical = True
        for key in ("href", "src"):
            v = a.get(key)
            if v and not re.match(r"^(https?:|mailto:|#|data:|//)", v):
                self.refs.append(v)
        if tag == "script":
            self._in_script = True
            self._script_attrs = a
            self._buf = []
        if tag not in {"meta", "link", "br", "hr", "img", "input", "source", "path", "use", "circle", "rect", "line", "polyline", "polygon", "stop", "area", "col", "embed", "param", "track", "wbr"}:
            self._stack.append(tag)

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        if tag == "script" and self._in_script:
            body = "".join(self._buf)
            if self._script_attrs.get("type") == "application/ld+json":
                self.jsonld.append(body)
            elif not self._script_attrs.get("src") and body.strip():
                self.scripts.append(body)
            self._in_script = False
        if self._stack and tag in self._stack:
            while self._stack and self._stack.pop() != tag:
                pass

    def handle_data(self, data):
        if self._in_script:
            self._buf.append(data)


def check_page(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    p = Page()
    p.feed(text)
    p.close()
    name = path.name

    if p.h1 != 1:
        fail(f"{name}: {p.h1} <h1> elements (expected 1)")
    if not p.title:
        fail(f"{name}: missing <title>")
    if not p.desc:
        fail(f"{name}: missing meta description")
    if not p.canonical:
        fail(f"{name}: missing canonical link")
    dupes = {i for i in p.ids if p.ids.count(i) > 1}
    if dupes:
        fail(f"{name}: duplicate ids {sorted(dupes)}")
    if p._stack:
        fail(f"{name}: unclosed tags {p._stack[:5]}")

    for ref in p.refs:
        clean = ref.split("#")[0].split("?")[0]
        # Root-relative links (/favicon.ico) resolve from the site root, not the page.
        target = (ROOT / clean.lstrip("/")) if clean.startswith("/") else (path.parent / clean)
        if not target.resolve().exists():
            fail(f"{name}: broken reference {ref}")

    if not re.search(r'<link[^>]+rel="icon"[^>]+href="/favicon\.ico"', text):
        fail(f"{name}: missing <link rel=\"icon\" href=\"/favicon.ico\">")
    if not re.search(r'<link[^>]+rel="icon"[^>]+href="/favicon\.svg"', text):
        fail(f"{name}: missing <link rel=\"icon\" href=\"/favicon.svg\">")

    for i, block in enumerate(p.jsonld, 1):
        try:
            json.loads(block)
        except Exception as e:  # noqa: BLE001
            fail(f"{name}: JSON-LD block {i} invalid: {e}")

    for i, src in enumerate(p.scripts, 1):
        try:
            esprima.parseScript(src)
        except Exception as e:  # noqa: BLE001
            # try module/ES2017+ fallback before declaring a failure
            try:
                esprima.parseModule(src)
            except Exception:
                fail(f"{name}: inline script {i} does not parse: {str(e)[:120]}")


def check_llms() -> None:
    """llms.txt: exists, follows the llms.txt shape (H1, blockquote summary, H2
    sections, markdown link lists), lists all 11 tools, and every internal URL in it
    resolves to a real file on disk."""
    llms = ROOT / "llms.txt"
    if not llms.is_file():
        fail("llms.txt: missing")
        return
    text = llms.read_text(encoding="utf-8")
    if not text.startswith("# "):
        fail("llms.txt: must start with an H1 title (# Title)")
    if not re.search(r"^>\s+\S", text, re.M):
        fail("llms.txt: missing blockquote summary (> ...)")
    if not re.search(r"^##\s+\S", text, re.M):
        fail("llms.txt: no ## sections")
    if NEW not in text:
        fail(f"llms.txt: missing brand {NEW}")
    if "2026-12-19" not in text:
        fail("llms.txt: missing verification date 2026-12-19")
    for tool in TOOL_PAGES:
        if f"https://kitledger-app.github.io/{tool}" not in text:
            fail(f"llms.txt: missing tool URL {tool}")
    urls = set(re.findall(r"https://kitledger-app\.github\.io/[^\s)#]*", text))
    if not urls:
        fail("llms.txt: no internal URLs found")
    for url in sorted(urls):
        rel = url.split("kitledger-app.github.io/", 1)[1].split("?")[0]
        if rel == "" or rel.endswith("/"):
            rel += "index.html"
        if not (ROOT / rel).exists():
            fail(f"llms.txt: broken internal URL {url}")


def check_robots() -> None:
    robots = (ROOT / "robots.txt").read_text(encoding="utf-8")
    if "Sitemap: https://kitledger-app.github.io/sitemap.xml" not in robots:
        fail("robots.txt: Sitemap not declared")
    # AI search crawlers must not be blocked (an explicit group or the * group allows them)
    blocks: dict[str, list[str]] = {}
    current: list[str] = []
    saw_rule = False
    for raw in robots.splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line or ":" not in line:
            continue
        key, value = [p.strip() for p in line.split(":", 1)]
        if key.lower() == "user-agent":
            if saw_rule:
                current = []
                saw_rule = False
            current.append(value)
            blocks.setdefault(value, [])
        elif key.lower() in {"allow", "disallow"} and current:
            saw_rule = True
            for agent in current:
                blocks[agent].append(f"{key}: {value}")
    for bot in ("OAI-SearchBot", "PerplexityBot", "Google-Extended"):
        if f"User-agent: {bot}" not in robots:
            fail(f"robots.txt: {bot} not explicitly allowed")
            continue
        rules = blocks.get(bot, [])
        if any(r.startswith("Disallow:") and r.split(":", 1)[1].strip() for r in rules):
            fail(f"robots.txt: {bot} is disallowed by a rule")
        if "Allow: /" not in rules:
            fail(f"robots.txt: {bot} has no Allow: / rule")
    if "Disallow: /\n" in robots or robots.strip().endswith("Disallow: /"):
        fail("robots.txt: site-wide Disallow: / found")


def site_pages() -> list[Path]:
    """Every page of the site. Search-engine verification files named google*.html are
    plain ownership tokens, not pages, and are excluded."""
    return sorted(p for p in ROOT.glob("*.html") if not p.name.startswith("google"))


def main() -> int:
    pages = site_pages()
    if len(pages) != EXPECTED_PAGES:
        fail(f"expected {EXPECTED_PAGES} HTML pages, found {len(pages)}")
    for page in pages:
        check_page(page)
        body = page.read_text(encoding="utf-8")
        if NEW not in body:
            fail(f"{page.name}: new brand {NEW} not found")
        nav = re.search(r'<nav class="nav".*?</nav>', body, re.S)
        if not nav:
            fail(f"{page.name}: no main navigation")
        else:
            for tool in TOOL_PAGES:
                if f'href="{tool}"' not in nav.group(0):
                    fail(f"{page.name}: navigation missing {tool}")

    # site-wide: old name fully gone, new name in every asset that had the old one
    for f in ROOT.rglob("*"):
        # README.md keeps one historical mention of the working title in its naming note
        if f.is_file() and f.suffix in {".html", ".js", ".css", ".txt", ".xml"}:
            t = f.read_text(encoding="utf-8", errors="ignore")
            if OLD.lower() in t.lower():
                fail(f"{f.relative_to(ROOT)}: still contains {OLD}")
    for rel in ("assets/site.js", "assets/style.css", "robots.txt", "README.md", "llms.txt"):
        if NEW not in (ROOT / rel).read_text(encoding="utf-8"):
            fail(f"{rel}: missing brand {NEW}")

    # AI search optimization files: llms.txt shape/links and robots.txt crawler access
    check_llms()
    check_robots()

    # subfolder pages: structure and JSON-LD only, no shared nav
    for rel in SUBFOLDER_PAGES:
        sub = ROOT / rel
        if not sub.exists():
            fail(f"{rel}: missing")
            continue
        check_page(sub)

    # sitemap covers every page, and lists nothing extra
    sitemap = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    for page in pages:
        if page.name == "index.html":
            continue
        if page.name not in sitemap:
            fail(f"sitemap.xml: {page.name} not listed")
    for rel in SUBFOLDER_PAGES:
        if rel not in sitemap:
            fail(f"sitemap.xml: {rel} not listed")
    expected_locs = EXPECTED_PAGES + len(SUBFOLDER_PAGES)
    if sitemap.count("<loc>") != expected_locs:
        fail(f"sitemap.xml: {sitemap.count('<loc>')} <loc> entries (expected {expected_locs})")

    if failures:
        print("FAIL")
        for f in failures:
            print("  -", f)
        return 1
    print(f"PASS — {len(pages)} pages checked: HTML structure, ids, links, JSON-LD, inline JS, brand consistency, sitemap, llms.txt, robots.txt.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
