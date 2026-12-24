"""Shared page shell, header, footer, icons and helpers for the Unix Vault static site."""
from pathlib import Path
import html

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
REPO = "https://github.com/larppear67-alt/Unix-Vault"
CLONE_CMD = "git clone https://github.com/larppear67-alt/Unix-Vault.git"

NAV = [
    ("home", "Home", "index.html"),
    ("features", "Features", "index.html#features"),
    ("simulator", "Simulator", "index.html#simulator"),
    ("catalog", "Catalog", "index.html#catalog"),
    ("learn", "Learn", "learn/index.html"),
    ("docs", "Docs", "docs/index.html"),
    ("faq", "FAQ", "index.html#faq"),
]


def esc(s):
    return html.escape(str(s), quote=True)


def svg(name, size=18, cls=""):
    icons = {
        "github": '<path d="M9 19c-5 1.5-5-2.5-7-3m14 6v-3.87a3.37 3.37 0 0 0-.94-2.61c3.14-.35 6.44-1.54 6.44-7A5.44 5.44 0 0 0 20 4.77 5.07 5.07 0 0 0 19.91 1S18.73.65 16 2.48a13.38 13.38 0 0 0-7 0C6.27.65 5.09 1 5.09 1A5.07 5.07 0 0 0 5 4.77a5.44 5.44 0 0 0-1.5 3.78c0 5.42 3.3 6.61 6.44 7A3.37 3.37 0 0 0 9 18.13V22"/>',
        "arrow": '<path d="M5 12h14"/><path d="m13 6 6 6-6 6"/>',
        "arrow-up-right": '<path d="M7 17 17 7"/><path d="M7 7h10v10"/>',
        "up": '<path d="m18 15-6-6-6 6"/>',
        "check": '<path d="M20 6 9 17l-5-5"/>',
        "search": '<circle cx="11" cy="11" r="7"/><path d="m21 21-4.3-4.3"/>',
        "send": '<path d="m22 2-7 20-4-9-9-4Z"/><path d="M22 2 11 13"/>',
        "chat": '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/><path d="M8 9h8"/><path d="M8 13h5"/>',
        "layers": '<path d="m12 2 9 5-9 5-9-5 9-5Z"/><path d="m3 12 9 5 9-5"/><path d="m3 17 9 5 9-5"/>',
        "sparkles": '<path d="m12 3-1.9 5.8L4 10.7l6.1 1.9L12 18.5l1.9-5.9 6.1-1.9-6.1-1.9Z"/><path d="M19 3v4"/><path d="M17 5h4"/><path d="M5 16v3"/><path d="M3.5 17.5h3"/>',
        "shield": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10Z"/><path d="m9 12 2 2 4-4"/>',
        "key": '<circle cx="7.5" cy="15.5" r="4.5"/><path d="m10.7 12.3 8.8-8.8"/><path d="m16 7 3 3"/><path d="m19 4 2 2"/>',
        "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
        "terminal": '<path d="m4 17 6-6-6-6"/><path d="M12 19h8"/>',
        "lock": '<rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>',
        "book": '<path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/>',
        "zap": '<path d="M13 2 3 14h9l-1 8 10-12h-9l1-8Z"/>',
        "eye": '<path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7-10-7-10-7Z"/><circle cx="12" cy="12" r="3"/>',
        "compass": '<circle cx="12" cy="12" r="9"/><path d="m15.5 8.5-2 5-5 2 2-5 5-2Z"/>',
    }
    return f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" class="{cls}">{icons.get(name, "")}</svg>'


def header(prefix="", active=""):
    links = []
    for key, label, href in NAV:
        cls = ' class="active"' if key == active else ""
        aria = ' aria-current="page"' if key == active else ""
        links.append(f'<a{cls}{aria} href="{prefix}{href}">{label}</a>')
    return f'''<div id="scroll-progress" class="scroll-progress" aria-hidden="true"></div>
<a class="skip-link" href="#main">Skip to content</a>
<header class="site-header" id="site-header">
  <div class="container nav-shell">
    <a class="brand" href="{prefix}index.html" aria-label="Unix Vault home">
      <img class="brand-mark" src="{prefix}assets/img/logo-mark.svg" width="38" height="38" alt="">
      <span class="brand-name">Unix Vault</span>
    </a>
    <nav class="nav-links" id="nav-links" aria-label="Primary navigation">
      {''.join(links)}
    </nav>
    <div class="nav-actions">
      <a class="icon-btn" href="{REPO}" target="_blank" rel="noopener" aria-label="Unix Vault on GitHub" title="GitHub repository">{svg("github", 18)}</a>
      <a class="btn btn--primary btn--sm btn--nav" href="{prefix}index.html#simulator">Open the vault <span class="arrow" aria-hidden="true">→</span></a>
      <button class="nav-toggle" id="nav-toggle" type="button" aria-label="Toggle navigation menu" aria-expanded="false" aria-controls="nav-links"><span></span></button>
    </div>
  </div>
</header>'''


def footer(prefix=""):
    return f'''<footer class="site-footer">
  <div class="container">
    <div class="footer-grid">
      <div class="footer-brand">
        <a class="brand" href="{prefix}index.html" aria-label="Unix Vault home">
          <img class="brand-mark" src="{prefix}assets/img/logo-mark.svg" width="38" height="38" alt="">
          <span class="brand-name">Unix Vault</span>
        </a>
        <p>A local-first, open-source vault for AI tooling — MCP servers, skills, plugins and agents, organised by a strict chat protocol, a stdlib Python installer and plain text files.</p>
        <div class="footer-tagline">AI TOOLING, SEALED. · MIT LICENSED</div>
      </div>
      <div class="footer-col">
        <h4>Explore</h4>
        <a href="{prefix}index.html#features">Features</a>
        <a href="{prefix}index.html#simulator">Live simulator</a>
        <a href="{prefix}index.html#catalog">Catalog · 91 tools</a>
        <a href="{prefix}learn/index.html">100-lesson course</a>
        <a href="{prefix}index.html#faq">FAQ</a>
      </div>
      <div class="footer-col">
        <h4>Documentation</h4>
        <a href="{prefix}docs/quickstart.html">Quickstart</a>
        <a href="{prefix}docs/chat-protocol.html">Chat protocol</a>
        <a href="{prefix}docs/how-it-works.html">How it works</a>
        <a href="{prefix}docs/cli.html">CLI reference</a>
        <a href="{prefix}docs/cheatsheet.html">Cheat sheet</a>
      </div>
      <div class="footer-col">
        <h4>Project</h4>
        <a href="{REPO}" target="_blank" rel="noopener">GitHub repository ↗</a>
        <a href="{REPO}/issues" target="_blank" rel="noopener">Issues &amp; ideas ↗</a>
        <a href="{REPO}/blob/main/agent.md" target="_blank" rel="noopener">agent.md ↗</a>
        <a href="{REPO}/blob/main/README.md" target="_blank" rel="noopener">README ↗</a>
        <a href="{REPO}/blob/main/LICENSE" target="_blank" rel="noopener">MIT License ↗</a>
      </div>
    </div>
    <div class="footer-bottom">
      <span>© 2026 Unix Vault · Open source under the MIT License.</span>
      <div class="right">
        <span>Made with plain HTML, CSS &amp; JavaScript — zero dependencies.</span>
        <span>Visual direction inspired by the BioForge shot on Dribbble.</span>
      </div>
    </div>
  </div>
</footer>
<button class="to-top" id="to-top" type="button" aria-label="Back to top">{svg("up", 18)}</button>'''


def page(*, title, description, prefix="", active="", body, scripts="", page_class="", main_id="main"):
    full_title = "Unix Vault — AI tooling, sealed." if not title else f"{title} · Unix Vault"
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(full_title)}</title>
<meta name="description" content="{esc(description)}">
<meta name="theme-color" content="#081014">
<meta property="og:title" content="{esc(full_title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:type" content="website">
<link rel="icon" href="{prefix}assets/img/favicon.svg" type="image/svg+xml">
<link rel="preload" href="{prefix}assets/fonts/space-grotesk-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{prefix}assets/fonts/manrope-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{prefix}assets/css/site.css">
</head>
<body{f' class="{page_class}"' if page_class else ''}>
{header(prefix, active)}
<main id="{main_id}">
{body}
</main>
{footer(prefix)}
{scripts}
<script src="{prefix}assets/js/site.js" defer></script>
</body>
</html>
'''
