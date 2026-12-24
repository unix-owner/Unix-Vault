#!/usr/bin/env python3
"""Build the Unix Vault static site into site/.

Usage (from the repository root):
    python site_src/build.py

Everything in site/ except assets/ is generated: the landing page, 20 docs pages,
the lesson plan, 10 module pages (100 lessons), the 404 page and catalog-data.js.
The script is deterministic and uses only the Python standard library.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

from layout import SITE, page, REPO  # noqa: E402
import landing  # noqa: E402
import docs  # noqa: E402
import learn  # noqa: E402


def regenerate_catalog():
    entries = []
    for line in (ROOT / "plugins.txt").read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        parts = [p.strip() for p in line.split("|")]
        if len(parts) != 5:
            raise SystemExit(f"plugins.txt line is not 5 fields: {line[:60]}")
        entries.append({
            "id": parts[0], "type": parts[1], "name": parts[2],
            "source": parts[3], "description": parts[4],
        })
    js = "/* Generated from plugins.txt - the %d-entry Unix Vault master catalog. */\n" % len(entries)
    js += "window.UNIX_VAULT_CATALOG = " + json.dumps(entries, indent=1, ensure_ascii=False) + ";\n"
    (SITE / "assets" / "js" / "catalog-data.js").write_text(js, encoding="utf-8")
    return entries


def build_404():
    body = '''<div class="error-page">
  <div>
    <div class="code">404</div>
    <h1>This drawer is sealed.</h1>
    <p>The page you were looking for is not in the Vault. Head back to the landing page, search the docs, or start the course from Lesson 1.</p>
    <div class="hero-actions" style="justify-content:center">
      <a class="btn btn--primary" href="index.html">Back to the vault <span class="arrow" aria-hidden="true">→</span></a>
      <a class="btn btn--ghost" href="docs/index.html">Open docs</a>
      <a class="btn btn--ghost" href="learn/index.html">Course plan</a>
    </div>
  </div>
</div>'''
    html = page(title="Page not found", description="Page not found — Unix Vault.", prefix="", body=body)
    (SITE / "404.html").write_text(html, encoding="utf-8")


def main():
    SITE.mkdir(parents=True, exist_ok=True)
    entries = regenerate_catalog()
    landing.build()
    doc_count = docs.build_docs()
    learn.build_learn()
    build_404()
    counts = {}
    for e in entries:
        counts[e["type"]] = counts.get(e["type"], 0) + 1
    print(f"Built {SITE}")
    print(f"  catalog: {len(entries)} entries ({', '.join(f'{v} {k}' for k, v in sorted(counts.items()))})")
    print(f"  landing: index.html")
    print(f"  docs: {doc_count} pages + overview alias")
    print(f"  learn: plan + 10 module pages (100 lessons)")
    print(f"  404: 404.html")


if __name__ == "__main__":
    main()
