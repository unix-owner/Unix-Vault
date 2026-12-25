"""Twenty common questions and simple answers for the landing page FAQ."""

FAQ = [
    (
        "What is Unix Vault?",
        "Unix Vault is an open-source catalog and installer for AI tooling: MCP servers, skills, plugins and agents. It gives you a strict chat menu, a stdlib Python CLI and a local folder of plain text files to pick, install, health-check and remember the tools a project needs. <a href=\"docs/overview.html\">Read the overview →</a>",
    ),
    (
        "Is Unix Vault free and open source?",
        "Yes. Everything — the 91-entry catalog, <code>agent.md</code>, <code>vault.py</code>, expansions and this website — is in the public repository under the MIT License. Clone it, fork it, open issues or send pull requests. <a href=\"https://github.com/larppear67-alt/Unix-Vault\" target=\"_blank\" rel=\"noopener\">View it on GitHub ↗</a>",
    ),
    (
        "Do I need to know how to code or use a terminal?",
        "No. The recommended route is pure chat: load <code>agent.md</code>, <code>rules.md</code> and <code>skill.md</code> into your AI session and type <code>AUV</code>. The AI prints every menu as chat text. The terminal CLI exists for people who prefer commands or need to validate, back up or extend the catalog.",
    ),
    (
        "What is the difference between plugins, MCPs, skills and agents?",
        "A <strong>skill</strong> teaches a workflow or standard (for example TasteSkill for visual direction). An <strong>MCP</strong> connects an external tool over the Model Context Protocol. A <strong>plugin</strong> adds features to an agent, and an <strong>agent</strong> is a complete coding-assistant harness such as OpenCode, Codex or Claude Code. All four live in one catalog.",
    ),
    (
        "How do I activate it in chat?",
        "Type any trigger: <code>AUV</code>, <code>Activate Unix Vault</code>, <code>Activate the Unix Vault</code>, <code>Open Unix Vault</code> or <code>/vault</code>. Case and surrounding punctuation do not matter. The Vault prints the Main Menu (S01) and waits for your reply — even from the middle of another task. <a href=\"docs/quickstart.html\">See the quickstart →</a>",
    ),
    (
        "Does it work inside any AI chat?",
        "It works with any assistant session that has loaded <code>agent.md</code>, <code>rules.md</code> and <code>skill.md</code>. The protocol is plain Markdown and literal templates, so no plugin or SDK is required. The bundled web app injects the three files automatically when it starts a session.",
    ),
    (
        "What happens when I choose “AI will suggest”?",
        "You describe your project in ordinary words. A deterministic keyword ranker tokenises your description, drops 59 filler words, scores all 91 entries on whole-word matches, sorts them and takes up to six initial picks (or six fallback defaults when nothing scores) — each labelled with the words that matched, or “popular default” if it scored nothing. Expansion rules are then applied and can append extra picks. Both suggestion lines and the Selected block show all final picks. <a href=\"docs/suggestions.html\">How suggestions work →</a>",
    ),
    (
        "Does the suggestion engine call an AI model API?",
        "No. <code>suggest()</code> is local Python: regex tokenising, a stop-word list, substring-of-words scoring, alphabetical tie-breaking and six fallback defaults. The same project description always gives the same picks, which is what makes the chat output testable.",
    ),
    (
        "How many tools are in the catalog?",
        "91 entries: 29 plugins, 28 MCP servers, 18 skills and 16 agents. They come from real open-source projects and services, and every one is listed in <code>plugins.txt</code> with its source and a one-line description. You can search the full catalog on this page.",
    ),
    (
        "What are expansions and listing capacity?",
        "Expansions are named packs of catalog ids with optional binding rules. The picker lists up to 100 entries plus 100 for every expansion with capacity 100. Two packs ship in the repo — AI Design Studio and Game & 3D Builder — so today’s listing capacity is 300 slots for 91 entries. <a href=\"docs/expansions.html\">Expansions explained →</a>",
    ),
    (
        "Where do downloaded plugins go, and are they ready to use?",
        "Yes — as ready as command-line tools can be. GitHub sources are shallow-cloned into <code>plugins/downloaded/&lt;id&gt;/</code> and their dependencies are installed (npm, pnpm, yarn, uv or pip). <code>npx</code> MCPs are prefetched into the npm cache. URL, other command and external sources get a small <code>source.txt</code> or <code>command.txt</code> marker. Missing companion apps the MCPs drive (Blender, Roblox Studio, Unity Hub, Unreal, Godot, Figma, Chrome) and toolchains are offered for install with <code>winget</code> (S41). Every installed entry also gets <code>plugins/database/&lt;id&gt;.json</code>. Nothing installs until you confirm <code>1.) Let’s start working!</code>",
    ),
    (
        "Are my API keys stored by Unix Vault?",
        "Never. The Vault only knows which environment variable name an MCP expects, such as <code>UNIX_VAULT_GITHUB_MCP_KEY</code>, and prints an example <code>setx</code> command with a placeholder. Keys do not appear in the catalog, registry, session files, backups or chat logs. <a href=\"docs/api-keys.html\">API keys guide →</a>",
    ),
    (
        "What does “needs a key” mean during install?",
        "The entry is an MCP server whose id contains one of twelve service hints (for example <code>github</code>, <code>figma</code> or <code>context7</code>). Install records it and the chat report shows <code>⏸ &lt;Name&gt; · &lt;type&gt; · needs a key -&gt; env var &lt;ENV&gt;</code>. Set that environment variable in your shell or OS, restart your tool, then run Settings → 8.) Health check.",
    ),
    (
        "Why does a health check say “waiting”?",
        "For non-MCP tools the downloaded folder is missing or empty. For an MCP with a URL, the probe did not succeed (a 5-second HTTP GET in <code>vault.py</code>; an MCP <code>initialize</code> handshake in the web app). For an MCP with a command, the first word of the command is not found on your <code>PATH</code>. External built-in connectors such as Claude in Chrome report <code>external</code> instead. Fix the cause, then re-run Settings → 8 or <code>python vault.py connect all</code>.",
    ),
    (
        "Can I resume an install later?",
        "Yes. Every install saves a Markdown session file in <code>sessions/</code> with the project description, plugin ids, a plan and a progress checklist. Choose <code>2.) Resume last session</code> from the Main Menu; reply <code>y</code> and the Vault re-installs the ids that still exist in the catalog.",
    ),
    (
        "How do I back up or move my setup?",
        "Use <code>6.) Export / share setup</code> for a portable zip of your catalog, instructions, configuration and expansions. Use Settings → 10 → 1.) Backup for a fuller zip that also includes registry files. Restore latest extracts the newest backup from <code>backups/</code>. <a href=\"docs/import-export.html\">Import &amp; export →</a>",
    ),
    (
        "What does reset delete?",
        "Settings → 10 → 3.) Reset asks you to type <code>RESET</code> in capitals. It empties <code>plugins/downloaded/</code>, <code>plugins/database/</code> and <code>plugins/cache/</code>. Your catalog, expansions, instruction files, sessions, exports and backups stay untouched. Take a backup first if you may want the registry back.",
    ),
    (
        "Can I add my own tools, MCP servers or packs?",
        "Absolutely. Add entries in chat (Settings → 4), from the CLI with <code>python vault.py add</code>, by importing an <code>mcp.json</code> or catalog lines, or by scaffolding with <code>python vault.py new</code>. Build custom expansions from Settings → 1. Run <code>python vault.py validate</code> afterwards. <a href=\"docs/catalog.html\">Catalog format →</a>",
    ),
    (
        "Does this website install anything on my computer?",
        "No. The catalog search and chat simulator on this page are a browser-only demo built from a copy of the real 91-entry catalog. The simulator mirrors the protocol and suggestion algorithm, but simulated installs write nothing to disk. Real installs happen only through <code>vault.py</code> or the web app engine.",
    ),
    (
        "Where can I learn all of this step by step?",
        "Take the free <a href=\"learn/index.html\">100-lesson course</a>: 10 modules that move from your first <code>AUV</code> through manual picking, suggestions, installs, health checks, expansions, imports, the web API and a capstone project. Every lesson has an explanation, a tutorial, a “how it works” box and a checkpoint you can tick off.",
    ),
]
