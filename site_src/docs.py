"""Renders every documentation page from the content modules into site/docs/."""
import re
import sys
from pathlib import Path
from layout import page, svg, esc, SITE, REPO
from htmlkit import anchor

sys.path.insert(0, str(Path(__file__).resolve().parent))
from content_docs import DOCS as DOCS_A  # noqa: E402
from content_docs2 import DOCS as DOCS_B  # noqa: E402

ALL_DOCS = DOCS_A + DOCS_B
GROUP_ORDER = ["Start here", "How it works", "Customize", "Share & run", "Reference"]


def process_headings(body, slug):
    toc = []
    used = {}

    def repl(match):
        text = match.group(1)
        raw = re.sub(r"<[^>]+>", "", text)
        raw = raw.replace("&amp;", "and").replace("&lt;", "").replace("&gt;", "")
        base = anchor(raw) or "section"
        n = used.get(base, 0)
        used[base] = n + 1
        hid = base if n == 0 else f"{base}-{n + 1}"
        plain = re.sub(r"<[^>]+>", "", text)
        toc.append((hid, plain, False))
        toc_entries.append((hid, plain, 2))
        return f'<h2 id="{hid}">{text}<a class="anchor" href="#{hid}" aria-label="Link to this section">#</a></h2>'

    toc_entries = []
    out = re.sub(r"<h2(?: id=\"[^\"]*\")?>(.*?)</h2>", repl, body)
    # sub-headings for TOC only (h3 without ids -> add ids)
    used3 = {}

    def repl3(match):
        text = match.group(1)
        raw = re.sub(r"<[^>]+>", "", text).replace("&amp;", "and")
        base = anchor(raw) or "part"
        n = used3.get(base, 0)
        used3[base] = n + 1
        hid = "h-" + (base if n == 0 else f"{base}-{n + 1}")
        # avoid duplicate ids
        k = 2
        while any(t[0] == hid for t in toc_entries):
            hid = f"h-{base}-{k}"
            k += 1
        toc_entries.append((hid, raw, 3))
        return f'<h3 id="{hid}">{text}</h3>'

    out = re.sub(r"<h3(?: id=\"[^\"]*\")?>(.*?)</h3>", repl3, out)
    return out, toc_entries


def sidebar(active_slug, prefix=""):
    groups = {}
    for idx, d in enumerate(ALL_DOCS, 1):
        groups.setdefault(d["group"], []).append((idx, d))
    out = []
    for g in GROUP_ORDER:
        if g not in groups:
            continue
        out.append(f'<div class="side-group"><div class="side-title">{g}</div>')
        for idx, d in groups[g]:
            cls = "side-link active" if d["slug"] == active_slug else "side-link"
            aria = ' aria-current="page"' if d["slug"] == active_slug else ""
            out.append(f'<a class="{cls}" href="{d["slug"]}.html"{aria}><span class="sno">{idx:02d}</span><span>{esc(d["nav"])}</span></a>')
        out.append("</div>")
    out.append(f'<div class="side-foot">Learning the Vault? Follow the <a href="../learn/index.html">100-lesson course</a> or <a href="{REPO}" target="_blank" rel="noopener">star the repo</a>.<br><br><code>python vault.py validate</code></div>')
    return "".join(out)


def build_docs():
    out_dir = SITE / "docs"
    out_dir.mkdir(parents=True, exist_ok=True)
    by_slug = {d["slug"]: d for d in ALL_DOCS}
    slugs = [d["slug"] for d in ALL_DOCS]
    built = 0
    for i, d in enumerate(ALL_DOCS):
        slug = d["slug"]
        body_html, toc = process_headings(d["body"], slug)
        crumbs_title = d["nav"] if slug != "index" else "Documentation"
        crumbs = f'<nav class="breadcrumbs" aria-label="Breadcrumb"><a href="../index.html">Home</a><span class="sep">/</span>'
        if slug == "index":
            crumbs += '<span class="here">Docs</span></nav>'
        else:
            crumbs += f'<a href="index.html">Docs</a><span class="sep">/</span><span class="here">{esc(d["nav"])}</span></nav>'
        mobile = f'<details class="mobile-nav"><summary>Documentation menu</summary><div class="mobile-nav-body">{sidebar(slug)}</div></details>'
        toc_parts = []
        for hid, text, lvl in toc:
            sub = ' class="toc-sub"' if lvl == 3 else ""
            toc_parts.append(f'<a href="#{hid}"{sub}>{esc(text)}</a>')
        toc_html = "".join(toc_parts)
        # pager
        pager = ['<nav class="doc-pager" aria-label="Documentation pages">']
        if i > 0:
            p = ALL_DOCS[i - 1]
            pager.append(f'<a class="pager-link prev" href="{p["slug"]}.html"><span class="dir">← Previous</span><span class="pt">{esc(p["nav"])}</span></a>')
        if i < len(ALL_DOCS) - 1:
            n = ALL_DOCS[i + 1]
            pager.append(f'<a class="pager-link next" href="{n["slug"]}.html"><span class="dir">Next →</span><span class="pt">{esc(n["nav"])}</span></a>')
        else:
            pager.append('<a class="pager-link next" href="../learn/index.html"><span class="dir">Next →</span><span class="pt">Start the 100-lesson course</span></a>')
        pager.append("</nav>")
        body = f'''<div class="page-shell">
  <div class="container">
    {crumbs}
    {mobile}
    <div class="shell-layout">
      <aside class="shell-sidebar" aria-label="Documentation navigation">{sidebar(slug)}</aside>
      <div class="doc-layout">
        <article class="doc-main">
          <header class="doc-hero">
            <span class="eyebrow"><span class="dot"></span> {esc(d["eyebrow"])}</span>
            <h1>{esc(d["title"])}</h1>
            <p class="lede">{esc(d["lede"])}</p>
            <div class="doc-meta">
              <span class="meta-chip"><b>{d["read"]} min</b> read</span>
              <span class="meta-chip">{len(toc)} sections</span>
              <span class="meta-chip">Updated Dec 2026</span>
              <span class="meta-chip">Unix Vault docs</span>
            </div>
          </header>
          <div class="prose">{body_html}</div>
          {''.join(pager)}
        </article>
        <aside class="doc-toc" aria-label="On this page">
          <h4>On this page</h4>
          {toc_html}
        </aside>
      </div>
    </div>
  </div>
</div>'''
        html = page(
            title=d["nav"] if slug != "index" else "Documentation",
            description=d["lede"],
            prefix="../",
            active="docs",
            body=body,
        )
        (out_dir / f"{slug}.html").write_text(html, encoding="utf-8")
        built += 1
    # tiny alias so docs/overview works as a friendly URL
    (out_dir / "overview.html").write_text(
        '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta http-equiv="refresh" content="0; url=index.html">'
        '<link rel="canonical" href="index.html"><title>Unix Vault Documentation</title></head>'
        '<body><p>Documentation has moved to <a href="index.html">docs/index.html</a>.</p></body></html>',
        encoding="utf-8",
    )
    return built
