"""Small HTML building helpers shared by the docs and lesson content modules."""
import html
import re


def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def code(text: str) -> str:
    """Fenced code block as HTML, with lightweight comment highlighting."""
    body = esc(text.strip("\n"))
    body = re.sub(r"(?m)^(\s*(?:#|//).*)$", r'<span class="c">\1</span>', body)
    return f"<pre><code>{body}</code></pre>"


def table(headers, rows) -> str:
    out = ['<div class="table-scroll"><table><thead><tr>']
    out += [f"<th>{h}</th>" for h in headers]
    out.append("</tr></thead><tbody>")
    for row in rows:
        out.append("<tr>" + "".join(f"<td>{c}</td>" for c in row) + "</tr>")
    out.append("</tbody></table></div>")
    return "".join(out)


def callout(kind: str, title: str, body: str) -> str:
    icons = {
        "info": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M12 16v-4"/><path d="M12 8h.01"/></svg>',
        "warn": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10.29 3.86 1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><path d="M12 9v4"/><path d="M12 17h.01"/></svg>',
        "tip": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 18h6"/><path d="M10 22h4"/><path d="M12 2a7 7 0 0 0-4 12.7c.6.5 1 1.4 1 2.3h6c0-.9.4-1.8 1-2.3A7 7 0 0 0 12 2z"/></svg>',
    }
    return f'<div class="callout callout--{kind}">{icons.get(kind, icons["info"])}<div><b>{title}</b> {body}</div></div>'


def cards(items, base="") -> str:
    """items: list of (kicker, title, desc, href)"""
    out = ['<div class="cards-grid">']
    for kicker, title, desc, href in items:
        out.append(
            f'<a class="nav-card" href="{base}{href}">'
            f'<span class="nc-kicker">{kicker}</span>'
            f'<span class="nc-title">{title}</span>'
            f'<span class="nc-desc">{desc}</span>'
            '<span class="nc-arrow" aria-hidden="true"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M7 17 17 7"/><path d="M7 7h10v10"/></svg></span>'
            "</a>"
        )
    out.append("</div>")
    return "".join(out)


def fmt(text: str) -> str:
    """Escape plain text, then allow `inline code` and **bold**."""
    out = esc(text)
    out = re.sub(r"`([^`]+)`", r"<code>\1</code>", out)
    out = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", out)
    return out


def anchor(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug or "section"
