"""Documentation pages 11–20 (customization, operations, reference, advanced)."""
from htmlkit import code, table, callout, cards

REPO = "https://github.com/larppear67-alt/Unix-Vault"
DOCS = []


def doc(**kwargs):
    DOCS.append(kwargs)


# --------------------------------------------------------------------------- 11
doc(
    slug="settings",
    nav="Settings reference",
    group="Customize",
    eyebrow="Customize · 02",
    title="Settings: everything behind option 4",
    lede="The Settings screen (S16) is ten tools in one menu: expansions, catalog entries, installed plugins, keys, health checks, a registry view and backup / restore / reset. Here is each option, what it writes and the exact result lines.",
    read=10,
    body=(
        "<h2>The Settings screen (S16)</h2>"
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
        + "<p>Note the two spaces after the gear emoji. Invalid replies repeat S16 plus <code>Pick 1-10 or b.</code>; <code>b</code> returns to the Main Menu (S01).</p>"
        + table(
            ["Option", "Goes to", "Writes"],
            [
                ["<code>1.) Add expansion</code>", "S17–S20 prompts", "New <code>expansions/expansion database/&lt;slug&gt;.txt</code>"],
                ["<code>2.) Edit expansion</code>", "S21 pick list → S22 actions", "The chosen expansion file; capacity changes listing capacity immediately"],
                ["<code>3.) Remove expansion</code>", "S26 pick list → S27 confirm", "Deletes the expansion file"],
                ["<code>4.) Add plugins</code>", "S28–S32 prompts", "One line in <code>plugins.txt</code> plus regenerated list views"],
                ["<code>5.) Remove plugins</code>", "S33 prompt → S34 delete files?", "Removes the catalog line; optional deletion of downloads and registry"],
                ["<code>6.) Enable / disable plugins</code>", "S35 toggle list", "<code>enabled</code> flag in the registry"],
                ["<code>7.) API keys &amp; tokens</code>", "S36 result", "Nothing — display only"],
                ["<code>8.) Health check</code>", "S37 result", "Re-computes <code>health</code> for every registry entry"],
                ["<code>9.) View installed</code>", "S38 result", "Nothing — display only"],
                ["<code>10.) Backup / restore / reset</code>", "S39 submenu (→ S40 for reset)", "Backup zip / extraction / cleared folders"],
            ],
        )
        + "<h2>4 — Add plugins (S28 → S32)</h2>"
        + table(
            ["Prompt (asked in order)", "Accepted answer"],
            [
                ["<code>id (kebab-case):</code>", "Trimmed text; validation happens after the fifth reply"],
                ["<code>type ('skill', 'mcp', 'plugin', 'agent'):</code>", "Trimmed text; matched lowercased against the four types"],
                ["<code>name:</code>", "Trimmed text; must not be empty"],
                ["<code>source (github.com/... / npx ... / https://...):</code>", "Trimmed text; must not be empty"],
                ["<code>what it does:</code>", "Trimmed text; may be empty"],
            ],
        )
        + "<p>All five prompts are asked in sequence. On the fifth reply the Vault validates in this order and sends exactly one result line, a blank line and S16:</p>"
        + table(
            ["Check", "Reply"],
            [
                ["id, name or source is empty", "<code>id, name and source are required.</code>"],
                ["id already in the catalog", "<code>That id already exists.</code>"],
                ["lowercased type is not one of the four", "<code>Type must be one of ('skill', 'mcp', 'plugin', 'agent').</code>"],
                ["otherwise", "<code>Added &lt;id&gt; to the catalog.</code> — the line <code> &lt;id&gt; | &lt;type&gt; | &lt;name&gt; | &lt;source&gt; | &lt;what it does&gt;</code> is appended to <code>plugins.txt</code> and the per-type list files are regenerated"],
            ],
        )
        + callout("warn", "Ids are checked in the catalog, not against the regex in chat", "The chat protocol checks whether the id already exists; it does not run the CLI's kebab-case regex, so a malformed id can still be written and <code>validate</code> will flag it later. The static-site simulator only handles Settings 7–10 and <code>b</code>; use the CLI or a real chat session to exercise Settings 4.")
        + "<h2>5 — Remove plugins (S33 → S34)</h2>"
        + code(
            """Plugin id to remove from catalog:
→ not in catalog:  Not in catalog.  + blank + S16
→ in catalog:
Removed from catalog.
Also delete installed files + registry? (y/n)"""
        )
        + "<ul>"
        + "<li>The id is trimmed and lowercased; its catalog line is removed and the per-type list files are regenerated before the S34 question is shown.</li>"
        + "<li>Reply starting <code>y</code>: deletes <code>plugins/downloaded/&lt;id&gt;/</code> and <code>plugins/database/&lt;id&gt;.json</code>, then replies <code>Installed files deleted.</code> + blank + S16.</li>"
        + "<li>Any other reply: keeps the installed files and replies with S16 only.</li>"
        + "</ul>"
        + "<h2>6 — Enable / disable plugins (S35)</h2>"
        + code(
            """ 1.) Claude in Chrome [claude-in-chrome] - on
 2.) Playwright MCP [playwright-mcp] - off

Toggle which:"""
        )
        + "<p>One line per registry entry sorted by id. A valid number flips <code>enabled</code> in that registry file, saves it and replies <code>&lt;Name&gt; is now on.</code> or <code>&lt;Name&gt; is now off.</code>, then S16. Invalid numbers repeat S35. If nothing is installed, reply <code>Nothing installed yet.</code> + blank + S16.</p>"
        + "<h2>7 — API keys &amp; tokens (S36)</h2>"
        + "<p>Prints one line per installed entry with <code>requiresKey</code>, sorted by id: <code> &lt;Name&gt; · setx &lt;keyEnv&gt; \"&lt;your-key-here&gt;\"</code>, then a blank line and <code>Keys live in environment variables, never in catalog or registry files.</code>, then S16. With no installed entry needing a key it says <code>No plugin needs a key right now.</code> + blank + S16. Real key values are never requested, printed or stored. Full details on the <a href=\"api-keys.html\">API keys page</a>.</p>"
        + "<h2>8 — Health check (S37)</h2>"
        + "<p>Re-computes health for every registry entry, saves it, and prints one line per entry as <code> &lt;mark&gt; &lt;Name&gt; · &lt;health&gt;</code> — <code>✅</code> for ok, <code>⏸</code> for waiting, <code>ℹ️</code> for external (the schema allows external and failed too; the engine's checks return ok or waiting). Then S16. With no registry entries: <code>Nothing installed yet.</code> + S16.</p>"
        + "<h2>9 — View installed (S38)</h2>"
        + "<p>Lists registry entries sorted by id as <code> &lt;mark&gt; &lt;Name&gt; · &lt;type&gt; · &lt;on|off&gt; · &lt;installedAt&gt;</code>, e.g. <code>✅ Playwright MCP · mcp · on · 2026-12-24T09:30:12Z</code>, then S16.</p>"
        + "<h2>10 — Backup / restore / reset (S39 → S40)</h2>"
        + code(" 1.) Backup  2.) Restore latest  3.) Reset")
        + "<p>Two spaces separate the three options. Error: <code>Pick 1-3.</code></p>"
        + table(
            ["Reply", "Action", "Result"],
            [
                ["<code>1</code>", "Zip the vault files into <code>backups/unix-vault-&lt;YYYYmmdd-HHMMSS&gt;.zip</code>", "<code>Backup: backups/&lt;file&gt;.zip</code> + blank + S16"],
                ["<code>2</code>", "Extract the newest <code>backups/*.zip</code> into the vault home", "<code>Restored &lt;file&gt;.zip</code> + blank + S16; or <code>No backups.</code> + blank + S16"],
                ["<code>3</code>", "Ask for confirmation (S40)", "<code>Type RESET to delete downloaded plugins, registry and cache:</code>"],
            ],
        )
        + "<h3>What the backup zip holds</h3>"
        + code(
            """vault.json
plugins.txt
agent.md
rules.md
skill.md
expansions/<name>.txt
plugins/database/*.json"""
        )
        + callout("warn", "Where restored packs land.", "Inside both the backup and export zips, expansion files are stored flat under <code>expansions/</code>, while the live loader reads <code>expansions/expansion database/*.txt</code>. Restoring extracts the zip into the vault home as-is, so check the expansion folder after a restore (or manual unzip) and move any pack files into <code>expansion database/</code> if they are missing from the picker's capacity and rules.")
        + "<h3>The reset confirmation (S40)</h3>"
        + "<ul>"
        + "<li><code>RESET</code> (exact, case-sensitive): empties <code>plugins/downloaded/</code>, <code>plugins/database/</code> and <code>plugins/cache/</code>; replies <code>Reset done.</code> + blank + S16.</li>"
        + "<li>Anything else: <code>Cancelled.</code> + blank + S16.</li>"
        + "<li>Reset keeps the catalog, expansions, instruction files, backups, exports and session files.</li>"
        + "</ul>"
        + callout("warn", "Reset is not an uninstall of the catalog.", "The catalog stays intact; only installed copies and registry entries are removed. Take a backup first if you might want the registry back.")
    ),
)

# --------------------------------------------------------------------------- 12
doc(
    slug="api-keys",
    nav="API keys",
    group="Customize",
    eyebrow="Customize · 03",
    title="API keys and environment variables",
    lede="Keys never touch plugins.txt, expansions, registry files, sessions or chat logs. The Vault only tells you which environment variable to set and gives an example command; your shell or OS handles the secret.",
    read=6,
    body=(
        "<h2>Which entries need a key</h2>"
        "<p>An entry requires a key only when its type is <code>mcp</code> and its id contains one of these twelve hints:</p>"
        + code("supabase notion figma firecrawl exa tavily apify github meshy context7 openai anthropic")
        + "<p>Examples: <code>github-mcp</code>, <code>figma-context</code>, <code>context7</code>, <code>exa-mcp</code>, <code>notion-mcp</code>, <code>supabase-mcp</code>. Skills, plugins and agents never require a Vault-managed key, and an MCP with none of the hints is treated as keyless.</p>"
        + "<h2>Environment variable naming</h2>"
        + code("UNIX_VAULT_<ID>_KEY      where <ID> = id uppercased with non-alphanumerics replaced by _")
        + table(
            ["Entry id", "Environment variable"],
            [
                ["<code>github-mcp</code>", "<code>UNIX_VAULT_GITHUB_MCP_KEY</code>"],
                ["<code>context7</code>", "<code>UNIX_VAULT_CONTEXT7_KEY</code>"],
                ["<code>figma-context</code>", "<code>UNIX_VAULT_FIGMA_CONTEXT_KEY</code>"],
                ["<code>exa-mcp</code>", "<code>UNIX_VAULT_EXA_MCP_KEY</code>"],
            ],
        )
        + "<h2>Setting a key</h2>"
        + code(
            """# Windows (persists for new terminals)
setx UNIX_VAULT_GITHUB_MCP_KEY "your-key-here"

# PowerShell, current window only
$env:UNIX_VAULT_GITHUB_MCP_KEY = "your-key-here"

# macOS / Linux (add to ~/.bashrc or ~/.zshrc to persist)
export UNIX_VAULT_GITHUB_MCP_KEY="your-key-here\""""
        )
        + callout("warn", "Restart your tool.", "Environment changes only apply to processes started after <code>setx</code> or after you edit your shell profile. Reopen your AI client or terminal, then run Settings → <code>8.) Health check</code>.")
        + "<h2>How the Vault surfaces keys</h2>"
        + code(
            """⚙️  Settings  →  7.) API keys & tokens

GitHub MCP · setx UNIX_VAULT_GITHUB_MCP_KEY "your-key-here"
Context7 · setx UNIX_VAULT_CONTEXT7_KEY "your-key-here\""""
        )
        + "<p>During install a keyed MCP is reported as <code>⏸ Name · mcp · needs a key -&gt; env var ENV</code> and the chat report counts needs-key entries as pending in its health line. That is a reminder, not a crash. The separate health check (Settings → 8) tests reachability: an MCP with a URL gets a 5-second HTTP GET and is <code>ok</code> only if that request succeeds with a 2xx/3xx response (a 4xx/5xx status counts as <code>waiting</code>); an MCP with a command checks whether its first word is on <code>PATH</code>. Setting the key in your shell lets the server authenticate when your AI client launches it; run the health check after setting it to see the current state.</p>"
        + "<h2>What is stored on disk</h2>"
        + table(
            ["File", "Contains key values?", "Key-related fields"],
            [
                ["<code>plugins.txt</code>", "Never", "None"],
                ["<code>expansions/...</code>", "Never", "None"],
                ["<code>plugins/database/&lt;id&gt;.json</code>", "Never", "<code>requiresKey</code>, <code>keyEnv</code>"],
                ["<code>sessions/*.md</code>", "Never", "Plugin ids only"],
                ["<code>backups/*.zip</code>", "Never", "Copies registry files with only <code>keyEnv</code> names"],
            ],
        )
        + "<h2>Safety rules in chat</h2>"
        + "<ul>"
        + "<li>Never print, ask for, echo or store a real key, token or password.</li>"
        + "<li>Show only the environment variable name and a placeholder such as <code>\"your-key-here\"</code>.</li>"
        + "<li>If a user pastes a secret, do not repeat it, do not save it, and suggest rotating it.</li>"
        + "<li>The web app API never stores keys either; it only derives <code>requiresKey</code> and <code>keyEnv</code> from the same hints.</li>"
        + "</ul>"
        + callout("tip", "Rotating a key", "Overwrite the environment variable with the new value, restart the tool, and run the health check. No Vault file needs editing.")
    ),
)

# --------------------------------------------------------------------------- 13
doc(
    slug="import-export",
    nav="Import & export",
    group="Share & run",
    eyebrow="Share & run · 01",
    title="Sharing setups: export and import",
    lede="Option 6 writes a portable zip of your setup. Option 5 imports catalog lines or an MCP JSON file. Both return you to the Main Menu with a single result line — here is what goes in and what must be true for an import to succeed.",
    read=7,
    body=(
        "<h2>Export — Main menu 6 (S12)</h2>"
        + code("Exported: exports/unix-vault-20261224-093012.zip")
        + "<p>The chat protocol creates <code>exports/unix-vault-&lt;YYYYmmdd-HHMMSS&gt;.zip</code> in the vault home and replies with that relative line, a blank line and S01. In the interactive CLI, Main Menu → <code>6</code> runs <code>export_setup()</code>, which prints the full path instead (<code>Exported: &lt;vault home&gt;\\exports\\unix-vault-&lt;stamp&gt;.zip</code>).</p>"
        + "<h3>What is inside the export zip</h3>"
        + code(
            """vault.json
plugins.txt
agent.md
rules.md
skill.md
expansions/<name>.txt"""
        )
        + callout("info", "Export vs backup.", "Export is for sharing your catalog, instructions and packs. Backup (Settings → 10 → 1) adds <code>plugins/database/*.json</code> so you can restore installed state. Neither zip contains API key values or downloaded plugin files. In both zips, expansion files are stored flat under <code>expansions/</code> (not at their live <code>expansions/expansion database/</code> path), so unzipping an export by hand needs the pack files moved into <code>expansion database/</code> to be loaded.")
        + "<h2>Import — Main menu 5 (S11)</h2>"
        + code("Path to file (plugins.txt, plugin list.txt, mcp.json):")
        + "<p>Reply with a path (surrounding double quotes are stripped by the CLI; the chat contract also ignores surrounding spaces). Relative paths resolve from the process's current directory (launch from the vault folder to use vault-relative paths); absolute paths work too. The decision is made by the file extension: <code>.json</code> takes the JSON branch, anything else the text branch.</p>"
        + table(
            ["Input file", "How it is read", "What is imported"],
            [
                ["<code>*.json</code>", "Parsed as JSON. If parsing fails: <code>Not valid JSON.</code> (in the CLI, a JSON array or other non-object top level is not handled and can raise an error).", "The <code>mcpServers</code> object (or the top-level object when there is no <code>mcpServers</code> key). Each dict-valued server whose name is not already a catalog id is appended as type <code>mcp</code>, id <code>name</code> verbatim, display name <code>name</code>, description <code>imported from &lt;filename&gt;</code>."],
                ["Any other extension", "Read as UTF-8 text (invalid bytes replaced). No JSON parsing, so <code>Not valid JSON.</code> cannot occur here.", "Lines that split on <code>|</code> into exactly five fields <code>id | type | name | source | what it does</code> (fields are trimmed; contents are not validated), whose id string is not already in the catalog. Any such line is appended verbatim — even a blank field or non-kebab id, which <code>validate</code> will flag later. Headers and lines with another field count are silently ignored."],
                ["Missing path", "—", "<code>File not found.</code> — nothing imported"],
            ],
        )
        + "<h3>Example — an MCP JSON file</h3>"
        + code(
            """{
  "mcpServers": {
    "weather": {
      "command": "npx",
      "args": ["-y", "@example/weather-mcp"]
    },
    "docs": {
      "url": "https://example.com/mcp"
    }
  }
}"""
        )
        + "<p>Imported servers keep the JSON key exactly as written as their id. Use kebab-case keys such as <code>weather-mcp</code>: validation requires ids to match <code>^[a-z0-9][a-z0-9-]*$</code>, and the importer does not rename or lower-case them for you. The CLI importer appends any non-existing dict-valued key even if it breaks that pattern (so <code>validate</code> will flag it later); the host web app's <code>import_text()</code> skips ids that fail its kebab-case check. The source is <code>url</code>, or <code>command</code> plus its <code>args</code> joined by spaces, or the literal <code>imported</code>; the description is <code>imported from &lt;filename&gt;</code>. Existing ids are skipped silently.</p>"
        + "<h3>Example — catalog lines</h3>"
        + code(
            """my-weather-mcp | mcp | Weather MCP | npx @example/weather-mcp | forecast lookup for any city
my-agent | agent | My Agent | github.com/me/my-agent | minimal terminal agent"""
        )
        + "<h3>Result lines</h3>"
        + code(
            """Imported 2 entries.        + blank + S01    (success — N may be 0 if every id already existed)
File not found.            + blank + S01    (the path does not exist)
Not valid JSON.            + blank + S01    (a .json file could not be parsed)"""
        )
        + "<h2>After importing</h2>"
        + "<ul>"
        + "<li>The per-type list views are regenerated automatically.</li>"
        + "<li>New entries appear at the end of <code>plugins.txt</code> and therefore at the end of the picker.</li>"
        + "<li>Run <code>python vault.py validate</code> if you added entries by hand or want to double-check ids, registry and expansions.</li>"
        + "<li>Imports never install anything — select and install as usual.</li>"
        + "</ul>"
        + "<h2>Round-trip example</h2>"
        + code(
            """# On machine A: Settings → 6 → export becomes exports/unix-vault-20261224-093012.zip
# Copy the zip to machine B and unzip over a fresh vault folder.
# Or copy just plugins.txt lines into a text file and use Main menu → 5 → path."""
        )
        + callout("tip", "Test imports in a sandbox.", "Point <code>UNIX_VAULT_HOME</code> at a disposable copy first so a messy import never touches your real catalog.")
    ),
)

# --------------------------------------------------------------------------- 14
doc(
    slug="cli",
    nav="CLI reference",
    group="Share & run",
    eyebrow="Share & run · 02",
    title="vault.py from the terminal",
    lede="The CLI is the reference implementation behind every chat reply: an interactive menu plus ten subcommands built only on the Python standard library. Use it to validate, sync, install, heal, back up or scaffold plugins.",
    read=10,
    body=(
        "<h2>Invocation</h2>"
        + code(
            """python vault.py                 # interactive menu (default)
python vault.py menu            # same
python vault.py --help          # list subcommands"""
        )
        + "<p>Python 3.10+ (CI runs 3.12). No third-party packages. The CLI always operates on the folder containing <code>vault.py</code>; <code>UNIX_VAULT_HOME</code> only affects the web app integration.</p>"
        + "<h2>Subcommands</h2>"
        + table(
            ["Command", "What it does", "Output"],
            [
                ["<code>menu</code>", "Opens the interactive terminal menu (options 1–10, <code>q</code> quits).", "Plainer terminal wording of the same flow; chat uses the exact S01–S41 templates. Before installing it offers missing companion apps with winget"],
                ["<code>validate</code>", "Checks catalog fields, id format, types, duplicates, registry entries and expansion ids.", "<code>Validation: OK (N entries)</code> or a problem list and exit code 1"],
                ["<code>sync</code>", "Regenerates <code>plugins/plugin list.txt</code>, <code>skill list.txt</code> and <code>mcp list.txt</code>.", "<code>Synced N entries.</code>"],
                ["<code>backup</code>", "Zips catalogs, instructions, expansions and registry.", "Prints the zip path, e.g. <code>...\\backups\\unix-vault-&lt;stamp&gt;.zip</code>"],
                ["<code>list [--type T] [--installed]</code>", "Lists catalog entries as id / type / name / description columns; <code>--type</code> filters. With <code>--installed</code> lists registry entries as id / type / health / on|off.", "Plain aligned columns"],
                ["<code>add &lt;id&gt; &lt;type&gt; &lt;name&gt; &lt;source&gt; [description]</code>", "Appends an entry to <code>plugins.txt</code> and regenerates views.", "<code>Added &lt;id&gt;.</code> (or <code>&lt;id&gt; already in the catalog.</code>)"],
                ["<code>remove &lt;id&gt; [--installed]</code>", "Removes the catalog entry and syncs views; <code>--installed</code> also deletes files and registry JSON.", "<code>Removed &lt;id&gt; from catalog.</code> and optionally <code>Installed files deleted.</code>"],
                ["<code>install &lt;id|all&gt; [--force] [--apps]</code>", "Installs one entry or all; <code>--force</code> re-downloads. Git clones get dependencies prepared and <code>npx</code> commands are prefetched into the npm cache. <code>--apps</code> first installs missing companion apps with <code>winget</code>.", "Per-entry line: mark, name, health, detail, plus <code>needs a key -&gt; env var …</code> and <code>deps: …</code> when relevant; <code>install all</code> ends with <code>Health check: …</code>"],
                ["<code>connect &lt;id|all&gt;</code>", "Re-runs health checks and saves the new health.", "Lines like <code> ✅ Name   ok</code> or <code> ⏸ Name   waiting</code>"],
                ["<code>new &lt;id&gt; [--type T] [--name ...] [--source ...] [--description ...]</code>", "Scaffolds an entry from <code>templates/</code> into <code>plugins/downloaded/&lt;id&gt;/</code> and adds it to the catalog.", "<code>Scaffolded &lt;id&gt; (&lt;type&gt;) in plugins/downloaded/&lt;id&gt;</code>"],
            ],
        )
        + "<h2>Worked examples</h2>"
        + code(
            """# Validate and regenerate views after a manual edit
python vault.py validate
python vault.py sync

# Find things
python vault.py list --type mcp
python vault.py list --installed

# Catalog maintenance
python vault.py add my-skill skill "My Skill" github.com/me/my-skill "short description"
python vault.py remove my-skill --installed

# Install and re-check
python vault.py install all
python vault.py install my-skill --force
python vault.py install blender-mcp --apps     # also winget-install missing Blender
python vault.py connect all

# Scaffold a new plugin from templates
python vault.py new my-plugin --type plugin --name "My Plugin" --source github.com/me/my-plugin --description "does a thing"

# Backup
python vault.py backup"""
        )
        + "<h2>What each install writes</h2>"
        + table(
            ["Kind", "Files"],
            [
                ["git (<code>github.com/…</code>)", "<code>plugins/downloaded/&lt;id&gt;/</code> is a shallow clone, then dependencies are installed (npm/pnpm/yarn, uv/pip) and recorded in <code>prepared</code>, <code>prepManager</code>, <code>prepDetail</code>"],
                ["command", "<code>plugins/downloaded/&lt;id&gt;/command.txt</code>; <code>npx</code> packages are prefetched with <code>npm cache add</code>"],
                ["url / external", "<code>plugins/downloaded/&lt;id&gt;/source.txt</code>"],
                ["always", "<code>plugins/database/&lt;id&gt;.json</code> registry entry"],
            ],
        )
        + callout("info", "Exit codes &amp; wording.", "<code>validate</code> exits 1 when problems exist so it can gate CI. Other commands print a message and exit 0. Unknown ids in <code>install</code> print <code>Unknown id.</code>; <code>remove</code> on a missing id prints <code>Not in catalog.</code>; <code>connect</code> with an empty registry prints <code>Nothing installed.</code>.")
        + "<h2>Scaffolding with templates</h2>"
        + table(
            ["Type", "Template used", "Output"],
            [
                ["<code>skill</code>", "<code>templates/skill.md</code>", "<code>plugins/downloaded/&lt;id&gt;/SKILL.md</code>"],
                ["<code>mcp</code>", "<code>templates/mcp.json</code>", "<code>plugins/downloaded/&lt;id&gt;/mcp.json</code> (with <code>id</code>, <code>name</code>, <code>description</code>, <code>command</code> set)"],
                ["<code>plugin</code> / <code>agent</code>", "<code>templates/plugin.json</code>", "<code>plugins/downloaded/&lt;id&gt;/plugin.json</code>"],
                ["—", "Catalog line added by <code>new</code>", "Name defaults to the id, source to <code>local</code>, description to <code>scaffolded</code> when omitted"],
            ],
        )
        + "<p><code>new</code> refuses an id that already exists (<code>That id already exists.</code>). On the command line, <code>--type</code> is restricted by argparse to the four choices, so an unknown type fails as a usage error before <code>cmd_new</code>'s own <code>Type must be one of (...).</code> check can run. Placeholders such as <code>{{id}}</code>, <code>{{name}}</code>, <code>{{description}}</code> and <code>{{source}}</code> are substituted (for skills in the text, for MCP/plugin/agent metadata where a field equals the placeholder), and the template's own <code>enabled</code>/<code>version</code> defaults are preserved.</p>"
        + "<h2>Chat vs CLI cheat sheet</h2>"
        + table(
            ["Chat (Google/AI screen)", "Terminal equivalent"],
            [
                ["Main 3 Browse", "<code>python vault.py list</code>"],
                ["Main 4 → 8 Health check", "<code>python vault.py connect all</code>"],
                ["Main 4 → 4 Add plugins", "<code>python vault.py add …</code>"],
                ["Main 4 → 5 Remove plugins", "<code>python vault.py remove &lt;id&gt; [--installed]</code>"],
                ["Main 9 Update catalog", "<code>python vault.py sync &amp;&amp; python vault.py validate</code>"],
                ["Main 4 → 10 → 1 Backup", "<code>python vault.py backup</code>"],
            ],
        )
    ),
)

# --------------------------------------------------------------------------- 15
doc(
    slug="web-app",
    nav="Web app & API",
    group="Share & run",
    eyebrow="Share & run · 03",
    title="Web app integration and JSON API",
    lede="The same engine runs the /vault page inside the host web app. The integration folder mirrors the page, JS, CSS, routes, tests and byte-identical seeds of agent.md, rules.md and skill.md.",
    read=8,
    body=(
        "<h2>What the integration includes</h2>"
        + table(
            ["Area", "Files (under <code>integration/app/</code>)"],
            [
                ["Engine module", "<code>modules/unix_vault.py</code> — catalog, picker, suggest, install, registry, expansions, sessions"],
                ["API routes", "<code>routes/vault_api.py</code> — Flask blueprint for <code>/api/vault/*</code>"],
                ["Page + static", "template for <code>/vault</code>, <code>static/js/vault.js</code>, <code>static/css/vault.css</code>"],
                ["Seeds", "<code>vault_seed/agent.md</code>, <code>rules.md</code>, <code>skill.md</code> (byte-identical to the vault's copies), plus seed snapshots of <code>plugins.txt</code> and the two expansion packs"],
                ["Tests", "<code>tests/vault_engine.py</code> (55 checks, including dependency preparation and companion apps) and the app's <code>tests/vault_api.py</code> (26 checks)"],
            ],
        )
        + "<h2>Home folder resolution</h2>"
        + code(
            """if UNIX_VAULT_HOME is set      → use it
else if DATA_DIR is set         → DATA_DIR/vault
else if ~/Downloads/Unix Vault exists → use it
else                            → DATA_DIR/vault  (first-run fallback)"""
        )
        + "<p>At startup the app seeds the home from <code>vault_seed/</code>, copying each item only when it is missing: the master catalog, <code>agent.md</code>, <code>rules.md</code>, <code>skill.md</code> and each expansion file. That is what makes <code>/vault</code> work immediately after install while leaving later edits alone. The three instruction seeds are byte-identical copies of the vault's files; the seed catalog and expansion packs are snapshots and can lag the repository root (the bundled <code>vault_seed/plugins.txt</code> has 90 entries — everything except <code>figcraft</code> — while the root catalog has 91, and the expansion headers differ even though their ids match).</p>"
        + "<h2>API surface</h2>"
        + table(
            ["Method", "Endpoint", "Purpose"],
            [
                ["GET", "<code>/api/vault/state</code>", "Current catalog count, registry state, expansions, listing capacity"],
                ["GET / POST", "<code>/api/vault/catalog</code>", "Read catalog entries / add a catalog entry"],
                ["DELETE", "<code>/api/vault/catalog/&lt;entry_id&gt;?installed=1</code>", "Remove a catalog entry (and its installed files)"],
                ["POST", "<code>/api/vault/suggest</code>", "Keyword suggestions for a description"],
                ["POST", "<code>/api/vault/install</code>", "Install selected ids: clone or marker, prepare dependencies / prefetch <code>npx</code> packages, write registry, run health checks"],
                ["POST", "<code>/api/vault/apps</code>", "<code>{ids}</code> lists missing companion apps and toolchains for the picked MCPs; <code>{ids, install: true}</code> installs them with <code>winget</code> and returns per-app results"],
                ["POST", "<code>/api/vault/toggle</code>", "Flip <code>enabled</code> for an installed entry"],
                ["POST", "<code>/api/vault/health</code>", "Re-check every installed entry"],
                ["POST", "<code>/api/vault/context</code>", "Build the injected instruction context"],
                ["POST / PUT / DELETE", "<code>/api/vault/expansion</code> and <code>/api/vault/expansion/&lt;name&gt;</code>", "Add / edit / remove an expansion"],
                ["POST", "<code>/api/vault/import</code>", "Import catalog lines or <code>mcp.json</code> text"],
                ["POST", "<code>/api/vault/backup</code> / <code>restore</code> / <code>reset</code>", "Zip backup, restore latest, reset with <code>{confirm: \"RESET\"}</code>"],
            ],
        )
        + callout("info", "Admin-only page.", "In the host app, <code>/vault</code> and its API require an admin session. The standalone static site you are reading documents the same behavior but has no server — its catalog explorer and simulator run entirely in your browser with a copy of the 91-entry catalog.")
        + "<h2>Injecting the protocol into sessions</h2>"
        + "<p>When the app starts an AI session with the Vault enabled, it injects the three seed files as context: <code>agent.md</code> (protocol), <code>rules.md</code> (binding rules) and <code>skill.md</code> (skill card). The engine module also lists them so the session knows it can activate the chat menus.</p>"
        + "<h2>Keeping the mirror in sync</h2>"
        + code(
            """# From the Unix Vault repo, after changing files in the vault or in the host app:
powershell -File .\\sync-integration.ps1 -AppDir "C:\\path\\to\\app\""""
        )
        + "<p>The script copies the vault files (including <code>vault_seed/</code>) and refreshes <code>integration/app/</code> from the host app. Commit both sides when the protocol or engine changes.</p>"
        + "<h2>Tests and CI</h2>"
        + code(
            """python vault.py validate
python integration/app/tests/vault_engine.py
python -m py_compile vault.py integration/app/modules/unix_vault.py integration/app/routes/vault_api.py
node --check integration/app/static/js/vault.js"""
        )
        + "<p>CI runs on pushes to <code>main</code>/<code>master</code> and pull requests with Python 3.12 and Node 20. The 55 engine checks cover catalog parsing, suggest, install, dependency preparation, companion apps, npm prefetch, toggle, expansions, capacity, session, catalog edit, state and bootstrap seed. The web app adds its own API checks for the routes above, including <code>/api/vault/apps</code>.</p>"
        + "<p>In the web UI, pressing install first calls <code>/api/vault/apps</code>; if apps are missing it shows a confirmation listing them and, on OK, calls it again with <code>install: true</code> before <code>/api/vault/install</code>. The install list shows each entry's dependency status next to its health badge.</p>"
    ),
)

# --------------------------------------------------------------------------- 16
doc(
    slug="advanced",
    nav="Advanced guide",
    group="Share & run",
    eyebrow="Share & run · 04",
    title="Advanced: extending Unix Vault",
    lede="For when the menus are not enough: design a full expansion pack, ship a custom MCP, change the protocol safely, add an API route, or fork the repo and keep CI green.",
    read=11,
    body=(
        "<h2>Recipe 1 — Design a full expansion pack</h2>"
        "<p>Great packs share three traits: a narrow job, a few rules written as clear instructions, and ids that already exist.</p>"
        "<ol>"
        "<li>List the catalog ids you want. Check each one exists: <code>python vault.py list</code> or look in <code>plugins.txt</code>.</li>"
        "<li>Write 1–3 rules. Start with an action (“when X is picked, also offer Y”), a preference (“prefer skills over agents for UI work”), or a guardrail (“never install two engine MCPs without asking”).</li>"
        "<li>Pick a capacity: 100 for a full-size pack, 20–50 for a small add-on, 0 if you only want rules and grouping.</li>"
        "<li>Create it in chat (Settings → 1) or drop a file in <code>expansions/expansion database/</code>:</li>"
        "</ol>"
        + code(
            """# expansion: Frontend QA
# capacity: 40
# rule: verify every UI change at 1440, 768 and 390 widths before saying it is done
# rule: when taste-skill is picked, also offer Playwright MCP
taste-skill
web-design-guidelines
playwright-mcp
chrome-devtools"""
        )
        + "<p>Validate and re-check capacity:</p>"
        + code(
            """python vault.py validate
python -c "import vault; print('capacity:', vault.listing_limit())\""""
        )
        + callout("tip", "Rule wording matters.", "The suggestion algorithm pulls in entries named in a rule when that pack is touched. Use the entry's exact display name or id so the binding works predictably.")
        + "<h2>Recipe 2 — Ship a custom MCP entry</h2>"
        "<p>MCP sources come in two flavours the health checker understands: a URL endpoint or a command.</p>"
        + code(
            """# URL MCP (health = HTTP GET within 5s)
my-docs-mcp | mcp | My Docs MCP | https://mcp.example.com/mcp | search our internal documentation

# Command MCP (health = first word found on PATH)
my-db-mcp | mcp | My DB MCP | npx @example/db-mcp@latest | read-only SQL over the staging database"""
        )
        + "<p>Add with <code>python vault.py add</code>, validate, then install it from the picker or <code>python vault.py install my-docs-mcp</code>. If the id contains a key hint (for example <code>notion</code>), name the environment variable in the format shown on the <a href=\"api-keys.html\">API keys page</a>.</p>"
        + "<h2>Recipe 3 — Scaffold from templates</h2>"
        + code(
            """python vault.py new my-skill --type skill --name "My Skill" \\
  --source github.com/me/my-skill --description "small focused workflow"
tree plugins/downloaded/my-skill     # SKILL.md
python vault.py list --type skill | Select-String my-skill"""
        )
        + "<p><code>new</code> writes the scaffold into <code>plugins/downloaded/&lt;id&gt;/</code> (<code>SKILL.md</code> for skills, <code>mcp.json</code> for MCPs, <code>plugin.json</code> for plugins and agents), appends the catalog entry and prints <code>Scaffolded &lt;id&gt; (&lt;type&gt;) in plugins/downloaded/&lt;id&gt;</code>. Duplicate ids are refused with <code>That id already exists.</code>; an unknown <code>--type</code> is rejected by argparse as an invalid choice before <code>cmd_new</code> runs (its own <code>Type must be one of (…).</code> check is a second guard).</p>"
        + "<h2>Recipe 4 — Change the chat protocol safely</h2>"
        "<p>The protocol is a literal spec, so changes must be made in four places at once:</p>"
        "<ol>"
        "<li><code>agent.md</code> — the screen template, fill rule, error line and reply table.</li>"
        "<li><code>rules.md</code> — only if a new binding rule is introduced.</li>"
        "<li><code>skill.md</code> — only if trigger or first-step behavior changes.</li>"
        "<li>Host seed copies — <code>app/vault_seed/*.md</code>, then run <code>sync-integration.ps1 -AppDir …</code>.</li>"
        "</ol>"
        + "<p>Then confirm whitespace-sensitive lines with a diff and test every touched screen in a fresh AI session. The section 1a “whitespace hotspots” table in <code>agent.md</code> is the canonical list of literal multiple-space spots.</p>"
        + code(
            """# Quick byte comparison of seed and vault copies (PowerShell)
foreach ($f in 'agent.md','rules.md','skill.md') {
  "$f : $((Get-FileHash $f).Hash -eq (Get-FileHash "C:\\path\\to\\app\\vault_seed\\$f").Hash)"
}"""
        )
        + "<h2>Recipe 5 — Add an API route</h2>"
        "<p>Add the engine function to <code>modules/unix_vault.py</code>, expose it in <code>routes/vault_api.py</code> behind the same admin check as the other routes, call it from <code>static/js/vault.js</code>, then add a check to the API tests and run the full suite.</p>"
        + code(
            """python -m py_compile vault.py integration/app/modules/unix_vault.py integration/app/routes/vault_api.py
node --check integration/app/static/js/vault.js
python integration/app/tests/vault_engine.py"""
        )
        + "<h2>Recipe 6 — Fork and contribute</h2>"
        + code(
            """git clone https://github.com/larppear67-alt/Unix-Vault.git
cd Unix-Vault
git checkout -b feat/my-improvement
# make changes, run validate + engine tests + compile checks
git add -A && git commit -m "feat: my improvement"
git push origin feat/my-improvement"""
        )
        + "<ul>"
        "<li>Keep ids kebab-case and unique; keep <code>plugins.txt</code> fields at five.</li>"
        + "<li>Never commit real keys, downloaded third-party code or local backups.</li>"
        + "<li>Update <code>agent.md</code> when an engine behavior change affects what the chat screens say.</li>"
        + "<li>Run <code>python vault.py validate</code> and <code>python integration/app/tests/vault_engine.py</code> before opening a PR.</li>"
        + "</ul>"
        + callout("info", "This website is part of the repo.", "The static site lives in <code>site/</code> and is generated from <code>site_src/</code>. Rebuild it with <code>python site_src/build.py</code>; the catalog explorer data is generated from <code>plugins.txt</code> so it never drifts.")
    ),
)

# --------------------------------------------------------------------------- 17
doc(
    slug="screens",
    nav="Screen reference",
    group="Reference",
    eyebrow="Reference · 01",
    title="All 41 chat screens at a glance",
    lede="Every response the AI can send while the Vault is active is one of these numbered templates in agent.md. Use this index to jump from a state to its screen and expected next state.",
    read=9,
    body=(
        "<h2>Main flow</h2>"
        + table(
            ["Screen", "Name / purpose", "State after", "Next on valid reply"],
            [
                ["S01", "Main Menu", "<code>MAIN</code>", "1 → S02 · 2 → S09 · 3 → S10 · 4 → S16 · 5 → S11 · 6 → S12 · 7 → S13 · 8 → S14 · 9 → S15 · 10/q → S08"],
                ["S02", "Picker (AI option + entries)", "<code>PICKER</code>", "numbers toggle · s → S03 · d → S06 · b → S01"],
                ["S03", "Picker search prompt", "<code>PICKER_SEARCH</code>", "query → S02 filtered"],
                ["S04", "Describe your project prompt", "<code>SUGGEST_PROMPT</code>", "description → S05"],
                ["S05", "Suggestions (all picks incl. rule extras) + every expansion rule + Selected", "<code>SELECTED</code>", "1 → S41 or S07 · 2 → S02 · 3 → S06R · 4 → S06C"],
                ["S06", "Selected (manual picker)", "<code>SELECTED</code>", "1 → S41 or S07 · 2 → S02 · 3 → S06R · 4 → S06C"],
                ["S06R", "Remove some prompt", "<code>SELECTED_REMOVE</code>", "numbers → S06 or S02"],
                ["S06C", "Custom message prompt", "<code>SELECTED_CUSTOM</code>", "text → re-suggested S05"],
                ["S41", "Companion apps prompt (only when apps/toolchains are missing)", "<code>APPS_PROMPT</code>", "y → install apps with winget, then install + S07 · anything else → install + S07"],
                ["S07", "Install report", "<code>DONE</code>", "normal conversation; trigger reopens"],
                ["S08", "Vault closed.", "<code>OFF</code>", "normal conversation"],
            ],
        )
        + "<h2>Main menu results & prompts</h2>"
        + table(
            ["Screen", "Name / purpose", "State after"],
            [
                ["S09", "Newest session file + Continue with these plugins? (y/n)", "<code>RESUME_PROMPT</code>; y → S41 or S07"],
                ["S10", "Catalog list: <code>Catalog: &lt;N&gt; entries</code> + lines + S01", "<code>MAIN</code>"],
                ["S11", "Import path prompt", "<code>IMPORT_PATH</code>"],
                ["S12", "Export result: <code>Exported: exports/…zip</code> + S01", "<code>MAIN</code>"],
                ["S13", "Search plugins prompt <code>Search:</code>", "<code>SEARCH_MAIN</code>"],
                ["S14", "Help text + S01", "<code>MAIN</code>"],
                ["S15", "Update result: <code>Catalog synced: N entries.</code> + validation + S01", "<code>MAIN</code>"],
                ["S16", "Settings menu", "<code>SETTINGS</code>"],
            ],
        )
        + "<h2>Settings flows</h2>"
        + table(
            ["Screens", "Flow", "Result pattern"],
            [
                ["S17 → S20", "Add expansion: name, ids, capacity, rules", "<code>Expansion '&lt;slug&gt;' saved: &lt;n&gt; plugins, capacity &lt;c&gt;, &lt;r&gt; rules.</code> + S16. Unknown ids add a leading <code>Unknown ids (skipped): …</code> line; if no known id remains, nothing is saved and only that line + S16 is sent"],
                ["S21 → S25", "Edit expansion: pick 1..n, actions menu, add ids / remove ids / set capacity / add rule / clear rules", "<code>Expansion '&lt;slug&gt;' saved: &lt;n&gt; ids, capacity &lt;c&gt;, &lt;r&gt; rules.</code> + S16"],
                ["S26 → S27", "Remove expansion: pick 1..n → confirm (y/n)", "<code>Deleted.</code> + S16 (any non-<code>y</code> reply sends S16 silently)"],
                ["S28 → S32", "Add plugin: id, type, name, source, description", "<code>Added &lt;id&gt; to the catalog.</code> + S16 (or one validation line + S16: required fields, <code>That id already exists.</code> or <code>Type must be one of ('skill', 'mcp', 'plugin', 'agent').</code>)"],
                ["S33 → S34", "Remove plugin: id → delete installed files? (y/n)", "<code>Not in catalog.</code> + S16, or <code>Removed from catalog.</code> + S34 prompt → <code>Installed files deleted.</code> + S16 on <code>y…</code>, otherwise S16 alone"],
                ["S35", "Enable / disable list", "<code>&lt;Name&gt; is now on.</code> / <code>&lt;Name&gt; is now off.</code> + S16"],
                ["S36", "API keys &amp; tokens list", "Result + S16"],
                ["S37", "Health check result", "Result + S16"],
                ["S38", "View installed result", "Result + S16"],
                ["S39", "Backup / restore / reset submenu: <code> 1.) Backup  2.) Restore latest  3.) Reset</code>", "Result + S16; reset → S40"],
                ["S40", "Reset confirm prompt", "<code>Reset done.</code> or <code>Cancelled.</code> + S16"],
            ],
        )
        + "<h2>Exact template samples</h2>"
        + code(
            """S01  🧰 Unix Vault activated.  →  full Main Menu
S08  Vault closed.
S16  ⚙️  Settings  (two spaces after the gear)
S39   1.) Backup  2.) Restore latest  3.) Reset   (two spaces between options)
S40  Type RESET to delete downloaded plugins, registry and cache:
S41  Companion apps for this setup:  →  Install them now with winget? (y/n)
S03  Search:"""
        )
        + callout("info", "Canonical source of truth", "Templates live in <code>agent.md</code>. This table is an index, not a replacement — when writing a reply always copy the fenced template from <code>agent.md</code>.")
    ),
)

# --------------------------------------------------------------------------- 18
doc(
    slug="cheatsheet",
    nav="Cheat sheet",
    group="Reference",
    eyebrow="Reference · 02",
    title="One-page cheat sheet",
    lede="Every reply, trigger, file and command you reach for most, on a single page. Bookmark this one.",
    read=5,
    body=(
        "<h2>Triggers</h2>"
        + code(
            """AUV  ·  Activate Unix Vault  ·  Activate the Unix Vault  ·  Open Unix Vault  ·  /vault
(case-insensitive, from any state → S01 Main Menu)"""
        )
        + "<h2>Main menu — S01</h2>"
        + table(
            ["Reply", "Option", "You get"],
            [
                ["<code>1</code>", "Start a project", "Picker S02 → Selected loop → S41 (if apps missing) → install S07"],
                ["<code>2</code>", "Resume last session", "S09 newest session file + y/n → S41 or S07"],
                ["<code>3</code>", "Browse catalog", "S10 all 91 entries with ids"],
                ["<code>4</code>", "Settings", "S16"],
                ["<code>5</code>", "Import setup", "S11 path prompt → Imported N entries"],
                ["<code>6</code>", "Export / share setup", "S12 Exported: exports/…zip"],
                ["<code>7</code>", "Search plugins", "S13 Search: → matches"],
                ["<code>8</code>", "Help", "S14 how Unix Vault works"],
                ["<code>9</code>", "Update catalog", "S15 synced + validation"],
                ["<code>10</code> / <code>q</code>", "Close vault", "S08 Vault closed."],
            ],
        )
        + "<h2>Picker &amp; Selected</h2>"
        + table(
            ["Where", "Reply", "Effect"],
            [
                ["Picker S02", "<code>1</code>", "AI will suggest → S04"],
                ["Picker S02", "<code>n</code> (2…top)", "Toggle entry n; <code>✅</code> marks picks"],
                ["Picker S02", "<code>s</code>", "Search prompt S03; matches in catalog order"],
                ["Picker S02", "<code>d</code>", "Go to Selected (or Nothing selected yet.)"],
                ["Picker S02", "<code>b</code>", "Back to Main Menu"],
                ["Selected", "<code>1</code>", "<code>1.) Let's start working!</code> → install"],
                ["Selected", "<code>2</code>", "Add more → picker with ✅"],
                ["Selected", "<code>3</code>", "Remove some → positions in Selected list"],
                ["Selected", "<code>4</code>", "Custom message → re-suggest"],
            ],
        )
        + "<h2>Settings — S16</h2>"
        + table(
            ["Reply", "Option", "Reply", "Option"],
            [
                ["<code>1</code>", "Add expansion", "<code>6</code>", "Enable / disable plugins"],
                ["<code>2</code>", "Edit expansion", "<code>7</code>", "API keys &amp; tokens"],
                ["<code>3</code>", "Remove expansion", "<code>8</code>", "Health check"],
                ["<code>4</code>", "Add plugins", "<code>9</code>", "View installed"],
                ["<code>5</code>", "Remove plugins", "<code>10</code>", "Backup / restore / reset"],
                ["<code>b</code>", "Back to Main Menu", "", ""],
            ],
        )
        + callout("warn", "Reset needs the exact word.", "Settings → 10 → 3 → type <code>RESET</code> in capitals. Anything else cancels.")
        + "<h2>Files</h2>"
        + table(
            ["Path", "What it is"],
            [
                ["<code>plugins.txt</code>", "Master catalog — 91 entries, 5 fields per line"],
                ["<code>plugins/downloaded/&lt;id&gt;/</code>", "Installed clone or <code>command.txt</code> / <code>source.txt</code>"],
                ["<code>plugins/database/&lt;id&gt;.json</code>", "Registry of installed entries"],
                ["<code>sessions/&lt;stamp&gt;-&lt;slug&gt;.md</code>", "Session plan saved by each install and resume run"],
                ["<code>expansions/expansion database/*.txt</code>", "Expansion packs (2 shipped; export and backup zips store them flat as <code>expansions/&lt;name&gt;.txt</code>)"],
                ["<code>backups/unix-vault-&lt;stamp&gt;.zip</code>", "Settings backup"],
                ["<code>exports/unix-vault-&lt;stamp&gt;.zip</code>", "Shared setup export"],
                ["<code>agent.md</code> / <code>rules.md</code> / <code>skill.md</code>", "The chat contract, injected at session start"],
            ],
        )
        + "<h2>Environment</h2>"
        + code(
            """UNIX_VAULT_HOME                     vault folder for the web app / integration
UNIX_VAULT_<ID>_KEY                 key for MCP entries that need one
UNIX_VAULT_GITHUB_MCP_KEY           example for github-mcp
UNIX_VAULT_CONTEXT7_KEY             example for context7"""
        )
        + "<h2>Numbers worth remembering</h2>"
        + code(
            """91 catalog entries     29 plugins · 28 MCPs · 18 skills · 16 agents
41 chat screens        S01–S41
100 base listing slots + 100 per shipped expansion = 300 capacity
up to 6 initial suggestion picks + rule extras    59 stop words
5-second timeout      MCP URL health checks (ok only on 2xx/3xx)
12 key hints          supabase notion figma firecrawl exa tavily apify github meshy context7 openai anthropic"""
        )
        + callout("tip", "Test your knowledge.", "The <a href=\"../learn/index.html\">course</a> has a checkpoint for every row on this page — and a final capstone that asks you to set up a whole project from memory.")
    ),
)

# --------------------------------------------------------------------------- 19
doc(
    slug="troubleshooting",
    nav="Troubleshooting",
    group="Reference",
    eyebrow="Reference · 03",
    title="Troubleshooting & error messages",
    lede="Every error line the Vault can show, what it means, and how to fix it. Find your message, apply the fix, and return to the screen you came from.",
    read=9,
    body=(
        "<h2>Main menu &amp; picker</h2>"
        + table(
            ["Message", "Cause", "Fix"],
            [
                ["<code>I didn't get that. Reply with a number 1-10, or 'q' to quit.</code>", "Reply wasn't a valid Main menu option", "Send a number 1–10 or q; S01 is reprinted with the line."],
                ["<code>No such number.</code>", "Number is outside the current picker view (1..top, where 1 is AI suggest)", "Choose a number shown in the list; reprint S02."],
                ["<code>Nothing selected yet.</code>", "Replied d in the picker without toggling anything", "Pick at least one entry, or use 1.) AI will suggest."],
                ["<code>I didn't get that. Reply with a number, or s / d / b.</code>", "Unrecognised picker reply", "Use a number, s, d or b."],
                ["<code>No matches.</code>", "Picker search Q matched nothing", "Press b to go back to the picker (or search again)."],
                ["<code>Pick 1-4.</code>", "Selected reply wasn't 1–4", "Reply 1, 2, 3 or 4."],
            ],
        )
        + "<h2>Session, import, export, search</h2>"
        + table(
            ["Message", "Cause", "Fix"],
            [
                ["<code>No sessions yet.</code>", "Main 2 with no <code>sessions/*.md</code>", "Start a project first (Main 1) and complete an install."],
                ["<code>File not found.</code>", "Import path doesn't exist", "Check the path and letter casing, then try Main 5 again."],
                ["<code>Not valid JSON.</code>", "A <code>.json</code> import file fails to parse as JSON (a <code>.txt</code> file is never parsed as JSON)", "Fix the JSON syntax or save the lines as a <code>.txt</code> file."],
                ["<code>Imported 0 entries.</code>", "Nothing new was imported — every id already existed, or the file had no valid lines", "Nothing to do — ids are skipped, not overwritten."],
                ["<code>No matches.</code>", "Main 7 search or picker <code>s</code> search matched nothing", "Try a broader term such as design, memory, browser or blender."],
                ["<code>No backups.</code>", "Restore latest with no zip in <code>backups/</code>", "Create one with Settings → 10 → 1.) Backup first."],
            ],
        )
        + "<h2>Settings: expansions</h2>"
        + table(
            ["Message", "Cause", "Fix"],
            [
                ["<code>No expansions yet.</code>", "Settings 2 or 3 with an empty expansion database (followed by blank + S16)", "Use 1.) Add expansion first."],
                ["<code>Unknown ids (skipped): …</code>", "Ids at S18 aren't in plugins.txt", "Check spelling or add the plugins first. Known ids are still saved with the normal saved line; if no known id remains, nothing is saved and only this line + blank + S16 is shown."],
                ["<code>Pick 1-3.</code>", "Invalid backup/restore/reset choice", "Reply 1, 2 or 3."],
                ["<code>Pick 1-10 or b.</code>", "Invalid Settings choice (S16 is re-sent with it)", "Reply 1–10 or b."],
                ["Invalid edit/remove/toggle choice", "Not a number shown in the S21, S22, S23 or S26 list", "The list is simply re-sent with no extra error line; choose a displayed number."],
            ],
        )
        + "<h2>Settings: plugins &amp; registry</h2>"
        + table(
            ["Message", "Cause", "Fix"],
            [
                ["<code>id, name and source are required.</code>", "Settings 4: one of id, name or source was empty at the fifth prompt", "Repeat Settings 4 with those three fields filled. (No kebab-case regex runs in chat; <code>validate</code> catches malformed ids later.)"],
                ["<code>That id already exists.</code>", "Settings 4: add plugin id is already in the catalog", "Choose a new id or remove the old entry first."],
                ["<code>Type must be one of ('skill', 'mcp', 'plugin', 'agent').</code>", "Settings 4: type wasn't one of the four (matched case-insensitively)", "Reply with exactly one of the four types."],
                ["<code>Not in catalog.</code>", "Settings 5: remove plugin id isn't in the catalog", "Check the id with Browse or Search."],
                ["<code>Nothing installed yet.</code>", "Settings 6/8/9 with an empty registry", "Install something first via Start a project."],
                ["<code>No plugin needs a key right now.</code>", "Settings 7 with no installed keyed MCP", "Install a keyed MCP if you expected one; otherwise nothing to do."],
                ["<code>id must be kebab-case</code> (web API HTTP 400)", "Web app add-catalog request with a bad id", "Use lowercase letters, digits and hyphens, e.g. <code>my-tool</code>."],
            ],
        )
        + "<h2>Installs &amp; health</h2>"
        + table(
            ["Symptom", "Likely cause", "Fix"],
            [
                ["<code>⏸ … needs a key -&gt; env var …</code>", "MCP id contains a key hint", "Set the variable (see API keys) and re-run Health check."],
                ["<code>⏸ … · waiting</code> after health check", "Folder empty, URL request failed or returned 4xx/5xx within 5s, or command not on PATH", "Run <code>python vault.py install &lt;id&gt; --force</code>, check network or install the executable."],
                ["<code>❌ … failed</code> in the chat install report", "A selected non-key entry did not end installed and healthy, or an install error occurred; the chat template shows its failed form (the CLI's own <code>install</code> output uses marks instead of this line). External connectors with health <code>external</code> count as installed", "Retry the entry or run <code>python vault.py install &lt;id&gt; --force</code>; other entries in the batch are still processed."],
                ["GitHub clone empty", "No git, no network, or bad repo path", "Install git / check the URL in the source field; retry install."],
                ["S41 lists an app you already have", "The app is installed somewhere the detector doesn't check (non-standard drive, portable build) or wasn't detected on PATH", "Answer n to skip it, or use <code>python vault.py install &lt;id&gt; --apps</code> only when needed. Detection checks PATH commands and the standard Windows install folders."],
                ["Companion app failed in CLI / web install", "<code>winget</code> missing, non-Windows system, or winget exited non-zero (timeout 900 s per app)", "Install the app from its own site, then re-run health checks; the Vault install itself still finishes."],
                ["<code>deps: npm not found</code> / <code>uv not found - install uv first</code> / <code>npm failed: …</code>", "Dependency preparation ran after a clone but the toolchain was missing or the install command failed. The entry is still installed; <code>prepared</code> stays false and <code>prepDetail</code> records why", "Install Node.js / uv (Settings or S41 offers the toolchain), then remove and reinstall the entry, or run the package manager manually in <code>plugins/downloaded/&lt;id&gt;/</code>."],
                ["<code>deps: npm failed: 404 …</code> for an <code>npx</code> command MCP", "The package isn't published on npm under that name, or npm is offline. The command marker is written and health still depends on <code>npx</code> being on PATH", "Check the source string or run the command once manually; prefetch failure never marks the MCP failed."],
                ["<code>package.json is not valid JSON</code>", "The cloned repo's manifest is malformed", "Fix the clone or use another source; nothing was installed into <code>node_modules/</code>."],
                ["A keyed entry needs a different env var claimed by another tool", "Naming is fixed", "Rename the variable via your client config, or alias it in the shell."],
            ],
        )
        + "<h2>Validation problems</h2>"
        + code(
            """python vault.py validate
Validation: 2 problem(s)
  - plugins.txt:14: expected 5 fields, got 4
  - expansion ui-pack: unknown id my-missing-id"""
        )
        + "<ul>"
        + "<li><strong>expected 5 fields, got K</strong> — a catalog line is missing a <code>|</code> field or has an extra one.</li>"
        + "<li><strong>bad id</strong> — ids must start with a lowercase letter or digit and contain only lowercase letters, digits and hyphens.</li>"
        + "<li><strong>unknown type</strong> — use <code>skill</code>, <code>mcp</code>, <code>plugin</code> or <code>agent</code>.</li>"
        + "<li><strong>duplicate id</strong> — two catalog lines share an id; remove or merge one.</li>"
        + "<li><strong>registry x: not in catalog</strong> — an installed entry has no catalog line. Remove the stale registry file or restore its catalog entry.</li>"
        + "<li><strong>expansion name: unknown id x</strong> — the pack lists an id that isn't in the catalog. Remove the line or add the entry.</li>"
        + "</ul>"
        + "<h2>Chat protocol issues</h2>"
        + table(
            ["Problem", "Fix"],
            [
                ["AI asks you to run <code>python vault.py</code> after AUV", "It hasn't loaded <code>agent.md</code>/<code>rules.md</code>/<code>skill.md</code> — inject them and say AUV again."],
                ["AI collapses spacing (e.g. one space in Settings)", "Re-read section 1a (whitespace hotspots) in agent.md; copy templates from the file."],
                ["AI installs before Selected → 1", "Binding rule 13: install only on <code>1.) Let's start working!</code> (or y on S09). S41 only installs apps after its own y reply. Reset the state with AUV."],
                ["AI explains what happened after a screen", "Contract rule 2/3: one screen per message, no extra text."],
            ],
        )
    ),
)

# --------------------------------------------------------------------------- 20
doc(
    slug="docs-faq",
    nav="Doc FAQ",
    group="Reference",
    eyebrow="Reference · 04",
    title="Questions about this website &amp; docs",
    lede="How this static site is built, how its data stays accurate, how to run it locally and how to contribute docs, lessons or catalog data.",
    read=5,
    body=(
        "<h2>How was this site built?</h2>"
        "<p>It is a dependency-free static site in <code>site/</code>: plain HTML generated by <code>site_src/build.py</code> from Python content modules in <code>site_src/</code>, one shared CSS file, one small JavaScript file and self-hosted open-source fonts (Space Grotesk, Manrope, JetBrains Mono — all SIL Open Font License). The visual direction is a dark slate-teal glass interface: frosted panels, pill navigation, circular stat badges and a single ember-orange accent with teal highlights.</p>"
        + "<h2>Where did the logo and design come from?</h2>"
        "<p>Both were created for Unix Vault in FigCraft. The editable design file and exported assets live in <code>figcraft/unix-vault-website.figcraft</code>, <code>figcraft/unix-vault-homepage.png</code>, <code>figcraft/unix-vault-logo-lockup.svg</code> and <code>figcraft/unix-vault-card.figcraft</code>; the site itself uses <code>site/assets/img/logo-mark.svg</code>, <code>site/assets/img/logo-lockup.svg</code> and <code>site/assets/img/favicon.svg</code>. The logo is the hexagon “vault” mark with a glowing V core and a teal node.</p>"
        + "<h2>How does the catalog explorer stay accurate?</h2>"
        "<p><code>site/assets/js/catalog-data.js</code> is generated straight from <code>plugins.txt</code> by the build script, so the 91 names, types, descriptions and counts on the landing page are the real catalog. Rebuild after catalog changes:</p>"
        + code("python site_src/build.py")
        + "<h2>How do I run the site locally?</h2>"
        + code(
            """cd site
python -m http.server 8080
# open http://localhost:8080/"""
        )
        + "<p>Any static file server works — all pages use relative links and assets so the site can also be dropped into a GitHub Pages project path, Netlify, Cloudflare Pages or an S3 bucket.</p>"
        + "<h2>How do docs pages get their table of contents?</h2>"
        "<p>The build extracts every <code>&lt;h2&gt;</code> heading from a page's body and generates right-hand anchor links (hidden below 1180px). Code blocks get copy buttons via <code>site.js</code>. Headings are the only manual anchors you need to think about.</p>"
        + "<h2>How do the lessons track progress?</h2>"
        "<p>Each lesson has a “Mark done” button. Progress is stored in your browser's <code>localStorage</code> under the key <code>unix-vault-course-v1</code>; nothing is sent anywhere. The lesson plan, sidebar progress bars and module cards update from that one object. Clearing site data resets progress.</p>"
        + "<h2>Can I contribute a lesson or doc page?</h2>"
        + "<p>Yes. Docs live in <code>site_src/content_docs.py</code> (1–10) and <code>content_docs2.py</code> (11–20). Lessons live in <code>site_src/lessons_a.py</code> through <code>lessons_j.py</code> — ten lessons per module, loaded by <code>curriculum.py</code>. Each lesson is a dictionary with <code>num</code>, <code>title</code>, <code>module</code>, <code>goal</code>, <code>steps</code> (list of tutorial steps), <code>explain</code>, <code>how</code> and <code>check</code>. Run <code>python site_src/build.py</code> and check the output summary for 100 lessons and 20 docs pages.</p>"
        + "<h2>Is there a 404 page?</h2>"
        + "<p>Yes — <code>site/404.html</code>. Most hosts pick it up automatically for missing paths.</p>"
        + "<h2>Is the site's chat simulator a real AI?</h2>"
        + "<p>No. It is a small JavaScript state machine that mirrors the deterministic parts of the protocol — menu routing, picker toggles, the actual <code>suggest()</code> algorithm (including stop words, fallback picks and expansion rules) and simulated installs. Nothing is installed or saved on disk from the simulator; the real Vault runs through <code>vault.py</code> or the web app engine.</p>"
    ),
)
