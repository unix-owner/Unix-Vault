"""Landing page for the Unix Vault static site."""
from layout import page, svg, esc, REPO, CLONE_CMD, SITE
from content_faq import FAQ
from curriculum import MODULES


def hero_visual():
    return '''<div class="vault-card reveal" id="vault-card" style="--delay:160ms">
  <span class="vault-tag"><span class="pulse-teal"></span> VAULT CORE · ONLINE</span>
  <svg class="vault-art" viewBox="0 0 560 596" role="img" aria-label="A glowing hexagonal vault core surrounded by orbital rings and a grid">
    <defs>
      <pattern id="vault-grid" width="36" height="36" patternUnits="userSpaceOnUse">
        <path d="M36 0H0V36" fill="none" stroke="rgba(196,226,231,.065)" stroke-width="1"/>
      </pattern>
      <radialGradient id="halo" cx="50%" cy="50%" r="50%">
        <stop offset="0" stop-color="#f0803f" stop-opacity=".62"/>
        <stop offset=".5" stop-color="#f0803f" stop-opacity=".14"/>
        <stop offset="1" stop-color="#f0803f" stop-opacity="0"/>
      </radialGradient>
      <radialGradient id="halo-teal" cx="50%" cy="50%" r="50%">
        <stop offset="0" stop-color="#7fe3d2" stop-opacity=".32"/>
        <stop offset="1" stop-color="#7fe3d2" stop-opacity="0"/>
      </radialGradient>
      <linearGradient id="hexA" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0" stop-color="#42616c"/>
        <stop offset=".5" stop-color="#1d333c"/>
        <stop offset="1" stop-color="#0d191e"/>
      </linearGradient>
      <linearGradient id="hexB" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0" stop-color="#263f49"/>
        <stop offset="1" stop-color="#0c171c"/>
      </linearGradient>
      <linearGradient id="vGrad" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0" stop-color="#ffe2c8"/>
        <stop offset=".35" stop-color="#ffa15f"/>
        <stop offset="1" stop-color="#e46727"/>
      </linearGradient>
      <linearGradient id="tealLine" x1="0" y1="0" x2="1" y2="0">
        <stop offset="0" stop-color="#7fe3d2" stop-opacity="0"/>
        <stop offset=".5" stop-color="#7fe3d2" stop-opacity=".8"/>
        <stop offset="1" stop-color="#7fe3d2" stop-opacity="0"/>
      </linearGradient>
      <filter id="blur-v" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="12"/></filter>
      <filter id="blur-s" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="4"/></filter>
    </defs>

    <rect width="560" height="596" fill="url(#vault-grid)" opacity=".85"/>
    <circle cx="280" cy="286" r="250" fill="url(#halo)"/>
    <circle cx="280" cy="286" r="196" fill="url(#halo-teal)" opacity=".45"/>

    <!-- orbital rings -->
    <g class="orbit-spin">
      <circle cx="280" cy="286" r="218" fill="none" stroke="rgba(196,226,231,.13)" stroke-width="1"/>
      <circle cx="280" cy="286" r="218" fill="none" stroke="rgba(240,128,63,.65)" stroke-width="2.4" stroke-dasharray="60 200 18 200" stroke-linecap="round"/>
      <circle cx="498" cy="286" r="4.5" fill="#f0803f"/>
      <circle cx="498" cy="286" r="11" fill="none" stroke="rgba(240,128,63,.4)" stroke-width="1"/>
      <circle cx="70" cy="220" r="3" fill="#7fe3d2"/>
    </g>
    <g class="orbit-spin-rev">
      <circle cx="280" cy="286" r="172" fill="none" stroke="rgba(127,227,210,.2)" stroke-width="1" class="orbit-dash"/>
      <circle cx="280" cy="114" r="5" fill="#7fe3d2"/>
      <circle cx="280" cy="114" r="12" fill="none" stroke="rgba(127,227,210,.35)" stroke-width="1"/>
    </g>

    <!-- outer tick ring -->
    <g stroke="rgba(196,226,231,.28)" stroke-width="1.4" stroke-linecap="round">
      <path d="M280 56v12"/><path d="M389 85l-6 10"/><path d="M479 161l-10 6"/><path d="M510 286h-12"/>
      <path d="M479 411l-10-6"/><path d="M389 487l-6-10"/><path d="M171 487l6-10"/><path d="M81 411l10-6"/>
      <path d="M50 286h12"/><path d="M81 161l10 6"/><path d="M171 85l6 10"/>
    </g>

    <!-- circuit traces -->
    <g fill="none" stroke="rgba(127,227,210,.34)" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round">
      <path d="M160 211H104l-18 18" class="link-line"/>
      <path d="M400 211h54l20-20" class="link-line"/>
      <path d="M400 349h48l16 16" class="link-line"/>
      <path d="M160 349H118l-14 14" class="link-line"/>
      <path d="M280 142V98" class="link-line"/>
    </g>
    <g fill="#7fe3d2">
      <circle cx="86" cy="229" r="3.2"/><circle cx="474" cy="191" r="3.2"/>
      <circle cx="464" cy="365" r="3.2"/><circle cx="104" cy="363" r="3.2"/><circle cx="280" cy="96" r="3"/>
    </g>

    <!-- vault hex body -->
    <g>
      <ellipse cx="280" cy="430" rx="136" ry="22" fill="#000" opacity=".45" filter="url(#blur-s)"/>
      <path d="M280 140 402 210v140L280 420 158 350V210Z" fill="#060c0f" opacity=".8" transform="translate(0 10)"/>
      <path d="M280 140 402 210v140L280 420 158 350V210Z" fill="url(#hexA)" stroke="rgba(214,238,242,.55)" stroke-width="2.2" stroke-linejoin="round"/>
      <path d="M280 166 379 223.5v113L280 393 181 336.5v-113Z" fill="url(#hexB)" stroke="rgba(255,255,255,.14)" stroke-width="1.2" stroke-linejoin="round"/>
      <!-- inner glow + V -->
      <g class="core-glow">
        <ellipse cx="280" cy="280" rx="74" ry="86" fill="rgba(240,128,63,.55)" filter="url(#blur-v)"/>
      </g>
      <path d="M232 226 280 336 328 226" fill="none" stroke="rgba(255,170,110,.65)" stroke-width="34" stroke-linecap="round" stroke-linejoin="round" filter="url(#blur-v)"/>
      <path d="M232 226 280 336 328 226" fill="none" stroke="url(#vGrad)" stroke-width="26" stroke-linecap="round" stroke-linejoin="round"/>
      <path d="M238 226 280 325" fill="none" stroke="rgba(255,255,255,.4)" stroke-width="4" stroke-linecap="round"/>
      <!-- vertex nodes -->
      <circle cx="402" cy="210" r="8" fill="#7fe3d2" stroke="#0b171b" stroke-width="2.4"/>
      <circle cx="402" cy="210" r="15" fill="none" stroke="rgba(127,227,210,.35)" stroke-width="1.2"/>
      <circle cx="158" cy="350" r="5" fill="#f0803f" stroke="#0b171b" stroke-width="2"/>
      <circle cx="280" cy="140" r="4" fill="#e9c46a" stroke="#0b171b" stroke-width="2"/>
      <circle cx="158" cy="210" r="3" fill="rgba(214,238,242,.6)"/>
      <circle cx="280" cy="420" r="3" fill="rgba(214,238,242,.6)"/>
    </g>

    <!-- floating readings -->
    <g font-family="'JetBrains Mono', Consolas, monospace" font-size="10" fill="rgba(196,226,231,.55)" letter-spacing="1.4">
      <text x="420" y="268">S01 · MAIN</text>
      <text x="86" y="278">AUV</text>
      <text x="426" y="392">LOCAL</text>
    </g>
    <g fill="none" stroke="rgba(196,226,231,.25)" stroke-width="1">
      <path d="M412 276h34"/><path d="M414 386h24"/>
    </g>

    <!-- sparks -->
    <g fill="#ffb27d">
      <circle class="spark" cx="122" cy="152" r="2.6"/>
      <circle class="spark" cx="446" cy="446" r="2.4"/>
      <circle class="spark" cx="90" cy="424" r="2"/>
    </g>
    <g stroke="#7fe3d2" stroke-width="1.4" stroke-linecap="round" opacity=".8">
      <path d="M448 118v10M443 123h10"/>
      <path d="M108 300v8M104 304h8"/>
    </g>
  </svg>
  <div class="vbadge vbadge--mcp"><span class="vbadge-type">MCP servers</span><strong class="vbadge-value">28</strong><span class="vbadge-cap">live connectors</span></div>
  <div class="vbadge vbadge--skills"><span class="vbadge-type">Skills</span><strong class="vbadge-value">18</strong><span class="vbadge-cap">ways of working</span></div>
  <div class="vbadge vbadge--plugins"><span class="vbadge-type">Plugins</span><strong class="vbadge-value">29</strong><span class="vbadge-cap">+ 16 agents</span></div>
  <div class="chat-chip">
    <span class="chat-chip-icon" aria-hidden="true">›</span>
    <div class="chat-chip-text">
      <span class="chat-chip-cmd">AUV</span>
      <span class="chat-chip-sub">Activate Unix Vault · from any chat</span>
    </div>
    <span class="chat-chip-status" aria-hidden="true"></span>
  </div>
</div>'''


def hero():
    return f'''<section class="hero" id="home">
  <div class="container hero-grid">
    <div class="hero-copy">
      <span class="eyebrow reveal"><span class="dot"></span> Open-source AI tooling vault · 91 tools inside</span>
      <h1 class="hero-title reveal" style="--delay:70ms">
        <span class="line">Every AI tool.</span>
        <span class="line">One sealed</span>
        <span class="line grad-text">vault.</span>
      </h1>
      <p class="hero-sub reveal" style="--delay:120ms">Unix Vault is a local-first catalog and installer for <strong>MCP servers, skills, plugins and agents</strong>. Say <strong>AUV</strong> in chat, describe what you are building, and it suggests, installs, health-checks and remembers your stack — in plain files you own.</p>
      <div class="hero-actions reveal" style="--delay:170ms">
        <a class="btn btn--primary btn--lg" href="#simulator">Open the live vault <span class="arrow" aria-hidden="true">→</span></a>
        <a class="btn btn--ghost btn--lg" href="#catalog">Explore 91 tools</a>
      </div>
      <div class="hero-hint reveal" style="--delay:210ms">
        <span>Try it in chat:</span> <kbd>AUV</kbd> <span>→</span> <kbd>1</kbd> <span>→</span> <kbd>1</kbd> <span>→ describe your project</span>
      </div>
      <div class="hero-stats reveal" style="--delay:250ms">
        <div class="stat"><span class="stat-value" data-count="91">91</span><span class="stat-label">Curated tools</span></div>
        <div class="stat"><span class="stat-value" data-count="41">41</span><span class="stat-label">Chat screens</span></div>
        <div class="stat"><span class="stat-value" data-count="300">300</span><span class="stat-label">Listing capacity</span></div>
        <div class="stat"><span class="stat-value" data-count="0">0</span><span class="stat-label">Telemetry</span></div>
      </div>
    </div>
    <div class="hero-visual">
      {hero_visual()}
    </div>
  </div>
</section>'''


def ticker():
    items = ["MCP servers", "Agent skills", "Plugins", "Agents", "AI Design Studio", "Game &amp; 3D Builder", "41 chat screens", "91 curated tools", "Local-first", "MIT licensed", "Zero telemetry", "Key-safe by design"]
    group = "".join(f'<span class="ticker-item">{x}</span><span class="ticker-star" aria-hidden="true">✦</span>' for x in items)
    return f'''<div class="ticker" aria-hidden="true">
  <div class="ticker-track">
    <div class="ticker-group">{group}</div>
    <div class="ticker-group">{group}</div>
  </div>
</div>'''


def features():
    return f'''<section class="section" id="features">
  <div class="container">
    <div class="section-head">
      <div class="reveal">
        <span class="eyebrow"><span class="dot"></span> Why Unix Vault</span>
        <h2 class="section-title">A strict interface for a<br>messy tool shelf.</h2>
      </div>
      <p class="section-sub reveal" style="--delay:90ms">Ninety-one tools is a lot to hold in your head. Unix Vault turns the shelf into one calm, deterministic menu — in chat, in your terminal and in the browser — with every action written in plain text on your disk.</p>
    </div>

    <div class="bento">
      <article class="b-card b-card--7 b-card--feature reveal">
        <span class="b-card-icon">{svg("chat", 20)}</span>
        <h3>Say AUV. The Vault answers.</h3>
        <p>No terminal incantations. <code>agent.md</code> defines 41 exact screens, so any AI session that loads it becomes the Vault’s interface: same menu, same spacing, same next question every time. Invalid replies reprint the screen — never a guessed install.</p>
        <div class="mini-chat" aria-hidden="true">
          <div class="u">AUV</div>
          <div class="b"><span class="lead">🧰 Unix Vault activated.</span>
Hello User!
What are we working with?

 1.) Start a project        (pick plugins / skills / MCPs)
 2.) Resume last session
 3.) Browse catalog
 4.) Settings<span class="cursor"></span></div>
        </div>
        <a class="b-card-tag" href="docs/chat-protocol.html">Read the chat contract <span class="arrow" aria-hidden="true">→</span></a>
      </article>

      <article class="b-card b-card--5 reveal" style="--delay:80ms">
        <span class="b-card-icon b-card-icon--gold">{svg("layers", 20)}</span>
        <h3>91 tools, four kinds.</h3>
        <p>Every entry has an id, a type, a name, a source and a one-line description. Real projects, one catalog.</p>
        <div class="bars" aria-hidden="true">
          <div class="bar-row"><span class="name">Plugins</span><span class="bar-track"><span class="bar-fill" style="--w:100%;--bd:120ms;--bar:linear-gradient(90deg,#9db8ff,#6f91f2)"></span></span><span class="val">29</span></div>
          <div class="bar-row"><span class="name">MCP</span><span class="bar-track"><span class="bar-fill" style="--w:97%;--bd:220ms;--bar:linear-gradient(90deg,#ffa062,#f0803f)"></span></span><span class="val">28</span></div>
          <div class="bar-row"><span class="name">Skills</span><span class="bar-track"><span class="bar-fill" style="--w:62%;--bd:320ms;--bar:linear-gradient(90deg,#7fe3d2,#3fb3a8)"></span></span><span class="val">18</span></div>
          <div class="bar-row"><span class="name">Agents</span><span class="bar-track"><span class="bar-fill" style="--w:55%;--bd:420ms;--bar:linear-gradient(90deg,#e9c46a,#c99a36)"></span></span><span class="val">16</span></div>
        </div>
        <a class="b-card-tag" href="#catalog">Search the live catalog <span class="arrow" aria-hidden="true">→</span></a>
      </article>

      <article class="b-card b-card--5 reveal">
        <span class="b-card-icon">{svg("sparkles", 20)}</span>
        <h3>Suggestions you can explain.</h3>
        <p>“AI will suggest” is a transparent keyword ranker: tokenise, drop 59 stop words, match whole words, rank and show up to six scored picks with the reason on every line; binding expansion rules can then append a few extras.</p>
        <div class="kw-row" aria-hidden="true">
          <span class="kw kw--hot">design</span><span class="kw kw--hot">browser</span><span class="kw">memory</span><span class="kw">blender</span><span class="kw">3d</span><span class="kw">research</span>
        </div>
        <div class="suggest-lines" aria-hidden="true">
          <div class="suggest-line"><span class="n">1.</span><span class="nm">TasteSkill</span><span class="why">matches: design</span></div>
          <div class="suggest-line"><span class="n">2.</span><span class="nm">Playwright MCP</span><span class="why">matches: browser</span></div>
          <div class="suggest-line"><span class="n">3.</span><span class="nm">Impeccable</span><span class="why">popular default</span></div>
        </div>
        <a class="b-card-tag" href="docs/suggestions.html">See how ranking works <span class="arrow" aria-hidden="true">→</span></a>
      </article>

      <article class="b-card b-card--7 reveal" style="--delay:80ms">
        <span class="b-card-icon b-card-icon--teal">{svg("shield", 20)}</span>
        <h3>Expansion packs with house rules.</h3>
        <p>Expansions bundle related ids, add listing slots and carry binding rules the assistant must follow — like always offering Playwright MCP alongside a design skill so the result gets checked in a real browser.</p>
        <div class="cap-meter" aria-hidden="true">
          <span class="cap-seg cap-seg--base">BASE 100</span>
          <span class="cap-seg cap-seg--pack">+ DESIGN 100</span>
          <span class="cap-seg cap-seg--pack2">+ GAME 100</span>
        </div>
        <div class="cap-total"><span>Listing capacity with the two shipped packs</span><b>300 slots</b></div>
        <a class="b-card-tag" href="docs/expansions.html">Browse expansions &amp; rules <span class="arrow" aria-hidden="true">→</span></a>
      </article>

      <article class="b-card reveal">
        <span class="b-card-icon b-card-icon--teal">{svg("key", 20)}</span>
        <h3>Keys stay in your shell.</h3>
        <p>The Vault stores env-var <em>names</em>, never secrets. Set the variable your shell owns, restart your tool and re-run the health check.</p>
        <div class="kw-row" aria-hidden="true">
          <span class="kw kw--hot">UNIX_VAULT_&lt;ID&gt;_KEY</span><span class="kw">never stored</span>
        </div>
        <a class="b-card-tag" href="docs/api-keys.html">API keys guide <span class="arrow" aria-hidden="true">→</span></a>
      </article>

      <article class="b-card reveal" style="--delay:70ms">
        <span class="b-card-icon">{svg("clock", 20)}</span>
        <h3>Downloaded, prepared, ready to run.</h3>
        <p>Repos are cloned, their dependencies installed (npm, pnpm, yarn, uv or pip) and <code>npx</code> MCP packages prefetched into the npm cache. Missing companion apps (Blender, Unity Hub, Godot, Figma…) are offered with <code>winget</code>, and every install writes a resumable Markdown session.</p>
        <div class="session-snip" aria-hidden="true">
          <div class="h"># Session 20261224-101500</div>
          <div><span class="k">project:</span> dark portfolio for a 3D artist</div>
          <div><span class="k">plugins:</span> playwright-mcp, taste-skill</div>
          <div><span class="t">## Plan</span></div>
          <div>- [ ] build the hero at 1440 / 768 / 390</div>
        </div>
        <a class="b-card-tag" href="docs/sessions.html">Sessions &amp; resume <span class="arrow" aria-hidden="true">→</span></a>
      </article>

      <article class="b-card reveal" style="--delay:140ms">
        <span class="b-card-icon b-card-icon--blue">{svg("terminal", 20)}</span>
        <h3>Stdlib Python. Static site.</h3>
        <p>One <code>vault.py</code> with zero dependencies powers the CLI, installer and tests. This site ships hand-written HTML, CSS and vanilla JS — no frameworks, no trackers.</p>
        <div class="kw-row" aria-hidden="true">
          <span class="kw">python vault.py validate</span><span class="kw kw--hot">OK · 91 entries</span>
        </div>
        <a class="b-card-tag" href="docs/cli.html">CLI reference <span class="arrow" aria-hidden="true">→</span></a>
      </article>
    </div>

    <div class="trust-strip reveal" style="--delay:120ms">
      <div class="trust-item">{svg("lock", 20)}<div><b>No telemetry, no accounts</b><span>Everything is plain text inside one folder you own and can read.</span></div></div>
      <div class="trust-item">{svg("shield", 20)}<div><b>Secrets never stored</b><span>Registry, sessions, backups and chat only ever mention env-var names.</span></div></div>
      <div class="trust-item">{svg("github", 20)}<div><b>MIT licensed</b><span>Fork the catalog, the protocol and the site. PRs and ideas welcome.</span></div></div>
      <div class="trust-item">{svg("zap", 20)}<div><b>Deterministic by design</b><span>Same description, same picks — every screen and suggestion is testable.</span></div></div>
    </div>
  </div>
</section>'''


def workflow():
    return f'''<section class="section section--tight" id="workflow">
  <div class="container">
    <div class="section-head">
      <div class="reveal">
        <span class="eyebrow eyebrow--teal"><span class="dot"></span> How it works</span>
        <h2 class="section-title">From idea to installed<br>stack in four moves.</h2>
      </div>
      <p class="section-sub reveal" style="--delay:90ms">The whole flow happens in conversation. No terminal required, no hidden state, no installs until you explicitly confirm the selection.</p>
    </div>
    <div class="steps">
      <div class="step reveal">
        <span class="step-ghost" aria-hidden="true">01</span>
        <span class="step-no">ACTIVATE</span>
        <h3>Open the Vault</h3>
        <p>Type <code>AUV</code> in any loaded session. The assistant prints the Main Menu itself and enters state <code>MAIN</code>, even mid-task.</p>
        <div class="step-code"><span class="tok tok--accent">AUV</span><span>→</span><span class="tok">S01</span></div>
      </div>
      <div class="step reveal" style="--delay:80ms">
        <span class="step-ghost" aria-hidden="true">02</span>
        <span class="step-no">CHOOSE</span>
        <h3>Describe or pick</h3>
        <p>Ask for suggestions in plain words, or search and toggle numbered entries by hand. Picks wear a <code>✅</code> and stay across searches.</p>
        <div class="step-code"><span class="tok">1</span><span class="tok">1</span><span class="tok">describe project</span></div>
      </div>
      <div class="step reveal" style="--delay:160ms">
        <span class="step-ghost" aria-hidden="true">03</span>
        <span class="step-no">INSTALL</span>
        <h3>Refine and seal it</h3>
        <p>The Selected loop repeats — add more, remove some, send a custom message — until you reply <code>1.) Let’s start working!</code>.</p>
        <div class="step-code"><span class="tok tok--accent">1.) Let’s start working!</span></div>
      </div>
      <div class="step reveal" style="--delay:240ms">
        <span class="step-ghost" aria-hidden="true">04</span>
        <span class="step-no">REMEMBER</span>
        <h3>Keep the plan</h3>
        <p>Sources land in <code>plugins/downloaded/</code> with their dependencies prepared, missing companion apps are offered via <code>winget</code> at S41, registry JSON goes to <code>plugins/database/</code>, health is checked and a session file is saved.</p>
        <div class="step-code"><span class="tok tok--teal">sessions/…md</span><span class="tok">health ✓</span></div>
      </div>
    </div>
  </div>
</section>'''


def simulator():
    return f'''<section class="section" id="simulator">
  <div class="container console-grid">
    <div class="console-copy reveal">
      <span class="eyebrow eyebrow--teal"><span class="dot"></span> Live simulator</span>
      <h2 class="section-title">Drive the real menu.<br>Nothing to install.</h2>
      <p>This is a faithful, browser-only mirror of the scripted protocol. It boots at <code>AUV</code>, uses a copy of the real 91-entry catalog and runs the actual <code>suggest()</code> rules — tokenising, stop words, fallback picks and expansion bindings. When a cart includes MCPs that need companion apps, it shows the S41 prompt first — always listing them, because the browser cannot inspect your machine.</p>
      <ul class="console-points">
        <li><span class="tick">{svg("check", 11)}</span><span>Start a project, browse, search, open Settings and try a backup or reset.</span></li>
        <li><span class="tick">{svg("check", 11)}</span><span>Type replies or tap the suggestion chips; numbers toggle picks, <code>s</code> searches, <code>d</code> is done.</span></li>
        <li><span class="tick">{svg("check", 11)}</span><span>Try <code>1 → 1 →</code> “a dark portfolio site for a 3D artist with Blender renders”, then answer the S41 apps prompt with <code>y</code> or <code>n</code>.</span></li>
        <li><span class="tick">{svg("check", 11)}</span><span>Say <code>AUV</code> at any time to jump back to the Main Menu.</span></li>
      </ul>
      <p class="console-note">Demo only: the installer is simplified, simulated app installs list missing apps without detecting them, and nothing is written to disk. The real Vault is <code>vault.py</code> + <code>agent.md</code> in the repository.</p>
    </div>
    <div class="chat-window reveal" style="--delay:100ms">
      <div class="chat-head">
        <span class="chat-dots" aria-hidden="true"><i></i><i></i><i></i></span>
        <span class="chat-title">unix-vault — chat</span>
        <span class="chat-mode"><i></i> Scripted protocol</span>
      </div>
      <div class="chat-body" id="sim-chat" data-logo="assets/img/logo-mark.svg" role="log" aria-live="polite" aria-label="Unix Vault chat simulator"></div>
      <div class="chat-foot">
        <div class="sim-chips" id="sim-chips"></div>
        <form class="sim-bar" id="sim-form" autocomplete="off">
          <span aria-hidden="true">›</span>
          <label class="sr-only" for="sim-input" style="position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)">Reply to Unix Vault</label>
          <input id="sim-input" name="reply" type="text" placeholder="Pick 1-10 or q…" aria-label="Reply to Unix Vault">
          <button class="sim-btn" type="submit" aria-label="Send reply">{svg("send", 15)}</button>
        </form>
      </div>
    </div>
  </div>
</section>'''


def catalog():
    return f'''<section class="section" id="catalog">
  <div class="container">
    <div class="section-head">
      <div class="reveal">
        <span class="eyebrow"><span class="dot"></span> The catalog</span>
        <h2 class="section-title">91 curated tools.<br>One pipe-separated file.</h2>
      </div>
      <p class="section-sub reveal" style="--delay:90ms">Every card below is generated from the repository’s real <code>plugins.txt</code>. Search by name, description or id, or filter by type. This is the same catalog the picker and suggestions use.</p>
    </div>
    <div class="catalog-panel reveal">
      <div class="catalog-toolbar">
        <div class="search-box">
          {svg("search", 17)}
          <label for="catalog-search" style="position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)">Search the catalog</label>
          <input id="catalog-search" type="search" placeholder="Search browser, memory, design, 3d…" autocomplete="off">
        </div>
        <div class="filter-tabs" role="group" aria-label="Filter by type">
          <button class="filter-tab is-active" type="button" data-filter="all" aria-pressed="true">All <b>91</b></button>
          <button class="filter-tab" type="button" data-filter="mcp" aria-pressed="false">MCP <b>28</b></button>
          <button class="filter-tab" type="button" data-filter="skill" aria-pressed="false">Skills <b>18</b></button>
          <button class="filter-tab" type="button" data-filter="plugin" aria-pressed="false">Plugins <b>29</b></button>
          <button class="filter-tab" type="button" data-filter="agent" aria-pressed="false">Agents <b>16</b></button>
        </div>
      </div>
      <div class="catalog-meta">
        <span id="catalog-count">Showing 12 of 91 entries</span>
        <span class="live"><i></i> Live copy of plugins.txt · <span id="catalog-total">91</span> entries</span>
      </div>
      <div class="catalog-grid" id="catalog-grid"></div>
      <div class="catalog-foot">
        <p>In the real Vault the same list becomes numbered picker lines (S02), verbatim in catalog order. Found a missing tool? Open a PR against <code>plugins.txt</code>.</p>
        <button class="btn btn--ghost btn--sm" id="catalog-more" type="button">Show more →</button>
      </div>
    </div>
  </div>
</section>'''


def learn_teaser():
    tiles = "".join(
        f'<a href="learn/{m["file"]}"><span class="mno">{m["num"]:02d}</span><span class="mname">{m["title"]}</span><span class="mrange">{m["lo"]}–{m["hi"]}</span></a>'
        for m in MODULES
    )
    return f'''<section class="section" id="learn">
  <div class="container">
    <div class="learn-panel reveal">
      <div>
        <span class="eyebrow"><span class="dot"></span> The Unix Vault course</span>
        <h2 class="section-title">100 lessons.<br>From first AUV<br>to capstone.</h2>
        <p class="lead">A complete, scrollable course in ten modules. Every numbered lesson includes a goal, a plain-language explanation, a hands-on tutorial, a “how it works” box and a checkpoint — with progress saved in your browser.</p>
        <div class="learn-stats">
          <div class="learn-stat"><b>100</b><span>Lessons</span></div>
          <div class="learn-stat"><b>10</b><span>Modules</span></div>
          <div class="learn-stat"><b>4</b><span>Parts per lesson</span></div>
          <div class="learn-stat"><b>0</b><span>Sign-ups</span></div>
        </div>
        <div class="hero-actions">
          <a class="btn btn--primary" href="learn/index.html">Open the lesson plan <span class="arrow" aria-hidden="true">→</span></a>
          <a class="btn btn--ghost" href="learn/module-01-orientation.html#lesson-1">Start Lesson 1</a>
        </div>
      </div>
      <div class="module-map" aria-label="Course modules">
        {tiles}
      </div>
    </div>
  </div>
</section>'''


def faq():
    items = []
    for i, (q, a) in enumerate(FAQ, 1):
        items.append(
            f'''<div class="faq-item">
  <button class="faq-q" type="button" aria-expanded="false" aria-controls="faq-a-{i}" id="faq-q-{i}"><span class="qno">{i:02d}</span><span>{q}</span><span class="qicon" aria-hidden="true"></span></button>
  <div class="faq-a" id="faq-a-{i}" role="region" aria-labelledby="faq-q-{i}"><div class="faq-a-inner">{a}</div></div>
</div>'''
        )
    return f'''<section class="section" id="faq">
  <div class="container faq-wrap">
    <div class="faq-intro reveal">
      <span class="eyebrow"><span class="dot"></span> FAQ</span>
      <h2 class="section-title">Twenty questions,<br>straight answers.</h2>
      <p>Short, honest answers about activation, suggestions, keys, files and the course — with links to the page that goes deeper. Still stuck? Open an issue on GitHub.</p>
      <div class="faq-count"><b>20</b> answers · chat, CLI, keys, files &amp; course</div>
    </div>
    <div class="faq-list reveal" style="--delay:90ms">
      {''.join(items)}
    </div>
  </div>
</section>'''


def cta():
    return f'''<section class="section section--tight" id="get-started">
  <div class="container">
    <div class="cta-band reveal">
      <span class="eyebrow"><span class="dot"></span> Ready when you are</span>
      <h2>Unseal your next<br>AI stack.</h2>
      <p>Clone the repository, load the three instruction files into your session and type <code>AUV</code>. Or start with the simulator above and learn the rest in the 100-lesson course.</p>
      <div class="cta-actions">
        <a class="btn btn--primary btn--lg" href="{REPO}" target="_blank" rel="noopener">{svg("github", 18)} View on GitHub <span class="arrow arrow--up" aria-hidden="true">↗</span></a>
        <a class="btn btn--ghost btn--lg" href="docs/quickstart.html">Read the quickstart <span class="arrow" aria-hidden="true">→</span></a>
      </div>
      <div class="cmd-pill">
        <span class="dollar" aria-hidden="true">$</span>
        <code>git clone https://github.com/larppear67-alt/Unix-Vault.git</code>
        <button type="button" data-copy-repo>Copy</button>
      </div>
    </div>
  </div>
</section>'''


def body():
    return (
        hero() + ticker() + features() + workflow() + simulator() + catalog() + learn_teaser() + faq() + cta()
    )


def build():
    html = page(
        title="",
        description="Unix Vault is an open-source, local-first catalog and installer for AI tooling — 91 MCP servers, skills, plugins and agents, driven by a strict chat protocol, a stdlib Python CLI and plain text files.",
        prefix="",
        active="home",
        body=body(),
        scripts='<script src="assets/js/catalog-data.js"></script>',
    )
    (SITE / "index.html").write_text(html, encoding="utf-8")
    return "index.html"
