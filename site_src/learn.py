"""Renders the lesson plan and the ten long, scrollable module pages."""
from pathlib import Path
from layout import page, svg, esc, SITE, REPO
from htmlkit import fmt
from curriculum import MODULES, load_lessons, paragraphs

TOTAL = 100


def learn_sidebar(active_module=None, prefix="../"):
    out = [f'<div class="side-group"><div class="side-title">Course plan</div>'
           f'<a class="side-link{" active" if active_module is None else ""}" href="index.html"><span class="sno">≡</span><span>All 100 lessons</span></a></div>'
           '<div class="side-group"><div class="side-title">Modules</div>']
    for m in MODULES:
        cls = "side-module active" if m["num"] == active_module else "side-module"
        aria = ' aria-current="page"' if m["num"] == active_module else ""
        out.append(
            f'<a class="{cls}" data-module="{m["num"]}" data-lo="{m["lo"]}" data-hi="{m["hi"]}" href="{m["file"]}"{aria}>'
            f'<span class="sm-top"><span class="sm-no">{m["num"]:02d}</span><span class="sm-name">{esc(m["title"])}</span></span>'
            f'<span class="sm-range">Lessons {m["lo"]}–{m["hi"]}</span>'
            f'<span class="sm-bar"><i style="width:0%"></i></span></a>'
        )
    out.append("</div>")
    out.append(
        '<div class="side-group"><div class="side-title">Go deeper</div>'
        f'<a class="side-link" href="{prefix}docs/index.html"><span class="sno">§</span><span>Documentation</span></a>'
        f'<a class="side-link" href="{prefix}index.html#simulator"><span class="sno">›</span><span>Live simulator</span></a>'
        f'<a class="side-link" href="{prefix}index.html#catalog"><span class="sno">⌕</span><span>Catalog · 91 tools</span></a>'
        "</div>"
    )
    out.append('<div class="side-foot">Progress is stored only in this browser (localStorage). Clearing site data resets it.<br><br>Every lesson has four parts: explanation, tutorial, how it works, checkpoint.</div>')
    return "".join(out)


def build_plan():
    lessons = load_lessons()
    by_mod = {m["num"]: [l for l in lessons if l["module"]["num"] == m["num"]] for m in MODULES}

    cards = []
    groups = []
    for m in MODULES:
        cards.append(
            f'''<a class="plan-module-card" href="{m["file"]}" data-module-card="{m["num"]}">
  <div class="pm-top"><span class="pm-no">MODULE {m["num"]:02d}</span><span class="pm-range">Lessons {m["lo"]}–{m["hi"]}</span></div>
  <h3>{esc(m["title"])}</h3>
  <p>{esc(m["tagline"])}</p>
  <div class="pm-foot"><span data-module-count="{m["num"]}">0 / 10 complete</span><span class="go">Open module →</span></div>
</a>'''
        )
        rows = []
        for idx, l in enumerate(by_mod[m["num"]], 1):
            mins = 5 + (l["num"] % 4)
            rows.append(
                f'<a class="plan-lesson" data-lesson="{l["num"]}" href="{m["file"]}#lesson-{l["num"]}">'
                f'<span class="pl-num">{idx:02d}</span>'
                f'<span class="pl-main"><span class="pl-title">{esc(l["title"])}</span><span class="pl-meta">Lesson {l["num"]} · {mins} min · explanation · tutorial · how · checkpoint</span></span>'
                f'<span class="pl-arrow" aria-hidden="true">→</span></a>'
            )
        is_open = m["num"] == 1
        groups.append(
            f'''<section class="plan-group{" is-open" if is_open else ""}" data-plan-group="{m["num"]}">
  <button class="plan-group-head" type="button" aria-expanded="{"true" if is_open else "false"}" aria-controls="plan-body-{m["num"]}">
    <span class="pg-no">{m["num"]:02d}</span>
    <span class="pg-info"><span class="pg-name">{esc(m["title"])}</span><span class="pg-sub">Lessons {m["lo"]}–{m["hi"]} · <span data-group-count="{m["num"]}">0 / 10 done</span></span></span>
    <span class="pg-chev" aria-hidden="true">+</span>
  </button>
  <div class="plan-body" id="plan-body-{m["num"]}">
    <div class="plan-list">{''.join(rows)}</div>
  </div>
</section>'''
        )

    mobile = f'<details class="mobile-nav"><summary>Course modules</summary><div class="mobile-nav-body">{learn_sidebar(None)}</div></details>'
    body = f'''<div class="page-shell">
  <div class="container">
    <nav class="breadcrumbs" aria-label="Breadcrumb"><a href="../index.html">Home</a><span class="sep">/</span><span class="here">Learn</span></nav>
    {mobile}
    <div class="learn-layout">
      <aside class="learn-sidebar" aria-label="Course modules">{learn_sidebar(None)}</aside>
      <div class="course-main">
        <header class="course-hero">
          <span class="eyebrow"><span class="dot"></span> The Unix Vault course · 100 lessons</span>
          <h1>Learn the Vault,<br>one lesson at a time.</h1>
          <p class="lede">From your very first <code>AUV</code> to designing expansion packs, calling the JSON API and completing a capstone project. Every lesson is short enough for a coffee break and complete enough to stand alone: an explanation, a hands-on tutorial, a look under the hood and a checkpoint.</p>
          <div class="hero-actions">
            <a class="btn btn--primary" href="module-01-orientation.html#lesson-1">Start Lesson 1 <span class="arrow" aria-hidden="true">→</span></a>
            <a class="btn btn--ghost" href="#plan">Browse all 100 lessons</a>
          </div>
        </header>

        <div class="progress-panel" aria-label="Course progress">
          <div>
            <div class="pp-row"><span class="pp-title">Your progress</span><span class="pp-count" data-plan-count>0 / 100 lessons done</span></div>
            <div class="progress-track"><i data-plan-bar style="width:0%"></i></div>
            <p class="pp-sub">Saved locally in this browser as <code>unix-vault-course-v1</code>. Mark lessons done on any module page; this plan updates when you come back.</p>
          </div>
          <button class="link-btn" id="plan-reset" type="button" title="Clear all completed lessons">Reset progress</button>
        </div>

        <h2 class="section-title" style="font-size:1.5rem;margin:0 0 16px">Ten modules</h2>
        <div class="plan-modules">{''.join(cards)}</div>

        <div id="plan" style="scroll-margin-top:110px">
          <h2 class="section-title" style="font-size:1.5rem;margin:0 0 8px">The full lesson plan</h2>
          <p style="color:var(--muted);font-size:14px;line-height:1.7;margin-bottom:18px;max-width:680px">Modules expand like an accordion. Search filters all 100 lessons by title, tool name or concept; tick lessons off on their module pages and the plan remembers.</p>
          <div class="plan-tools">
            <div class="search-box">
              {svg("search", 17)}
              <label for="plan-search" style="position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)">Search lessons</label>
              <input id="plan-search" type="search" placeholder="Search 100 lessons — try keys, expansion, API…" autocomplete="off">
            </div>
            <span class="plan-note" id="plan-note" role="status" aria-live="polite">10 modules · 100 lessons · progress saved locally</span>
          </div>
          <div class="plan-list-wrap">{''.join(groups)}</div>
        </div>

        <div class="doc-pager" style="margin-top:34px">
          <a class="pager-link prev" href="../index.html"><span class="dir">← Back to</span><span class="pt">Unix Vault home</span></a>
          <a class="pager-link next" href="../docs/index.html"><span class="dir">Need a reference? →</span><span class="pt">Documentation</span></a>
        </div>
      </div>
    </div>
  </div>
</div>'''
    html = page(
        title="The 100-lesson course",
        description="A free 100-lesson course on Unix Vault: 10 modules covering activation, the strict chat protocol, manual picking, the suggestion algorithm, installing, health checks, expansions, backups, templates, the web API, troubleshooting and a capstone project.",
        prefix="../",
        active="learn",
        body=body,
    )
    (SITE / "learn" / "index.html").write_text(html, encoding="utf-8")


def lesson_html(l):
    m = l["module"]
    mins = 5 + (l["num"] % 4)
    steps = "".join(f"<li>{fmt(s)}</li>" for s in l["steps"])
    return f'''<article class="lesson-article" id="lesson-{l["num"]}" data-lesson="{l["num"]}">
  <header class="lesson-head">
    <div class="lesson-num">{l["num"]:02d}</div>
    <div class="lesson-title-wrap">
      <div class="lesson-kicker">Lesson {l["num"]} · Module {m["num"]:02d} · {esc(m["title"])}</div>
      <h2 class="lesson-title">{esc(l["title"])}</h2>
      <div class="lesson-meta"><span class="meta-chip">{mins} min</span><span class="meta-chip">Lesson {l["num"]} of 100</span><span class="meta-chip">4 parts</span><span class="meta-chip">Beginner-friendly</span></div>
    </div>
  </header>
  <div class="lesson-goal"><svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/></svg><div><b>Goal</b>{fmt(l["goal"])}</div></div>
  <section class="lesson-section">
    <h3 class="ls-label"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/></svg>Explanation</h3>
    {paragraphs(l["explain"])}
  </section>
  <section class="lesson-section">
    <h3 class="ls-label"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m4 17 6-6-6-6"/><path d="M12 19h8"/></svg>Tutorial</h3>
    <ol class="tut-steps">{steps}</ol>
  </section>
  <section class="lesson-section how-box">
    <h3 class="ls-label"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M13 2 3 14h9l-1 8 10-12h-9l1-8Z"/></svg>How it works</h3>
    {paragraphs(l["how"])}
  </section>
  <div class="lesson-check">
    <div class="lc-text"><b>Checkpoint</b>{fmt(l["check"])}</div>
    <button class="done-btn" type="button" data-done="{l["num"]}" aria-pressed="false"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 6 9 17l-5-5"/></svg><span>Mark done</span></button>
  </div>
</article>'''


def build_modules():
    lessons = load_lessons()
    for m in MODULES:
        items = [l for l in lessons if l["module"]["num"] == m["num"]]
        jump = "".join(
            f'<a class="meta-chip" href="#lesson-{l["num"]}"><b>{l["num"]:02d}</b></a>' for l in items
        )
        prev_link = (
            f'<a class="pager-link prev" href="index.html"><span class="dir">← Course plan</span><span class="pt">All 100 lessons</span></a>'
            if m["num"] == 1 else
            f'<a class="pager-link prev" href="{MODULES[m["num"] - 2]["file"]}"><span class="dir">← Module {m["num"] - 1:02d}</span><span class="pt">{esc(MODULES[m["num"] - 2]["title"])}</span></a>'
        )
        next_link = (
            f'<a class="pager-link next" href="index.html"><span class="dir">Course complete →</span><span class="pt">Back to the course plan</span></a>'
            if m["num"] == 10 else
            f'<a class="pager-link next" href="{MODULES[m["num"]]["file"]}"><span class="dir">Module {m["num"] + 1:02d} →</span><span class="pt">{esc(MODULES[m["num"]]["title"])}</span></a>'
        )
        mobile = f'<details class="mobile-nav"><summary>Course modules</summary><div class="mobile-nav-body">{learn_sidebar(m["num"])}</div></details>'
        body = f'''<div class="page-shell" id="top">
  <div class="container">
    <nav class="breadcrumbs" aria-label="Breadcrumb"><a href="../index.html">Home</a><span class="sep">/</span><a href="index.html">Learn</a><span class="sep">/</span><span class="here">Module {m["num"]:02d}</span></nav>
    {mobile}
    <div class="learn-layout">
      <aside class="learn-sidebar" aria-label="Course modules">{learn_sidebar(m["num"])}</aside>
      <div class="course-main">
        <header class="module-banner">
          <div class="mb-kicker"><span>Module {m["num"]:02d} of 10</span><span>·</span><span>Lessons {m["lo"]}–{m["hi"]}</span><span>·</span><span>10 lessons</span></div>
          <h1>{esc(m["title"])}</h1>
          <p>{esc(m["tagline"])}</p>
          <div class="mb-meta"><span class="meta-chip"><b>Outcome</b> {esc(m["outcome"])}</span><span class="meta-chip">~60 min</span><span class="meta-chip">Explanation · Tutorial · How · Checkpoint</span></div>
          <div class="module-progress">
            <div class="progress-track"><i data-module-bar="{m["num"]}" style="width:0%"></i></div>
            <span data-module-progress="{m["num"]}">0 / 10 complete</span>
          </div>
        </header>

        <nav class="lesson-jump" aria-label="Lessons in this module">{"".join(f'<a href="#lesson-{l["num"]}" title="{esc(l["title"])}">{l["num"]:02d}</a>' for l in items)}</nav>

        {''.join(lesson_html(l) for l in items)}

        <nav class="module-pager" aria-label="Module pages">{prev_link}{next_link}</nav>
        <div class="lesson-to-top"><a class="link-btn" href="#top">↑ Back to module top</a></div>
      </div>
    </div>
  </div>
</div>'''
        html = page(
            title=f"Module {m['num']:02d} — {m['title']}",
            description=f"{m['tagline']} Lessons {m['lo']}–{m['hi']} of the Unix Vault course, each with explanation, tutorial, how it works and a checkpoint.",
            prefix="../",
            active="learn",
            body=body,
        )
        (SITE / "learn" / m["file"]).write_text(html, encoding="utf-8")


def build_learn():
    (SITE / "learn").mkdir(parents=True, exist_ok=True)
    build_plan()
    build_modules()
