"""Documentation content for the Unix Vault website.

Each page: slug, nav, eyebrow, title, lede, read (minutes), sections (HTML), optional updated.
The build script derives the table of contents from <h2> headings and renders every page
into site/docs/<slug>.html.
"""
from htmlkit import code, table, callout, cards, esc

REPO = "https://github.com/larppear67-alt/Unix-Vault"

DOCS = []


def doc(**kwargs):
    DOCS.append(kwargs)


# --------------------------------------------------------------------------- 1
doc(
    slug="index",
    nav="Overview",
    group="Start here",
    eyebrow="Documentation",
    title="Unix Vault, explained from zero",
    lede="Unix Vault is a local catalog and installer for AI tooling — MCP servers, skills, plugins and agents. It presents itself as a strict, scripted chat menu, a terminal CLI and a web page. These docs take you from first activation to advanced maintenance.",
    read=6,
    body=(
        "<h2>What Unix Vault is</h2>"
        "<p>Unix Vault is a folder that holds a curated catalog of AI tools, an installer, and a set of rules that tell an AI assistant how to be the Vault's interface. You talk to it in chat: say <code>AUV</code> (short for <code>Activate Unix Vault</code>), and the assistant prints the Main Menu itself, then waits for your number.</p>"
        "<p>Nothing is installed until you confirm a selection. When you do, the Vault offers missing companion apps (S41), downloads or records each entry, prepares its dependencies (npm/pnpm/yarn, uv or pip, and an npm cache prefetch for <code>npx</code> MCPs), writes a registry file, checks MCP health, saves a session plan and asks what you are building first.</p>"
        + table(
            ["Face", "Where it lives", "Best for"],
            [
                ["<strong>Chat interface</strong>", "<code>agent.md</code>, <code>rules.md</code>, <code>skill.md</code>", "Activating the Vault inside an AI session with <code>AUV</code> — no terminal"],
                ["<strong>Terminal CLI</strong>", "<code>vault.py</code> (stdlib only)", "Direct commands: validate, sync, install, connect, backup"],
                ["<strong>Web app page</strong>", "<code>integration/</code>, served at <code>/vault</code>", "Clicking through the same menu in a browser"],
            ],
        )
        + "<h2>What is in the catalog</h2>"
        "<p>The master catalog has <strong>91 entries</strong>, kept in <code>plugins.txt</code>. Every entry has an id, a type, a name, a source and a one-line description.</p>"
        + table(
            ["Type", "Count", "Examples"],
            [
                ["<code>plugin</code>", "29", "Repomix, claude-mem, Spec Kit, OpenViking"],
                ["<code>mcp</code>", "28", "Playwright MCP, GitHub MCP, Context7, Figma Context"],
                ["<code>skill</code>", "18", "TasteSkill, Impeccable, Superpowers, Planning with files"],
                ["<code>agent</code>", "16", "OpenCode, Codex, Claude Code, OpenClaw"],
            ],
        )
        + callout("info", "One catalog, four tool types.", "A <strong>skill</strong> teaches a workflow, an <strong>MCP</strong> connects a tool over the Model Context Protocol, a <strong>plugin</strong> plugs features into an agent, and an <strong>agent</strong> is a full coding assistant harness.")
        + "<h2>Start with one of these</h2>"
        + cards(
            [
                ("5 minutes", "Quickstart", "Activate the Vault, get suggestions and complete your first install.", "quickstart.html"),
                ("The contract", "Chat protocol", "Triggers, exact templates, state machine and whitespace rules.", "chat-protocol.html"),
                ("Under the hood", "How it works", "Catalog, picker, installer, registry, sessions and expansions.", "how-it-works.html"),
                ("Slow path", "The 100-lesson course", "A structured lesson plan with tutorials, explanations and checkpoints.", "../learn/index.html"),
            ]
        )
        + "<h2>What you need</h2>"
        "<ul>"
        "<li><strong>Chat</strong>: an AI assistant that has read <code>agent.md</code>, <code>rules.md</code> and <code>skill.md</code>. No Python knowledge needed.</li>"
        "<li><strong>Python routes</strong>: Python 3.10+ (CI runs 3.12); <code>vault.py</code> uses only the standard library. Git is needed to clone GitHub-sourced entries.</li>"
        "<li><strong>Time</strong>: a first chat install takes a couple of minutes; the full course takes a weekend.</li>"
        "</ul>"
        + "<h2>The project</h2>"
        f'<p>Unix Vault is open source under the MIT license. The canonical repository is <a href="{REPO}" target="_blank" rel="noopener">{REPO.replace("https://", "")}</a>. Issues, ideas and pull requests are welcome.</p>'
    ),
)

# --------------------------------------------------------------------------- 2
doc(
    slug="installation",
    nav="Installation",
    group="Start here",
    eyebrow="Start here · 01",
    title="Installation and first launch",
    lede="Unix Vault is a folder, not a service. Get the repo, confirm the files, decide how you want to open it — in chat, in a terminal, or in the web app — and run one validation command.",
    read=6,
    body=(
        "<h2>Get the files</h2>"
        "<p>Clone the repository or download the ZIP from GitHub and extract it to a folder you can remember.</p>"
        + code(
            """git clone https://github.com/larppear67-alt/Unix-Vault.git
cd Unix-Vault"""
        )
        + "<p>The default location expected by the web app fallback is <code>~/Downloads/Unix Vault</code>. The repo works from any folder; set <code>UNIX_VAULT_HOME</code> if the web app should use a different one.</p>"
        + code(
            """# Windows PowerShell — point the web app at a custom folder
setx UNIX_VAULT_HOME "D:\\Tools\\Unix Vault"

# macOS / Linux
export UNIX_VAULT_HOME="$HOME/tools/unix-vault\""""
        )
        + "<h2>Check what you have</h2>"
        "<p>These are the files that matter before your first launch:</p>"
        + table(
            ["Path", "Why it matters"],
            [
                ["<code>plugins.txt</code>", "The master catalog. Every picker line and suggestion comes from here."],
                ["<code>vault.py</code>", "The installer, CLI and terminal menu. Standard library only."],
                ["<code>agent.md</code>", "The strict S01–S41 chat protocol — the AI reads this."],
                ["<code>rules.md</code> / <code>skill.md</code>", "Binding rules and the injectable skill card."],
                ["<code>expansions/expansion database/</code>", "The two shipped packs: AI Design Studio and Game &amp; 3D Builder."],
                ["<code>vault.json</code>", "Configuration: paths, catalogs, version, name."],
            ],
        )
        + "<h2>Verify the installation</h2>"
        "<p>From the Unix Vault folder, run the validator. It checks catalog ids, types, duplicates, registry entries and expansion ids in one pass.</p>"
        + code("python vault.py validate")
        + code("Validation: OK (91 entries)")
        + callout("tip", "You should see 91 entries.", "If the count differs, you may have added, removed or imported entries — that is normal. Only <code>problem(s)</code> lines mean something is wrong. See <a href=\"troubleshooting.html\">Troubleshooting</a>.")
        + "<h2>Choose how to open it</h2>"
        "<h3>Option A — Chat (recommended)</h3>"
        "<p>Make sure your AI session has loaded <code>agent.md</code>, <code>rules.md</code> and <code>skill.md</code>, then type:</p>"
        + code("AUV")
        + "<p>The assistant should answer with the S01 Main Menu starting <code>🧰 Unix Vault activated.</code> — never a terminal command. If it does not, paste the three files into its context or re-read the <a href=\"chat-protocol.html\">chat protocol</a>.</p>"
        + "<h3>Option B — Terminal</h3>"
        + code("python vault.py            # opens the interactive 1-10 menu")
        + "<h3>Option C — Web app</h3>"
        + "<p>Serve the app that bundles the <code>integration/</code> folder and open <code>/vault</code>. The page resolves its home folder in this order: <code>UNIX_VAULT_HOME</code> → <code>DATA_DIR/vault</code> (when <code>DATA_DIR</code> is set) → <code>~/Downloads/Unix Vault</code> → <code>DATA_DIR/vault</code>.</p>"
        + "<h2>Optional: keep installs out of your real vault</h2>"
        "<p>When you experiment with installs, imports, backups or resets, use a disposable copy of the folder. For the web app, point <code>UNIX_VAULT_HOME</code> at the copy. The CLI always uses the folder that contains <code>vault.py</code>, so copy the folder and run <code>python vault.py</code> from inside the copy for a terminal sandbox.</p>"
        + code(
            """# Windows: clone a disposable test home
xcopy /E /I "C:\\Users\\you\\Downloads\\Unix Vault" "%TEMP%\\vault-test-home\""""
        )
        + "<h2>What happens on first use</h2>"
        "<ul>"
        "<li>Folders such as <code>plugins/downloaded/</code>, <code>plugins/database/</code>, <code>plugins/cache/</code>, <code>sessions/</code>, <code>backups/</code> and <code>exports/</code> are created when needed.</li>"
        "<li>Installing a GitHub entry needs <code>git</code> on <code>PATH</code>, then its dependencies are prepared (npm/pnpm/yarn, uv or pip) so the clone is ready to run. <code>npx</code> command MCPs are prefetched into the npm cache; other commands are recorded, not executed.</li>"
        "<li>Optional companion apps (Blender, Roblox Studio, Unity Hub, Epic Games Launcher, Godot, Figma, Chrome) and toolchains (<code>node</code>, <code>uv</code>, <code>python</code>, <code>docker</code>, <code>deno</code>, <code>bun</code>) are detected on your machine and offered for installation with <code>winget</code> (S41) before the install runs.</li>"
        "<li>Nothing is downloaded or installed until you choose <code>1.) Let's start working!</code> (or confirm a resumed session with <code>y</code>).</li>"
        "</ul>"
    ),
)

# --------------------------------------------------------------------------- 3
doc(
    slug="quickstart",
    nav="Quickstart",
    group="Start here",
    eyebrow="Start here · 02",
    title="Your first Vault project in five minutes",
    lede="One chat session, one activation, one suggestion round, one install. Follow the exact replies and the Vault will handle the rest — files, registry, health check and the saved session plan.",
    read=5,
    body=(
        "<h2>The short version</h2>"
        + code(
            """You:  AUV
AI:   🧰 Unix Vault activated.  (S01 Main Menu)
You:  1
AI:   What plugins / MCPs would you like to work with?  (S02 picker)
You:  1
AI:   Describe your project (a long prompt is fine):  (S04)
You:  A dark-themed portfolio site for a 3D artist,
      with Blender renders and a contact form.
AI:   Based on your project, I suggest:  (S05)
      ...
      Selected:
      ...
       1.) Let's start working!
       2.) Add more
       3.) Remove some
       4.) Custom message
You:  1
AI:   Companion apps for this setup:  (S41 — only if an app is missing)
       - Blender · drives a running Blender scene · winget id BlenderFoundation.Blender
       - Node.js LTS · runs npx / node MCP servers · winget id OpenJS.NodeJS.LTS

      Install them now with winget? (y/n)
You:  y
AI:   📦 Installing from Unix Vault...  (S07)
       ✅ ...
      Health check: 4 ok, 0 pending
      Session saved: sessions/20261224-093012-a-dark-themed-portfolio.md

      What are we building first?"""
        )
        + "<h2>Step 1 — Activate</h2>"
        "<p>Type <code>AUV</code> — or <code>Activate Unix Vault</code>, <code>open Unix Vault</code>, <code>/vault</code>. The AI prints the Main Menu itself. This works from any conversation state, including mid-task.</p>"
        + callout("warn", "No terminal needed.", "If an assistant tells you to run <code>python vault.py</code> instead of typing the menu, it has broken the protocol. Say <code>AUV</code> again or reload <code>agent.md</code>.")
        + "<h2>Step 2 — Start a project</h2>"
        "<p>Reply <code>1</code>. You get the picker with <code>1.) ✨ AI will suggest</code> first, then every catalog entry numbered from <code>2.)</code>. The footer shows the controls: <code>s.) Search</code>, <code>d.) Done</code>, <code>b.) Back</code>.</p>"
        + "<h2>Step 3 — Let AI suggest</h2>"
        "<p>Reply <code>1</code> again. The Vault asks you to describe your project. A long, specific description works best: mention the kind of deliverable, the tools, the platform, and any domain words you care about (for example <em>browser, blender, design, database, research</em>). Two-letter or three-character tokens such as <code>3d</code>, <code>ui</code>, <code>ux</code>, <code>me</code> and <code>it</code> are dropped before scoring, so write the longer form (<code>blender</code>, <code>renders</code>, <code>interface</code>).</p>"
        + "<p>The suggestion screen starts with up to six scored picks (or six fallback defaults when nothing scores); binding expansion rules can then append extra picks. Each line ends with either <code>matches: word, word</code> or <code>popular default</code> — the latter also appears on rule extras with no matched word. The binding rules of every expansion are listed underneath, and the final picks are carried on to <code>Selected:</code>.</p>"
        + "<h2>Step 4 — Work the Selected loop</h2>"
        "<p>Every suggestion or manual selection lands on the <code>Selected:</code> screen. It repeats until you choose <code>1.) Let's start working!</code> — so you can refine first:</p>"
        + table(
            ["Reply", "What happens"],
            [
                ["<code>1</code>", "Check for missing companion apps (S41 if any), then install the selection, prepare dependencies, run health checks, write the session file, show S07."],
                ["<code>2</code>", "Back to the picker with your picks marked <code>✅</code>."],
                ["<code>3</code>", "Remove some — answer with positions such as <code>2</code> or <code>1, 3</code>."],
                ["<code>4</code>", "Custom message — reply with additional words; they are appended to the original description, the Vault recomputes, prints <code>Re-suggested from your message.</code> and shows the new S05."],
            ],
        )
        + "<h2>Step 5 — Install</h2>"
        "<p>Reply <code>1</code>. If a picked MCP needs a companion app that isn't installed, the Vault first sends S41 listing each app and its <code>winget</code> id; reply <code>y</code> to install them, or anything else to skip. Then it mirrors <code>vault.py</code>: GitHub sources are shallow-cloned and their dependencies prepared (npm/pnpm/yarn, uv or pip), <code>npx</code> command MCPs are prefetched into the npm cache, other commands and URLs get a marker file, external sources get a source note, every entry receives a registry JSON file, and every entry gets a health check (MCPs probe their URL or command; other types check that their folder is non-empty). Lines read <code>✅ … installed</code>, <code>⏸ … needs a key -&gt; env var …</code> or <code>❌ … failed</code>.</p>"
        + "<p>A session file is saved under <code>sessions/</code>, and the assistant asks <strong>What are we building first?</strong> From there you are back in normal conversation — the Vault returns the next time you say <code>AUV</code>.</p>"
        + "<h2>Try the other menu options</h2>"
        + cards(
            [
                ("Option 3", "Browse catalog", "Print all 91 entries with ids in one screen.", "picker.html"),
                ("Option 4", "Settings", "Manage expansions, catalog entries, installed plugins, keys, backups.", "settings.html"),
                ("Option 7", "Search plugins", "Find entries by name, description, id or type.", "cheatsheet.html"),
                ("Option 10", "Close vault", "Print <code>Vault closed.</code> and return to normal chat.", "chat-protocol.html"),
            ]
        )
        + callout("tip", "Prefer a guided path?", "The <a href=\"../learn/index.html\">100-lesson course</a> walks through every single screen and edge case, starting with a first activation in Lesson 1.")
    ),
)

# --------------------------------------------------------------------------- 4
doc(
    slug="chat-protocol",
    nav="Chat protocol",
    group="Start here",
    eyebrow="Start here · 03",
    title="The strict chat protocol",
    lede="agent.md is a contract: 41 numbered screens, exact text templates, one screen per message, and a reply table for every state. This page explains how the assistant and the user cooperate — and why whitespace is content.",
    read=9,
    body=(
        "<h2>Triggers</h2>"
        "<p>When a user message is one of these — case-insensitive, ignoring surrounding punctuation and spaces — the assistant sends <strong>S01</strong> exactly and state becomes <code>MAIN</code>:</p>"
        + code(
            """Activate Unix Vault
Activate the Unix Vault
AUV
Open Unix Vault
/vault"""
        )
        + "<p>The trigger works from any state: mid-project, after closing, even while another menu is open. The Vault always comes back at the top.</p>"
        + "<h2>The twelve contract rules</h2>"
        "<ol>"
        "<li><strong>You are the interface.</strong> The assistant prints the menus as chat text. It never opens a terminal, never runs <code>vault.py</code> for the menu, never tells the user to type in a terminal, and never calls the menus a terminal.</li>"
        "<li><strong>Exact template.</strong> Copy the screen text byte for byte: emoji, symbols, leading spaces, multiple spaces, numbering, blank lines and punctuation. Fill only <code>&lt;placeholders&gt;</code>.</li>"
        "<li><strong>One screen per message.</strong> No greeting, summary, explanation, markdown, code fence, bold or heading around it. Then stop and wait.</li>"
        "<li><strong>Whitespace is content.</strong> Never collapse, trim or re-indent spaces. <code>⚙️&nbsp;&nbsp;Settings</code> has two spaces. The picker footer has three spaces between controls. Picker lines start with one space — or <code>✅ </code> when picked.</li>"
        "<li><strong>Stay in state.</strong> The state is the last screen sent. Follow that screen's reply table for the next user message.</li>"
        "<li><strong>Never answer for the user.</strong> Print a prompt and wait. Never skip a step or fill a value the user has not given.</li>"
        "<li><strong>Invalid replies.</strong> Re-send the same screen with its error line (for example <code>Pick 1-4.</code>). Prompt screens are re-sent unchanged.</li>"
        "<li><strong>Silent work stays silent.</strong> Installing, writing files, saving sessions and validating happen behind the screens. Never expose tool calls or explain failures inside the UI.</li>"
        "<li><strong>Scoped to AI tooling.</strong> Unix Vault is only about AI MCP servers, skills, plugins and agents. Never bring in unrelated projects or host-app features.</li>"
        "<li><strong>No secrets.</strong> Never print, ask for or store real keys or tokens. Show only environment variable names.</li>"
        "<li><strong>The Selected loop repeats.</strong> Install only after the user replies <code>1</code> on the Selected screen. <code>2</code>, <code>3</code> and <code>4</code> return to the picker or prompts.</li>"
        "</ol>"
        + callout("warn", "Whitespace hotspots", "<code>⚙️&nbsp;&nbsp;Settings</code> has two spaces after the emoji · the eight spaces before the picker footer's parenthetical · three spaces between picker footer groups · two spaces between actions in S22 and S39. When in doubt, copy from the template in <code>agent.md</code>, not from memory.")
        + "<h2>States at a glance</h2>"
        + table(
            ["State", "Last screen", "What the next message means"],
            [
                ["<code>MAIN</code>", "S01", "Main menu choice 1–10 or q."],
                ["<code>PICKER</code>", "S02", "Toggle a number, s search, d done, b back."],
                ["<code>PICKER_SEARCH</code>", "S03", "Search text; S02 shows matches."],
                ["<code>SUGGEST_PROMPT</code>", "S04", "Project description; leads to S05."],
                ["<code>SELECTED</code>", "S05 / S06", "1 install, 2 add more, 3 remove some, 4 custom message."],
                ["<code>SELECTED_REMOVE</code>", "S06R", "Numbers to drop from Selected."],
                ["<code>SELECTED_CUSTOM</code>", "S06C", "Message appended to the description; re-suggests."],
                ["<code>SETTINGS</code>", "S16", "Settings choice 1–10 or b."],
                ["<code>EXP_*</code>, <code>ADD_*</code>, <code>EDIT_*</code>, etc.", "S17–S40", "One field or choice per screen, back to S16 with a result line."],
                ["<code>DONE</code> / <code>OFF</code>", "S07 / S08", "Normal conversation resumes until the next trigger."],
            ],
        )
        + "<h2>Three complete screen examples</h2>"
        "<p>These are the three most important templates. Notice the spaces and blank lines.</p>"
        + code(
            """🧰 Unix Vault activated.

Hello User!
What are we working with?

 1.) Start a project        (pick plugins / skills / MCPs)
 2.) Resume last session
 3.) Browse catalog
 4.) Settings
 5.) Import setup
 6.) Export / share setup
 7.) Search plugins
 8.) Help
 9.) Update catalog
10.) Close vault"""
        )
        + code(
            """⚙️  Settings
 1.) Add expansion
 2.) Edit expansion
 3.) Remove expansion
 4.) Add plugins
 5.) Remove plugins
 6.) Enable / disable plugins
 7.) API keys & tokens
 8.) Health check
 9.) View installed
10.) Backup / restore / reset
 b.) Back"""
        )
        + code(
            """📦 Installing from Unix Vault...

 ✅ Playwright MCP · mcp · installed
 ⏸ GitHub MCP · mcp · needs a key -> env var UNIX_VAULT_GITHUB_MCP_KEY

Health check: 1 ok, 1 pending
Session saved: sessions/20261224-101500-a-dark-themed-portfolio.md

What are we building first?"""
        )
        + "<h2>Where the protocol lives</h2>"
        + table(
            ["File", "Role"],
            [
                ["<code>agent.md</code>", "The 41-screen contract: templates, fill rules, error lines, reply tables, suggestion algorithm, companion-app check and installer mirror."],
                ["<code>rules.md</code>", "Binding rules 1–13; rules 7–13 make the chat interface non-negotiable."],
                ["<code>skill.md</code>", "The <code>unix-vault</code> skill card describing when to activate and the first steps."],
            ],
        )
        + "<p>All three are injected into a session at start. The host app stores byte-identical seed copies of these three files in <code>vault_seed/</code> (its catalog and expansion seeds are snapshots, not byte-identical). See <a href=\"screens.html\">Screen reference</a> for every S-number or <a href=\"../learn/index.html\">the course</a> to practise the edge cases.</p>"
    ),
)

# --------------------------------------------------------------------------- 5
doc(
    slug="how-it-works",
    nav="How it works",
    group="How it works",
    eyebrow="Core concepts · 01",
    title="How it works, end to end",
    lede="From a line in plugins.txt to a session file with a checklist: follow the data through the catalog, the picker, the installer, the registry, health checks and the expansion system.",
    read=10,
    body=(
        "<h2>The big picture</h2>"
        + code(
            """plugins.txt  ──►  picker / suggestions  ──►  Selected list  ──►  1.) Let's start working!
     │                                                                       │
     ├──► plugin list.txt / skill list.txt / mcp list.txt                   ▼
     │                                                       plugins/downloaded/<id>/
expansions/expansion database/*.txt  ──► capacity + rules   plugins/database/<id>.json
                                                             sessions/<timestamp>-<slug>.md""".replace("──►", "──▶").replace("│", "│").replace("▼", "▼")
        )
        + "<p>Everything is plain text on disk. <code>plugins.txt</code> is the master catalog; the per-type list files are generated views; <code>plugins/database/</code> is the registry of what is installed; <code>sessions/</code> holds a Markdown plan for each install or resume.</p>"
        + "<h2>1 — Catalog</h2>"
        "<p>Each non-comment line of <code>plugins.txt</code> has exactly five <code>|</code>-separated fields: <code>id | type | name | source | what it does</code>. The parser checks that ids are unique lowercase kebab-case and that the type is one of <code>skill</code>, <code>mcp</code>, <code>plugin</code>, <code>agent</code>. Catalog order is preserved everywhere: the picker, Browse and Search all show entries in this order.</p>"
        + "<h2>2 — Listing capacity and expansions</h2>"
        "<p>The picker can show <code>100 + sum(expansion capacities)</code> entries. The base allowance is 100; the two shipped expansions add 100 each, giving a current capacity of <strong>300</strong>. With 91 catalog entries the picker currently lists all 91. Capacity <code>0</code> lets a pack bundle ids without raising the limit.</p>"
        + "<h2>3 — Choosing tools</h2>"
        "<p>There are two ways into the <code>Selected</code> list:</p>"
        "<ul>"
        "<li><strong>Manual picker (S02):</strong> reply with numbers to toggle picks (marked <code>✅</code>), search with <code>s</code>, finish with <code>d</code>.</li>"
        "<li><strong>AI will suggest (S04 → S05):</strong> describe the project; the deterministic keyword ranker scores all 91 entries in <code>name + description + type + source</code>, selects up to six scored (or fallback) picks with reasons, then applies binding expansion rules that can append extra picks.</li>"
        "</ul>"
        "<p>Both routes finish at the same <code>Selected:</code> block with four options. Nothing installs until <code>1.) Let's start working!</code>.</p>"
        + "<h2>4 — Companion apps and install mirror</h2>"
        "<p>On reply <code>1</code> (or <code>y</code> on a resumed session), the Vault first checks whether the picked MCPs need a desktop app or toolchain that is missing on this machine. If so it sends <strong>S41</strong> listing each app with its <code>winget</code> id; replying <code>y</code> installs them with <code>winget</code>, anything else skips them. Then the chat installer mirrors <code>vault.py install_one</code> exactly:</p>"
        + table(
            ["Source looks like…", "Kind", "What is written to <code>plugins/downloaded/&lt;id&gt;/</code> and prepared"],
            [
                ["<code>http://</code> or <code>https://</code>", "<code>url</code>", "<code>source.txt</code> containing the source URL"],
                ["first word is <code>npx</code>, <code>uvx</code>, <code>node</code>, <code>python</code>, <code>python3</code>, <code>docker</code>, <code>deno</code> or <code>bun</code>", "<code>command</code>", "<code>command.txt</code> containing the command; an <code>npx</code> package is prefetched with <code>npm cache add</code>"],
                ["starts with <code>github.com/</code>", "<code>git</code>", "A shallow <code>git clone</code> of <code>https://&lt;source&gt;</code>, then dependencies are prepared (npm/pnpm/yarn, uv or pip; Cargo is only noted). A failed clone leaves an empty folder and is not fatal"],
                ["anything else (built-in connectors, local paths…)", "<code>external</code>", "<code>source.txt</code> containing the source"],
            ],
        )
        + "<p>If both <code>plugins/database/&lt;id&gt;.json</code> and <code>plugins/downloaded/&lt;id&gt;/</code> already exist, the existing registry file is reused and nothing is re-downloaded. One failed install never stops the rest of the batch, and a failed preparation or prefetch is recorded in the registry without failing the entry.</p>"
        + "<h2>5 — Registry and health</h2>"
        "<p>Each installed entry gets <code>plugins/database/&lt;id&gt;.json</code>:</p>"
        + code(
            """{
  "id": "playwright-mcp",
  "type": "mcp",
  "name": "Playwright MCP",
  "source": "npx @playwright/mcp@latest",
  "version": "1",
  "installedAt": "2026-12-24T09:30:12Z",
  "enabled": true,
  "requiresKey": false,
  "keyEnv": null,
  "health": "ok",
  "command": "npx @playwright/mcp@latest",
  "url": null,
  "prepared": true,
  "prepManager": "npm",
  "prepDetail": "npm cache ok"
}"""
        )
        + "<p>Health rules: non-MCP entries are <code>ok</code> when their downloaded folder exists and is non-empty, otherwise <code>waiting</code>. MCP entries with a <code>url</code> are probed with a 5-second HTTP GET and are <code>ok</code> only when it succeeds with a 2xx/3xx response (a 4xx/5xx error or timeout leaves them <code>waiting</code>). MCP entries with a <code>command</code> are <code>ok</code> when the first word is found on <code>PATH</code>. Any other MCP is <code>external</code> when its source kind is <code>external</code> (built-in connector), otherwise <code>waiting</code>.</p>"
        + "<h2>6 — Sessions</h2>"
        "<p>Every install writes <code>sessions/&lt;YYYYmmdd-HHMMSS&gt;-&lt;slug&gt;.md</code> with the project description, the plugin ids, a Plan checklist and a Progress checklist. <code>2.) Resume last session</code> reads the newest session file, checks missing companion apps (S41 if any) and re-installs the catalog ids found on its <code>plugins:</code> line.</p>"
        + "<h2>7 — Injection and the host app</h2>"
        "<p>The web app injects <code>agent.md</code>, <code>rules.md</code> and <code>skill.md</code> into a session's context so any connected AI sees the same contract. The same engine powers the <code>/vault</code> page and <code>/api/vault/*</code> endpoints.</p>"
        + callout("info", "Read the source.", "Everything described here lives in a single 1,282-line <code>vault.py</code> and the three Markdown instruction files. The <a href=\"advanced.html\">Advanced guide</a> shows where to extend each part.")
    ),
)

# --------------------------------------------------------------------------- 6
doc(
    slug="picker",
    nav="Picker & Selected loop",
    group="How it works",
    eyebrow="Core concepts · 02",
    title="The picker and the Selected loop",
    lede="S02 is the heart of the Vault. Learn its numbering, the ✅ toggle, search behaviour, the Selected block and the three refinement paths that keep it looping until you are happy.",
    read=8,
    body=(
        "<h2>The picker screen (S02)</h2>"
        + code(
            """What plugins / MCPs would you like to work with?

 1.) ✨ AI will suggest        (describe your project, I'll pick for you)
 2.) TasteSkill · skill · art direction + real imagery + browser check at 1440/768/390
 3.) Impeccable · skill · 24 design commands + 62-rule AI-slop detector
 4.) Awesome DESIGN.md · skill · brand design systems distilled into DESIGN.md

 s.) Search   d.) Done   b.) Back"""
        )
        + "<ul>"
        "<li><strong>Numbering starts at 1 for the AI option</strong>; catalog entries are numbered continuously from <code>2.)</code> in catalog order.</li>"
        "<li>Each unpicked line is <code>&nbsp;n.) Name · type · what it does</code> with one leading space. A picked line is <code>✅ n.) …</code> — no space before the checkmark.</li>"
        "<li>The footer groups are separated by three spaces: <code>&nbsp;s.) Search&nbsp;&nbsp;&nbsp;d.) Done&nbsp;&nbsp;&nbsp;b.) Back</code>.</li>"
        "<li>The view is capped at the listing capacity (currently 300), never showing more lines than entries exist (91).</li>"
        "</ul>"
        + "<h2>Every reply in the picker</h2>"
        + table(
            ["Reply", "Result", "State after"],
            [
                ["<code>1</code>", "Go to the suggestion prompt (S04). Current picks are remembered.", "<code>SUGGEST_PROMPT</code>"],
                ["<code>2</code> … <code>top</code>", "Toggle that entry on or off; S02 is rebuilt with or without <code>✅</code>.", "<code>PICKER</code>"],
                ["any other number", "S02 plus a blank line and <code>No such number.</code>", "<code>PICKER</code>"],
                ["<code>s</code>", "Prompt <code>Search:</code> (S03).", "<code>PICKER_SEARCH</code>"],
                ["<code>d</code>", "With picks: go to Selected (S06). With none: S02 plus <code>Nothing selected yet.</code>", "<code>SELECTED</code> / <code>PICKER</code>"],
                ["<code>b</code>", "Clear any search filter and return to the Main Menu (S01).", "<code>MAIN</code>"],
                ["anything else", "S02 plus <code>I didn't get that. Reply with a number, or s / d / b.</code>", "<code>PICKER</code>"],
            ],
        )
        + "<h2>Search inside the picker</h2>"
        "<p>Reply <code>s</code> and then type a query. Filtering is case-insensitive and matches if the entry's <strong>name</strong>, <strong>description</strong> or <strong>id</strong> contains the query. The resulting picker view lists only matches, numbered from <code>2.)</code> again, and the picks you already made stay marked <code>✅</code> even when they are filtered out. If nothing matches, the picker has no entry lines followed by <code>No matches.</code></p>"
        + callout("tip", "Search is a view, not a reset.", "Try <code>s</code> → <code>browser</code>; the matches are TasteSkill (its description mentions browser), Playwright MCP and Claude in Chrome, in catalog order. Toggle one, search <code>s</code> → <code>design</code>, toggle another — both stay picked (✅) even when filtered out, and the combined picks show under <code>Selected:</code> when you press <code>d</code>.")
        + "<h2>The Selected screen (S06)</h2>"
        + code(
            """Selected:
 1.) TasteSkill · skill
 2.) Playwright MCP · mcp

 1.) Let's start working!
 2.) Add more
 3.) Remove some
 4.) Custom message"""
        )
        + "<h2>The loop, step by step</h2>"
        "<h3>1 — Start working</h3>"
        "<p>The only option that leaves the loop. It runs the install (see <a href=\"sessions.html\">Install &amp; sessions</a>) and prints S07. State becomes <code>DONE</code>.</p>"
        "<h3>2 — Add more</h3>"
        "<p>Returns to the full picker (S02) with every current pick already marked <code>✅</code>. Toggle more entries and press <code>d</code> to come back to Selected with the combined list. Manual picks are listed in catalog order; suggestion-based picks keep suggestion order with rule extras at the end.</p>"
        "<h3>3 — Remove some</h3>"
        "<p>The prompt reads <code>Remove which numbers (comma separated):</code>. The numbers are positions in the <em>Selected</em> list (not picker numbers). Answer <code>2</code> or <code>1, 3</code>. If the reply contains no digits the prompt is repeated. If nothing remains after removal, the Vault returns to the picker (S02) with nothing picked.</p>"
        "<h3>4 — Custom message</h3>"
        "<p>The prompt reads <code>Custom message:</code>. A non-empty reply is appended to the previous project description with a comma and space (or becomes it when the description was empty), then the suggestion algorithm runs again. The Vault prints <code>Re-suggested from your message.</code>, a blank line and the fresh S05 screen. An empty reply re-sends the prompt.</p>"
        + code(
            """Re-suggested from your message.

Based on your project, I suggest:
 ...
Selected:
 ...
 1.) Let's start working!
 2.) Add more
 3.) Remove some
 4.) Custom message"""
        )
        + "<p>An empty reply repeats the <code>Custom message:</code> prompt. Any other Selected reply prints S06 plus <code>Pick 1-4.</code></p>"
        "<h2>Manual picker example</h2>"
        + code(
            """You:  1                 → S02 picker
You:  8                 → toggles the entry currently numbered 8.) and reprints S02
You:  s                 → S03 "Search:"
You:  browser           → S02 rebuilt with only matches (numbered from 2.)
You:  2                 → toggles the first match on
You:  d                 → S06 Selected with your picks
You:  2                 → S02 full view with picks marked ✅
You:  b                 → S01 Main Menu"""
        )
        + callout("warn", "Careful with numbers after a search.", "Picker numbers are <em>positions in the current view</em>, not catalog indices. After a search, <code>3.)</code> means the second match in that filtered list, so always read the line you are choosing.")
        + "<h2>Selected with suggestions (S05)</h2>"
        "<p>When picks come from AI suggestions, the same four Selected options appear underneath a suggestion list. Choosing <code>2</code> from there still opens the picker with those suggestions marked <code>✅</code>; choosing <code>3</code> removes positions; choosing <code>4</code> re-suggests from the appended message.</p>"
    ),
)

# --------------------------------------------------------------------------- 7
doc(
    slug="suggestions",
    nav="AI suggestions",
    group="How it works",
    eyebrow="Core concepts · 03",
    title="How AI suggestions rank the catalog",
    lede="There is no hidden model call in the ranker. Suggestions are a deterministic, explainable mirror of vault.py's suggest(): tokenise, stop-word filter, whole-word match, sort, fall back to six defaults, then apply binding expansion rules.",
    read=9,
    body=(
        "<h2>The algorithm in seven steps</h2>"
        "<ol>"
        "<li><strong>Tokenise.</strong> Lowercase the description and pull out every alphanumeric run with a regex (<code>[a-z0-9]+</code>).</li>"
        "<li><strong>Filter.</strong> Keep words longer than two characters that are not in the 59-word stop list. Deduplicate; order matters only for display.</li>"
        "<li><strong>Score.</strong> For each of the 91 catalog entries, build the lowercase haystack <code>name + description + type + source</code>. Add 1 for each query word that occurs there as a whole word (<code>\\bword\\b</code>).</li>"
        "<li><strong>Rank.</strong> Sort entries with at least one hit by score descending, then by display name A→Z. Take at most <strong>6</strong>.</li>"
        "<li><strong>Fallback.</strong> If nothing scored, use the six popular defaults: <code>taste-skill</code>, <code>superpowers</code>, <code>context7</code>, <code>playwright-mcp</code>, <code>repomix</code>, <code>planning-with-files</code>.</li>"
        "<li><strong>Bind expansions.</strong> Walk expansion files sorted by name. When an expansion's ids intersect the <em>current</em> picks, that pack is in effect and its rules are binding. For each rule (lowercased), scan the catalog and append any not-yet-picked entry whose lowercased <code>Name</code> or <code>id</code> appears as a substring of the rule. Appended entries join the picks immediately, so they count for the next rule and the next expansion.</li>"
        "<li><strong>Display.</strong> Both the suggestion lines and the <code>Selected:</code> block show <em>all</em> picks in picks order, numbered from 1. A pick with matched words gets <code>matches: …</code>; one without (a fallback or a rule-pulled extra) shows <code>popular default</code>.</li>"
        "</ol>"
        + callout("info", "Deterministic by design.", "The same description always produces the same picks. That makes the chat protocol testable: the exact expected S05 text can be computed from <code>vault.py suggest()</code>.")
        + "<h2>Stop words</h2>"
        "<p>The full stop list has 59 words: common verbs, pronouns, prepositions and filler adjectives. They are skipped before scoring, so a prompt like “make me a cool website with good design” leaves only <code>website</code> and <code>design</code> (single letters and two-letter words are dropped before the stop list runs).</p>"
        + code(
            """about all also and any are best better but can cool for from good had has have here
how into its just like make makes more need needs nice not our really should some
than that the their them then there they this use using very want was were what when
which who why will with would you your"""
        )
        + "<h2>Reading a suggestion line</h2>"
        + "<p>Real output for <em>“art direction for a polished website”</em>:</p>"
        + code(
            """Based on your project, I suggest:

 1.) TasteSkill · skill · art direction + real imagery + browser check at 1440/768/390 · matches: art, direction
 2.) Playwright MCP · mcp · real browser control via accessibility snapshots · popular default
 3.) Pi · agent · minimal extensible harness · popular default"""
        )
        + table(
            ["Part", "Rule"],
            [
                ["Number", "Starts at 1 and runs in suggestion order."],
                ["Name · type · description", "Verbatim from the catalog."],
                ["<code>matches: …</code>", "The pick's matched query words, at most 3, in the order they appear in the description, joined by <code>, </code>."],
                ["<code>popular default</code>", "Shown when a pick has no matched word — fallback picks, and rule-pulled extras that did not match a query word."],
                ["Expansion block", "One <code> - [Expansion name] rule text</code> line for <em>every</em> rule of <em>every</em> expansion, in expansion file order then rule order, at most 8 lines. The whole block is omitted when no expansion has a rule."],
            ],
        )
        + "<h2>Writing a description that scores well</h2>"
        "<p>The ranker matches words, not intent. Use concrete domain nouns that also appear in catalog descriptions and names.</p>"
        + table(
            ["Goal", "Words that pull relevant entries"],
            [
                ["Web UI / frontend", "<code>design</code>, <code>browser</code>, <code>guidelines</code>, <code>figma</code>, <code>interface</code>, <code>motion</code>, <code>a11y</code>"],
                ["Memory for agents", "<code>memory</code>, <code>persistent</code>, <code>notes</code>, <code>knowledge</code>, <code>markdown</code>"],
                ["Research", "<code>web</code>, <code>search</code>, <code>scrape</code>, <code>crawl</code>, <code>research</code>, <code>extraction</code>"],
                ["3D / games", "<code>blender</code>, <code>renders</code>, <code>roblox</code>, <code>unity</code>, <code>unreal</code>, <code>godot</code>, <code>textures</code>, <code>rigging</code>, <code>meshy</code>, <code>scene</code>, <code>materials</code>, <code>model</code>"],
                ["Repo understanding", "<code>repo</code>, <code>codebase</code>, <code>graph</code>, <code>symbol</code>, <code>prompt</code>, <code>context</code>"],
            ],
        )
        + callout("info", "Two-letter words never score.", "The filter keeps only words longer than two characters, so <code>3d</code>, <code>ui</code>, <code>ux</code>, <code>me</code> and <code>it</code> are always dropped before scoring. Write <code>blender</code> or <code>renders</code>, not <code>3d</code>. Matching is also whole-word: <code>render</code> does not match <code>renders</code>, and <code>css</code> happens to match no catalog line.")
        + "<h2>Worked example</h2>"
        "<p>Description: <em>“A dark-themed portfolio site for a 3D artist, with Blender renders and a contact form.”</em></p>"
        "<ul>"
        "<li>Tokens after filtering: <code>dark</code>, <code>themed</code>, <code>portfolio</code>, <code>site</code>, <code>artist</code>, <code>blender</code>, <code>renders</code>, <code>contact</code>, <code>form</code>. The token <code>3d</code> is dropped because it is only two characters; so are <em>a</em>, and the stop words <em>for</em>, <em>with</em>, <em>and</em>.</li>"
        "<li>Only <code>blender</code> and <code>renders</code> hit anything in the catalog: <strong>Blender MCP</strong> matches both (score 2) and is the only scored pick. Matching is whole-word, so <code>render</code> would not match <code>renders</code>, and <code>themed</code> does not match <code>theme</code>.</li>"
        "<li>Now expansion bindings run on that one pick. Game &amp; 3D Builder intersects it (<code>blender-mcp</code>), so its rules are binding. Its first rule contains “Un<em>rea</em>l”, which matches the id <code>rea</code>, pulling in <strong>Rea</strong>; its second rule names “Meshy 3D”, pulling in <strong>Meshy 3D</strong>. AI Design Studio is <em>not</em> in effect. Both extras join the picks and show <code>popular default</code> because they matched no query word.</li>"
        "<li>The <strong>Expansion rules in effect (follow them):</strong> block always lists all four shipped rules, in expansion order, whether or not a pack was touched.</li>"
        "<li>The final picks are <strong>Blender MCP</strong>, <strong>Rea</strong> and <strong>Meshy 3D</strong>. The <strong>Selected</strong> block is that same list, numbered from 1, without <code>✅</code> or reason suffixes.</li>"
        "</ul>"
        + callout("warn", "Rules can add picks — and match substrings.", "Matching is literal: an entry is pulled in when its lowercased name or id appears anywhere in a rule. That is why the fallback six become seven (the AI Design Studio rule's word “picked” contains the id <code>pi</code>), and why a Blender pick can pull in <code>rea</code> via “Unreal”. The suggestion and Selected lists both include these extras and number them from 1.")
        + "<h2>Try it yourself</h2>"
        "<p>Run the ranker from the vault folder:</p>"
        + code(
            """python -c "import vault; picks = vault.suggest('persistent memory for coding agents'); [print(' -', e.id, '|', e.name) for e in picks]\""""
        )
        + "<p>The returned list is the final picks in order (including any rule extras); <code>suggest()</code> returns entries only, so the <code>matches:</code> / <code>popular default</code> labels are added by the chat contract and the site simulator. Compare the ids with a real S05 — they should match entry for entry.</p>"
    ),
)

# --------------------------------------------------------------------------- 8
doc(
    slug="catalog",
    nav="Catalog format",
    group="How it works",
    eyebrow="Core concepts · 04",
    title="The catalog: plugins.txt and list views",
    lede="The catalog is one pipe-separated text file. This page covers the exact field rules, valid ids and types, source kinds, the generated per-type views, and how catalog edits are validated.",
    read=7,
    body=(
        "<h2>One line per entry</h2>"
        "<p><code>plugins.txt</code> is the master catalog. Lines starting with <code>#</code> are comments; blank lines are ignored. Every other line must split into exactly five fields on <code>|</code>:</p>"
        + code(
            """# id | type | name | source | what it does
taste-skill | skill | TasteSkill | github.com/Leonxlnx/taste-skill | art direction + real imagery + browser check at 1440/768/390
playwright-mcp | mcp | Playwright MCP | npx @playwright/mcp@latest | real browser control via accessibility snapshots
context7 | mcp | Context7 | https://mcp.context7.com/mcp | up-to-date version-specific library docs"""
        )
        + "<h2>Field reference</h2>"
        + table(
            ["Field", "Rules", "Examples"],
            [
                ["<code>id</code>", "Unique; regex <code>^[a-z0-9][a-z0-9-]*$</code>. Also the install folder and registry filename.", "<code>taste-skill</code>, <code>github-mcp</code>, <code>roblox-studio</code>"],
                ["<code>type</code>", "One of <code>skill</code>, <code>mcp</code>, <code>plugin</code>, <code>agent</code>.", "<code>mcp</code>"],
                ["<code>name</code>", "Display name used in pickers, suggestions and reports.", "Playwright MCP"],
                ["<code>source</code>", "How to obtain or launch the entry — see source kinds below.", "<code>github.com/owner/repo</code>, <code>npx @playwright/mcp@latest</code>"],
                ["<code>what it does</code>", "One-line description shown verbatim in menus and used in keyword scoring.", "real browser control via accessibility snapshots"],
            ],
        )
        + "<h2>Source kinds</h2>"
        + table(
            ["Kind", "Detected when", "Install result"],
            [
                ["<code>git</code>", "Starts with <code>github.com/</code>", "Shallow clone into <code>plugins/downloaded/&lt;id&gt;/</code>, then dependencies are prepared (npm/pnpm/yarn, uv or pip); failure of either step is not fatal."],
                ["<code>command</code>", "First word is one of <code>npx</code>, <code>uvx</code>, <code>node</code>, <code>python</code>, <code>python3</code>, <code>docker</code>, <code>deno</code>, <code>bun</code>", "<code>command.txt</code> holds the command; <code>npx</code> packages are prefetched into the npm cache; MCP health checks the executable on PATH."],
                ["<code>url</code>", "Starts with <code>http://</code> or <code>https://</code>", "<code>source.txt</code> holds the URL; MCP health does a 5-second GET (ok only on a 2xx/3xx response)."],
                ["<code>external</code>", "Anything else", "<code>source.txt</code> holds the source; recorded only. External MCP connectors report health <code>external</code>."],
            ],
        )
        + "<h2>Generated list views</h2>"
        "<p>Three files under <code>plugins/</code> are regenerated by <code>sync</code> and after any catalog change:</p>"
        + table(
            ["File", "Contents"],
            [
                ["<code>plugins/plugin list.txt</code>", "Header plus lines for <code>type = plugin</code>"],
                ["<code>plugins/skill list.txt</code>", "Header plus lines for <code>type = skill</code>"],
                ["<code>plugins/mcp list.txt</code>", "Header plus lines for <code>type = mcp</code>"],
            ],
        )
        + "<p>Each view line is <code>id | name | source | what it does</code> under a two-line header. Note there is no <code>agent list.txt</code> — agents live only in the master catalog.</p>"
        + "<h2>Current catalog composition</h2>"
        + table(
            ["Type", "Entries", "Notable members"],
            [
                ["<code>plugin</code>", "29", "Repomix, Gitingest, claude-mem, mem0, Spec Kit, OpenSpec, BMAD Method, OpenViking, claude-context"],
                ["<code>mcp</code>", "28", "Playwright MCP, Figma Context, GitHub MCP, Context7, Serena, Blender MCP, Roblox Studio MCP, Unity MCP"],
                ["<code>skill</code>", "18", "TasteSkill, Impeccable, Awesome DESIGN.md, Web Design Guidelines, Superpowers, Planning with files, Deep Research"],
                ["<code>agent</code>", "16", "OpenCode, Codex, Claude Code, Cline, OpenHands, Goose, Aider, Zed"],
            ],
        )
        + "<h2>Adding and removing entries</h2>"
        "<h3>From chat</h3>"
        "<p>Use <code>4.) Settings</code> → <code>4.) Add plugins</code> for guided prompts (id, type, name, source, what it does) or <code>5.) Remove plugins</code> to remove by id, optionally deleting its installed files. See <a href=\"settings.html\">Settings reference</a>.</p>"
        "<h3>From the CLI</h3>"
        + code(
            """python vault.py add my-skill skill "My Skill" github.com/me/my-skill "does something useful"
python vault.py remove my-skill
python vault.py remove my-skill --installed"""
        )
        + "<h3>By hand</h3>"
        "<p>Append or edit a line in <code>plugins.txt</code>, then regenerate the views and validate:</p>"
        + code(
            """python vault.py sync
python vault.py validate"""
        )
        + "<h2>What validation checks</h2>"
        + table(
            ["Problem", "Message"],
            [
                ["Line does not have five fields", "<code>plugins.txt:N: expected 5 fields, got K</code>"],
                ["Id not kebab-case", "<code>plugins.txt:N: bad id 'X'</code>"],
                ["Unknown type", "<code>plugins.txt:N: unknown type 't'</code>"],
                ["Duplicate id", "<code>plugins.txt:N: duplicate id 'x'</code>"],
                ["Registry entry not in catalog", "<code>registry x: not in catalog</code>"],
                ["Expansion references unknown id", "<code>expansion name: unknown id x</code>"],
            ],
        )
        + callout("tip", "Ids are forever.", "Renaming an id orphans its registry file, downloads folder and session references. Prefer a new id plus removing the old one deliberately.")
    ),
)

# --------------------------------------------------------------------------- 9
doc(
    slug="sessions",
    nav="Install & sessions",
    group="How it works",
    eyebrow="Core concepts · 05",
    title="Installing, the registry and session files",
    lede="What actually happens after you type 1 on the Selected screen: the companion-app offer (S41), the download or marker step, dependency preparation, registry JSON, health check marks and the Markdown session plan you can resume later.",
    read=8,
    body=(
        "<h2>Before the install: companion apps (S41)</h2>"
        "<p>When you reply <code>1</code> on Selected (or <code>y</code> on a resumed session), the Vault first checks whether the picked MCPs need a desktop app or toolchain that is not installed yet. If something is missing, it sends S41 instead of installing immediately:</p>"
        + code(
            """Companion apps for this setup:
 - Blender · drives a running Blender scene · winget id BlenderFoundation.Blender
 - Node.js LTS · runs npx / node MCP servers · winget id OpenJS.NodeJS.LTS

Install them now with winget? (y/n)"""
        )
        + "<p>Replying <code>y</code> runs <code>winget install --exact --source winget --accept-package-agreements --accept-source-agreements --disable-interactivity --id &lt;Winget id&gt;</code> for each listed app in order (900 s each; one failure never stops the rest). Any other reply skips the apps. Either way the Vault then installs the selection and sends S07 — the install report never mentions apps.</p>"
        + table(
            ["Picked MCP", "Companion app", "Winget id"],
            [
                ["<code>blender-mcp</code>", "Blender", "<code>BlenderFoundation.Blender</code>"],
                ["<code>roblox-studio</code>", "Roblox Studio", "<code>Roblox.RobloxStudio</code>"],
                ["<code>unity-mcp</code>", "Unity Hub", "<code>Unity.UnityHub</code>"],
                ["<code>unreal-mcp</code>", "Epic Games Launcher (Unreal Engine)", "<code>EpicGames.EpicGamesLauncher</code>"],
                ["<code>godot-mcp</code>", "Godot", "<code>GodotEngine.GodotEngine</code>"],
                ["<code>figma-console</code>", "Figma", "<code>Figma.Figma</code>"],
                ["<code>claude-in-chrome</code>, <code>chrome-devtools</code>", "Google Chrome", "<code>Google.Chrome</code>"],
                ["Command MCP starting <code>npx</code> / <code>node</code>", "Node.js LTS", "<code>OpenJS.NodeJS.LTS</code>"],
                ["Command MCP starting <code>uvx</code>", "uv", "<code>astral-sh.uv</code>"],
                ["Command MCP starting <code>python</code> / <code>python3</code>", "Python 3.12", "<code>Python.Python.3.12</code>"],
                ["Command MCP starting <code>docker</code>", "Docker Desktop", "<code>Docker.DockerDesktop</code>"],
                ["Command MCP starting <code>deno</code>", "Deno", "<code>DenoLand.Deno</code>"],
                ["Command MCP starting <code>bun</code>", "Bun", "<code>Oven-sh.Bun</code>"],
            ],
        )
        + "<p>An app counts as installed when a command is on PATH (<code>node</code>/<code>npm</code>, <code>python</code>/<code>python3</code>/<code>py</code>, <code>uv</code>/<code>uvx</code>, <code>docker</code>, <code>deno</code>, <code>bun</code>) or a known Windows path exists (for example <code>%PROGRAMFILES%\\Blender Foundation\\Blender *\\blender.exe</code>). On non-Windows systems, or when <code>winget</code> is missing, the app step is skipped with a note and the install continues.</p>"
        + "<h2>The install report (S07)</h2>"
        + code(
            """📦 Installing from Unix Vault...

 ✅ Playwright MCP · mcp · installed
 ✅ TasteSkill · skill · installed
 ⏸ GitHub MCP · mcp · needs a key -> env var UNIX_VAULT_GITHUB_MCP_KEY

Health check: 2 ok, 1 pending
Session saved: sessions/20261224-101500-a-dark-themed-portfolio.md

What are we building first?"""
        )
        + table(
            ["Line", "Meaning"],
            [
                ["<code> ✅ Name · type · installed</code>", "Health is <code>ok</code> or <code>external</code>."],
                ["<code> ⏸ Name · type · needs a key -&gt; env var ENV</code>", "The entry requires a key; <code>ENV</code> is the variable to set. Counts as pending."],
                ["<code> ❌ Name · type · failed</code>", "Download or health check failed. Other entries continue."],
                ["<code>Health check: O ok, P pending</code>", "O = selected entries healthy; P = the rest."],
                ["<code>Session saved: sessions/FILE.md</code>", "New session plan written for this selection."],
            ],
        )
        + "<h2>What is written, per entry</h2>"
        + table(
            ["Artifact", "Path", "Notes"],
            [
                ["Downloaded folder", "<code>plugins/downloaded/&lt;id&gt;/</code>", "Shallow clone (git, then dependencies prepared) or a small marker file: <code>source.txt</code> or <code>command.txt</code>."],
                ["Registry file", "<code>plugins/database/&lt;id&gt;.json</code>", "One JSON object per installed entry, matching <code>plugins/registry.schema.json</code>."],
                ["Cache", "<code>plugins/cache/</code>", "Temporary clone target; cleared by reset."],
            ],
        )
        + "<h3>Preparing dependencies after the clone</h3>"
        + table(
            ["Manifest in the clone", "What the Vault runs", "Recorded as"],
            [
                ["<code>package.json</code>", "<code>pnpm install --prod --ignore-scripts</code> with a pnpm lockfile and pnpm on PATH; else <code>yarn install --production --ignore-scripts</code> with a yarn lockfile and yarn on PATH; else <code>npm install --omit=dev --no-audit --no-fund --ignore-scripts</code>. Skipped when <code>node_modules/</code> already exists.", "<code>prepManager</code> <code>npm</code>/<code>pnpm</code>/<code>yarn</code>"],
                ["<code>pyproject.toml</code> or <code>requirements.txt</code>", "<code>uv sync</code> when <code>pyproject.toml</code> exists and uv is on PATH; otherwise <code>python -m venv .venv</code> then <code>.venv/…/python -m pip install -r requirements.txt</code>. Skipped when <code>.venv/</code> already exists.", "<code>prepManager</code> <code>uv</code> or <code>pip</code>"],
                ["<code>Cargo.toml</code>", "Nothing is built; the note says <code>Rust project - run cargo build --release</code>.", "<code>prepManager</code> <code>cargo</code>"],
                ["No manifest", "Nothing to do.", "<code>prepDetail</code> <code>nothing to prepare</code>"],
            ],
        )
        + "<p>Preparation runs with <code>CI=true</code> and a timeout (300 s for npm/pnpm/yarn/uv, 180 s for venv, 600 s for pip). A failure is recorded in the registry and never marks the entry failed or stops other installs. For command MCPs whose source starts with <code>npx</code>, the Vault also runs <code>npm cache add &lt;package&gt; --no-audit --no-fund</code> so the package is already in the npm cache; other commands are recorded as <code>runs on first use</code>.</p>"
        + "<h3>Reusing an existing install</h3>"
        "<p>If both the registry file and downloaded folder already exist for an id, the installer reuses the registry file and does not download or prepare again. Remove the entry first (or use the CLI with <code>--force</code>) when you want a fresh copy or another preparation pass.</p>"
        + "<h2>Registry file fields</h2>"
        + table(
            ["Key", "Value"],
            [
                ["<code>id</code>, <code>type</code>, <code>name</code>, <code>source</code>", "From the catalog entry."],
                ["<code>version</code>", "Always <code>\"1\"</code>."],
                ["<code>installedAt</code>", "ISO UTC timestamp."],
                ["<code>enabled</code>", "<code>true</code> when installed; toggled from Settings 6."],
                ["<code>requiresKey</code>", "<code>true</code> only for MCP entries whose id hints at a key."],
                ["<code>keyEnv</code>", "Environment variable name when <code>requiresKey</code>, otherwise <code>null</code>."],
                ["<code>health</code>", "<code>ok</code>, <code>waiting</code> or <code>external</code> from the health rules."],
                ["<code>command</code>", "Source string when type is <code>mcp</code> and kind is <code>command</code>; else <code>null</code>."],
                ["<code>url</code>", "Source string when type is <code>mcp</code> and kind is <code>url</code>; else <code>null</code>."],
                ["<code>prepared</code>", "<code>true</code> when dependency preparation or the npm prefetch succeeded."],
                ["<code>prepManager</code>", "<code>npm</code>, <code>pnpm</code>, <code>yarn</code>, <code>pip</code>, <code>uv</code>, <code>cargo</code> or <code>null</code>."],
                ["<code>prepDetail</code>", "Short result text such as <code>npm ok</code>, <code>npm cache ok</code>, <code>node_modules already present</code> or <code>nothing to prepare</code>."],
            ],
        )
        + "<h2>Health rules</h2>"
        + table(
            ["Entry kind", "Becomes <code>ok</code> when…", "Otherwise"],
            [
                ["Not MCP", "Downloaded folder exists and is non-empty", "<code>waiting</code>"],
                ["MCP with URL", "HTTP GET succeeds (2xx/3xx) within 5 seconds; a 4xx/5xx status counts as waiting", "<code>waiting</code>"],
                ["MCP with command", "First word of the command is executable on PATH", "<code>waiting</code>"],
                ["Any other MCP", "Source kind is <code>external</code> (built-in connector)", "<code>external</code>; otherwise <code>waiting</code>"],
            ],
        )
        + callout("info", "Re-check anytime.", "Settings → <code>8.) Health check</code> (S37) or <code>python vault.py connect &lt;id|all&gt;</code> re-runs the rules and saves the new health value.")
        + "<h2>Session files</h2>"
        "<p>Each install (and each successful resume) writes <code>sessions/&lt;YYYYmmdd-HHMMSS&gt;-&lt;slug&gt;.md</code>:</p>"
        + code(
            """# Session 20261224-101500 - dark-themed-portfolio

project: A dark-themed portfolio site for a 3D artist, with Blender renders and a contact form.

plugins: playwright-mcp, taste-skill, github-mcp

## Plan
- [ ] work on the project

## Progress
- [ ]"""
        )
        + "<h3>The slug rule</h3>"
        "<p>Lowercase the description; replace each run of non-alphanumeric characters with <code>-</code>; trim leading and trailing dashes; cut to 40 characters. If the result is empty, use <code>session</code>. A resumed session uses the description <code>resumed session</code>, giving <code>&lt;timestamp&gt;-resumed-session.md</code>.</p>"
        + "<h2>Resuming the last session</h2>"
        + code(
            """--- 20261224-101500-dark-themed-portfolio.md ---

# Session 20261224-101500 - dark-themed-portfolio
...

Continue with these plugins? (y/n)"""
        )
        + "<ul>"
        "<li>Main menu → <code>2.) Resume last session</code> picks the newest <code>sessions/*.md</code> by filename (timestamp order).</li>"
        "<li>If there are no session files, the Vault replies <code>No sessions yet.</code> then the Main Menu.</li>"
        "<li>Replying <code>y</code> (anything starting with y) checks missing companion apps (S41 if any), then installs the ids on the session's <code>plugins:</code> line that still exist in the catalog and shows S07. Any other reply returns to the Main Menu.</li>"
        "</ul>"
    ),
)

# --------------------------------------------------------------------------- 10
doc(
    slug="expansions",
    nav="Expansions",
    group="Customize",
    eyebrow="Customize · 01",
    title="Expansions: packs, capacity and binding rules",
    lede="An expansion is a named pack of catalog ids plus rules that change how the Vault lists and responds. Learn the file format, the capacity formula, the two shipped packs and every chat flow for adding, editing and removing one.",
    read=8,
    body=(
        "<h2>Why expansions exist</h2>"
        "<p>A catalog can grow past the picker's base limit of 100 entries. Expansions solve that by adding listing capacity, and they bundle related ids with <strong>binding rules</strong> the AI must follow when those ids are picked.</p>"
        + "<h2>File format</h2>"
        "<p>Every expansion is a text file in <code>expansions/expansion database/&lt;slug&gt;.txt</code>:</p>"
        + code(
            """# expansion: AI Design Studio
# capacity: 100
# rule: when a design skill is picked, also offer Playwright MCP so the result can be checked in a browser
# rule: prefer skill-type entries over agents for UI work
awesome-design-md
impeccable
taste-skill
web-design-guidelines
playwright-mcp"""
        )
        + table(
            ["Header / line", "Meaning"],
            [
                ["<code># expansion: &lt;Name&gt;</code>", "Display name. The file stem is the expansion's identifier."],
                ["<code># description: &lt;text&gt;</code>", "Optional one-line description (both shipped packs use it; the Settings \u2192 1 form does not write one)."],
                ["<code># capacity: &lt;n&gt;</code>", "Extra listing slots; default 100. Non-negative integer; 0 adds ids without raising the limit. Unparseable values keep the default."],
                ["<code># rule: &lt;text&gt;</code>", "One binding instruction; repeatable."],
                ["Any other non-blank line", "A catalog id. Must exist in <code>plugins.txt</code>."],
            ],
        )
        + "<h2>Capacity math</h2>"
        + code(
            """listing capacity = 100 + sum(capacity of every expansion file)

0 expansions           → 100
1 shipped pack (100)   → 200
2 shipped packs (200)  → 300   ← today
"""
        )
        + "<p>Picker numbers start at <code>2.)</code> for the first entry, so with capacity 300 the highest possible number is <code>301.)</code>. The picker never shows more lines than entries exist (currently 91).</p>"
        + "<h2>The two shipped packs</h2>"
        + table(
            ["File / name", "Ids", "Rules"],
            [
                ["<code>ai-design-studio.txt</code><br><strong>AI Design Studio</strong>", "awesome-design-md, impeccable, taste-skill, web-design-guidelines, playwright-mcp (5)", "• when a design skill is picked, also offer Playwright MCP so the result can be checked in a browser<br>• prefer skill-type entries over agents for UI work"],
                ["<code>game-3d-builder.txt</code><br><strong>Game &amp; 3D Builder</strong>", "blender-mcp, roblox-studio, unreal-mcp, unity-mcp, godot-mcp, meshy-3d (6)", "• ask which engine (Roblox, Unity, Unreal, Godot) before installing more than one engine MCP<br>• include Meshy 3D only when the user needs new assets, not when editing an existing project"],
            ],
        )
        + callout("info", "Rules are binding.", "When picks intersect a pack, the AI must apply that pack's rules in every following response. The suggestion screen lists them under <code>Expansion rules in effect (follow them):</code>. Entries named in a rule are pulled into the picks.")
        + "<h2>Managing expansions from chat</h2>"
        "<h3>Add — Settings 1 (S17 → S20)</h3>"
        + table(
            ["Screen", "Prompt", "Rule"],
            [
                ["S17", "<code>Expansion name:</code>", "Non-empty. Slug = lowercase, runs of non-alphanumerics → <code>-</code>, trimmed. Empty or slugless repeats the prompt."],
                ["S18", "<code>Plugin ids (comma separated):</code>", "Known ids are kept in reply order without duplicates; unknown ids are skipped but listed in the result."],
                ["S19", "<code>Capacity (extra listing slots, default 100):</code>", "Empty or non-integer → 100; negative → 0."],
                ["S20", "<code>Rules (semicolon separated, optional):</code>", "Split on <code>;</code>, trimmed, empties dropped."],
            ],
        )
        + code(
            """Expansion 'ui-pack' saved: 3 plugins, capacity 50, 1 rules.

⚙️  Settings
 ..."""
        )
        + "<p>If unknown ids were given, the first line reads <code>Unknown ids (skipped): bad-id, other-id</code>. If no known ids remain, nothing is saved and the reply is that line, a blank line and the Settings menu (S16).</p>"
        + "<h3>Edit — Settings 2 (S21 → S25)</h3>"
        + code(
            """ 1.) AI Design Studio (5 ids · capacity 100 · 2 rules)
 2.) Game & 3D Builder (6 ids · capacity 100 · 2 rules)
 3.) ui-pack (3 ids · capacity 50 · 1 rules)

Edit which:"""
        )
        + code("1.) Add ids  2.) Remove ids  3.) Set capacity  4.) Add rule  5.) Clear rules:")
        + "<p>After picking an expansion and an action: <code>1</code> and <code>2</code> prompt <code>Ids (comma separated):</code>; <code>3</code> prompts <code>Capacity (now &lt;c&gt;):</code> (empty or non-integer keeps the old value, negative becomes 0); <code>4</code> prompts <code>Rule:</code> (non-empty appends); <code>5</code> clears all rules immediately. Every saved edit replies <code>Expansion '&lt;slug&gt;' saved: &lt;n&gt; ids, capacity &lt;c&gt;, &lt;r&gt; rules.</code> then the Settings menu. Invalid choices repeat the same screen.</p>"
        + "<h3>Remove — Settings 3 (S26 → S27)</h3>"
        + code(
            """ 1.) ai-design-studio
 2.) game-3d-builder
 3.) ui-pack

Remove which:"""
        )
        + "<p>The next prompt is <code>Delete expansion '&lt;name&gt;'? (y/n)</code>. A reply starting with <code>y</code> deletes the file and replies <code>Deleted.</code>; anything else just returns to Settings. An invalid choice repeats the list.</p>"
        + "<h2>Ideas for custom packs</h2>"
        + cards(
            [
                ("Pack idea", "Frontend QA", "Bundle taste-skill, web-design-guidelines, playwright-mcp and chrome-devtools with rule “verify at 1440, 768 and 390 widths before saying done”.", "settings.html"),
                ("Pack idea", "Memory stack", "claude-mem, mem0, basic-memory and memory-bearing MCPs with rule “prefer local Markdown memory unless the user asks for a hosted service”.", "suggestions.html"),
                ("Pack idea", "Research desk", "deep-research, exa-mcp, firecrawl-mcp, tavily-mcp, repomix with a capacity of 0 if you only want grouping, not extra slots.", "catalog.html"),
            ]
        )
    ),
)
