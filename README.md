# Unix Vault

Unix Vault is a local catalog and installer for AI tooling - MCP servers, skills, plugins and agents. It works as a strict chat menu inside an AI assistant, as a terminal CLI (`vault.py`), and as a `/vault` page in the web app. A complete static website - landing page, interactive chat simulator, 20 documentation pages and a 100-lesson course - lives in `site/` and is generated from `site_src/`.

**Contents**

- [How to use it](#how-to-use-it)
- [Chat protocol](#chat-protocol)
- [Main menu reference](#main-menu-reference)
- [Settings menu reference](#settings-menu-reference)
- [How AI suggestions work](#how-ai-suggestions-work)
- [Companion apps and dependency preparation](#companion-apps-and-dependency-preparation)
- [Catalog format](#catalog-format)
- [Expansions](#expansions)
- [Registry and health](#registry-and-health)
- [Sessions](#sessions)
- [API keys](#api-keys)
- [Files and folders](#files-and-folders)
- [CLI reference](#cli-reference)
- [Web app integration](#web-app-integration)
- [Website and local preview](#website-and-local-preview)
- [Maintenance and CI](#maintenance-and-ci)
- [License](#license)

## How to use it

**Unix Vault** is a local catalog and installer for AI tooling - MCP servers, skills, plugins and agents. To use it in chat, say `Activate Unix Vault` or its shorthand `AUV` (you can also say `open Unix Vault` or `/vault`): the assistant itself replies with the Vault menu, starting `🧰 Unix Vault activated.`, and waits for your reply. The Main Menu is `1.) Start a project`, `2.) Resume last session`, `3.) Browse catalog`, `4.) Settings`, `5.) Import setup`, `6.) Export / share setup`, `7.) Search plugins`, `8.) Help`, `9.) Update catalog`, `10.) Close vault` (or `q`). Reply with a number to choose; to open the same menu from a terminal or the web app, run `python vault.py` or visit `/vault`.

Choose `1.) Start a project` to open the picker: `1.) ✨ AI will suggest` is always first, followed by catalog entries numbered from `2.)` as `Name · type · what it does`. Reply with a number to toggle a pick (`✅` marks it), `s` to search, `d` when you are done, or `b` to go back. Picking `1.) AI will suggest` asks you to describe your project; reply with a prompt (a long one is fine) and the Vault suggests ranked entries with reasons, plus any entries required by binding expansion rules. The `Selected:` screen then repeats `1.) Let's start working!`, `2.) Add more`, `3.) Remove some` and `4.) Custom message` until you choose `1`. Only then does it ask about anything missing: if a picked MCP needs a companion app (Blender, Roblox Studio, Unity Hub, Epic Games Launcher, Godot, Figma, Google Chrome) or toolchain (Node.js LTS, uv, Python 3.12, Docker Desktop, Deno, Bun) that is not installed, screen S41 lists every missing app with its `winget` id and asks `Install them now with winget? (y/n)`. Then it installs the picks into `plugins/downloaded/` (GitHub repos are shallow-cloned and their dependencies prepared with npm/pnpm/yarn, uv or pip; `npx` MCP packages are prefetched into the npm cache), registers them in `plugins/database/`, health-checks every entry (MCPs probe their URL or command; other types check that their folder is non-empty), saves the session under `sessions/`, and asks what you are building first.

`4.) Settings` manages the rest: add, edit or remove expansions; add or remove catalog plugins; enable or disable installed plugins; view API key instructions; run a health check; view installed entries; and back up, restore or reset. API keys are never stored in catalog or registry files - set the environment variable shown (for example `setx UNIX_VAULT_GITHUB_MCP_KEY "your-key"` on Windows) and restart the tool. From a terminal, `python vault.py validate` checks the catalog, registry and expansions, `python vault.py sync` regenerates the per-type list files, and `.\sync-integration.ps1` mirrors the web app copy in `integration/`.

## Chat protocol

`agent.md`, `rules.md` and `skill.md` are injected into a session so any AI can act as the Vault interface.

- **Triggers** (case-insensitive): `Activate Unix Vault`, `Activate the Unix Vault`, `AUV` (short for Activate Unix Vault), `Open Unix Vault`, `/vault`.
- **One screen per message.** The assistant prints the current screen itself from `agent.md`, then stops and waits. It never opens a terminal or asks you to run `vault.py`.
- **Strict templates.** Screens are numbered `S01`-`S41` in `agent.md`. Each has an exact text template, a fill rule, an error line and a `Reply -> Next -> State` table. `AUV`-triggered Main Menu is `S01`. S41 is the optional companion-apps prompt that can appear between Selected (or a resumed session) and the install report; it is skipped entirely when nothing is missing.
- **No extra text.** While the Vault is open, replies carry only the template text (placeholders filled); multiple spaces are literal (for example `⚙️  Settings` has two spaces).
- **Invalid replies.** A menu screen is re-sent with its error line (for example `Pick 1-4.`); a prompt is re-sent unchanged.
- **`rules.md`** makes these rules binding and adds safety rules: no secrets in chat, one failed install or dependency preparation never blocks the batch, every MCP is health-checked, and missing companion apps are only installed after the S41 `y` confirmation.
- **`skill.md`** is the `unix-vault` skill card describing when and how to render the Vault menu.

## Main menu reference

| Option | What it does |
|---|---|
| `1.) Start a project` | Opens the catalog picker (`1.) ✨ AI will suggest` + entries). Picks go to the Selected screen and install after `1.) Let's start working!` (with S41 first when companion apps or toolchains are missing). |
| `2.) Resume last session` | Shows the newest `sessions/*.md` file and asks `Continue with these plugins? (y/n)`. On `y` it checks missing companion apps (S41 if any), then re-installs those catalog entries as a resumed session. |
| `3.) Browse catalog` | Prints `Catalog: <N> entries` and one line per entry: ` Name · type · what it does  [id]`. |
| `4.) Settings` | Opens the Settings menu (see below). |
| `5.) Import setup` | Asks for a path to `plugins.txt`, `plugin list.txt` or `mcp.json`; imports new entries and reports `Imported <N> entries.` |
| `6.) Export / share setup` | Writes `exports/unix-vault-<YYYYmmdd-HHMMSS>.zip` with `vault.json`, `plugins.txt`, `agent.md`, `rules.md`, `skill.md` and the expansions stored flat as `expansions/<name>.txt`. |
| `7.) Search plugins` | Asks for `Search:` and lists entries whose name, type, description or id contains the query (case-insensitive), or `No matches.` |
| `8.) Help` | Shows how the Vault works and returns to the Main Menu. |
| `9.) Update catalog` | Regenerates the per-type list views, validates, and prints `Catalog synced: <N> entries.` + `Validation: OK (<N> entries)`. |
| `10.) Close vault` | Prints `Vault closed.` and ends the Vault UI (also `q` in the terminal menu). |

## Settings menu reference

| Option | What it does |
|---|---|
| `1.) Add expansion` | Asks for name, plugin ids, capacity (default 100) and optional `;`-separated rules; saves `expansions/expansion database/<slug>.txt`. |
| `2.) Edit expansion` | Pick an expansion, then add ids, remove ids, set capacity, add a rule, or clear its rules. |
| `3.) Remove expansion` | Pick an expansion, confirm with `y/n`, deletes its file (`Deleted.`). |
| `4.) Add plugins` | Prompts for id (labelled kebab-case), type, name, source and description. The chat flow checks required fields, duplicate ids and type (no id regex in chat); the entry is appended to `plugins.txt` and the list views are regenerated. |
| `5.) Remove plugins` | Removes an entry from `plugins.txt`; optionally also deletes `plugins/downloaded/<id>/` and `plugins/database/<id>.json`. |
| `6.) Enable / disable plugins` | Lists installed entries as `<Name> [<id>] - on/off` and toggles the chosen one. |
| `7.) API keys & tokens` | Lists installed entries that need a key and shows the `setx <ENV_VAR> "your-key-here"` command. Never prints or stores key values. |
| `8.) Health check` | Re-checks every installed entry and saves each as `ok`, `waiting` or `external`, showing `✅` / `⏸` / `ℹ️` marks. |
| `9.) View installed` | Lists installed entries with mark, name, type, on/off state and `installedAt` timestamp. |
| `10.) Backup / restore / reset` | `1.` Backup zip (catalogs, instructions, expansions and registry), `2.` Restore latest backup (extracts the newest zip into the Vault root; reports `No backups.` when none exist), `3.` Reset (requires typing `RESET`; empties `plugins/downloaded`, `plugins/database` and `plugins/cache`). |
| `b.) Back` | Returns to the Main Menu. |

## How AI suggestions work

When you pick `1.) ✨ AI will suggest` and describe your project:

1. The description is split into lowercase alphanumeric words longer than 2 characters, skipping 59 common filler words (such as `the`, `and`, `with`, `your`, `need`).
2. Every catalog entry is scored by how many of those words occur as whole words in its `name + description + type + source`.
3. Entries are ranked by score (descending), then by name (A-Z); up to **6** picks are shown.
4. If nothing matches, six popular defaults are used: `taste-skill`, `superpowers`, `context7`, `playwright-mcp`, `repomix`, `planning-with-files`.
5. **Expansion rules are binding.** For every expansion whose ids intersect the picks, entries whose name or id appears in a rule are added to the picks. All rules of expansions with rules are listed under `Expansion rules in effect (follow them):` (at most 8).
6. Each suggestion shows ` · matches: word, word` (up to 3 words) or ` · popular default`. The `Selected:` block lists the final picks.

The Selected screen repeats until you choose `1.) Let's start working!`:

```text
Selected:
 1.) Claude in Chrome · mcp
 2.) Playwright MCP · mcp
 3.) Roblox Studio MCP · mcp

 1.) Let's start working!
 2.) Add more
 3.) Remove some
 4.) Custom message
```

- `2` returns to the picker with current picks marked `✅`.
- `3` asks which Selected numbers to remove (e.g. `5, 6`).
- `4` asks for a custom message, re-runs the suggestions and shows them with `Re-suggested from your message.`

## Catalog format

`plugins.txt` is the master catalog. Each non-comment line has five ` | `-separated fields:

```text
# id | type | name | source | what it does
taste-skill | skill | TasteSkill | github.com/Leonxlnx/taste-skill | art direction + real imagery + browser check at 1440/768/390
playwright-mcp | mcp | Playwright MCP | npx @playwright/mcp@latest | real browser control via accessibility snapshots
```

| Field | Rules |
|---|---|
| `id` | Unique lowercase kebab-case (`^[a-z0-9][a-z0-9-]*$`); also the install folder name. |
| `type` | One of `skill`, `mcp`, `plugin`, `agent`. |
| `name` | Display name shown in menus and suggestions. |
| `source` | `github.com/owner/repo` (shallow git clone), a command starting with `npx`, `uvx`, `node`, `python`, `python3`, `docker`, `deno` or `bun`, an `http(s)://` MCP URL, or anything else (built-in/external, recorded in `source.txt`). |
| `what it does` | Short description shown in menus. |

- Lines starting with `#` are comments and are ignored.
- Current catalog: **91 entries** - 29 plugins, 28 MCP servers, 18 skills, 16 agents.
- `plugins/plugin list.txt`, `plugins/skill list.txt` and `plugins/mcp list.txt` are generated views; regenerate them with `python vault.py sync` (or any add/remove/import action).

## Expansions

Expansions are named packs of catalog ids **plus rules that change how the Vault lists and responds**. Every expansion lives in `expansions/expansion database/<slug>.txt`:

```text
# expansion: AI Design Studio
# description: the 5-tool frontend design stack
# capacity: 100
# rule: when a design skill is picked, also offer Playwright MCP so the result can be checked in a browser
# rule: prefer skill-type entries over agents for UI work
awesome-design-md
impeccable
taste-skill
web-design-guidelines
playwright-mcp
```

| Key | Meaning |
|---|---|
| `# expansion:` | Display name; the file stem is the id. |
| `# description:` | One-line description. |
| `# capacity:` | Extra listing slots (default `100`; `0` adds ids without raising the limit). |
| `# rule:` | Binding instruction for the AI; repeatable. |
| Other lines | Catalog ids, one per line. Every id must exist in `plugins.txt`. |

- **Listing capacity = 100 + the capacity of every expansion.** With the two shipped 100-slot expansions the picker can list up to **300** entries (numbers `2.)`-`301.)`; the current catalog has 91 entries).
- **Rules are binding**: when picked ids intersect an expansion, the AI applies and displays that expansion's rules; matching entries named in a rule are pulled into the suggestion list.
- Shipped expansions: `ai-design-studio.txt` (**AI Design Studio**, 5 ids, capacity 100) and `game-3d-builder.txt` (**Game & 3D Builder**, 6 ids, capacity 100).
- Full format notes: `expansions/expansion rules.txt`.

## Companion apps and dependency preparation

A clone gives you source files, not a ready tool, so the installer prepares what it can after a successful install. Nothing here runs before you confirm a selection (S41 or `1.) Let's start working!`), and failures are recorded without failing the entry.

**Companion apps (S41).** After reply `1` on Selected (or `y` on a resumed session), the Vault collects the desktop apps and toolchains the picked MCPs need that are not already installed. `needed_apps()` deduplicates them in Selected order:

| Picked MCP | Missing app offered | `winget` id |
|---|---|---|
| `blender-mcp` | Blender | `BlenderFoundation.Blender` |
| `roblox-studio` | Roblox Studio | `Roblox.RobloxStudio` |
| `unity-mcp` | Unity Hub | `Unity.UnityHub` |
| `unreal-mcp` | Epic Games Launcher (Unreal Engine) | `EpicGames.EpicGamesLauncher` |
| `godot-mcp` | Godot | `GodotEngine.GodotEngine` |
| `figma-console` | Figma | `Figma.Figma` |
| `claude-in-chrome`, `chrome-devtools` | Google Chrome | `Google.Chrome` |
| Command MCP starting `npx` or `node` | Node.js LTS | `OpenJS.NodeJS.LTS` |
| Command MCP starting `uvx` | uv | `astral-sh.uv` |
| Command MCP starting `python` or `python3` | Python 3.12 | `Python.Python.3.12` |
| Command MCP starting `docker` | Docker Desktop | `Docker.DockerDesktop` |
| Command MCP starting `deno` | Deno | `DenoLand.Deno` |
| Command MCP starting `bun` | Bun | `Oven-sh.Bun` |

An app counts as installed when a command is on `PATH` (`node`/`npm`, `python`/`python3`/`py`, `uv`/`uvx`, `docker`, `deno`, `bun`) or a standard Windows install path exists (for example `%PROGRAMFILES%\Blender Foundation\Blender *\blender.exe`). When nothing is missing, S41 is skipped and the install report follows directly. Replying `y` on S41 runs `winget install --exact --source winget --accept-package-agreements --accept-source-agreements --disable-interactivity --id <id>` for each listed app, one at a time, with a 900 s timeout; one failure never stops the rest. Any other reply skips the apps. On non-Windows systems or when `winget` is absent the step is skipped with a note and the install continues. `python vault.py install <id|all> --apps` and `POST /api/vault/apps` expose the same gate.

**Repo dependencies.** After a successful `git clone`, `prepare_entry()` looks for a manifest in the clone:

| Manifest | Command | `prepManager` |
|---|---|---|
| `package.json` | `pnpm install --prod --ignore-scripts` when `pnpm-lock.yaml` exists and pnpm is on `PATH`; else `yarn install --production --ignore-scripts` when `yarn.lock` exists and yarn is on `PATH`; else `npm install --omit=dev --no-audit --no-fund --ignore-scripts`. Skipped when `node_modules/` already exists. | `npm`, `pnpm` or `yarn` |
| `pyproject.toml` / `requirements.txt` | `uv sync` when `pyproject.toml` exists and uv is on `PATH`; else `python -m venv .venv` then `.venv/Scripts/python -m pip install -r requirements.txt` (`.venv/bin/python` on Unix). Skipped when `.venv/` already exists. | `uv` or `pip` |
| `Cargo.toml` | Nothing is built; the note reads `Rust project - run cargo build --release`. | `cargo` |
| none | Nothing to do. | `null` |

Preparation runs with `CI=true` (300 s timeout for npm/pnpm/yarn/uv, 180 s for the venv, 600 s for pip). The result is stored in the registry as `prepared` (boolean), `prepManager` and `prepDetail` (for example `npm ok`, `node_modules already present`, `npm failed: <first error line>`, `uv not found - install uv first`, `nothing to prepare`). A malformed `package.json` is reported as `package.json is not valid JSON`. Preparation never changes an entry's `health` and never fails an install.

**Command MCP prefetch.** When the source of a `kind = command` MCP starts with `npx`, `prepare_command()` runs `npm cache add <spec> --no-audit --no-fund` (300 s) so the package is already in the npm cache. Success is recorded as `prepared: true`, `prepManager: "npm"`, `prepDetail: "npm cache ok"`; a missing npm as `npm not found`; a failure with the first error line (for example `npm failed: 404 ...`). Other command MCPs record `runs on first use`. The CLI prints an indented `deps: <prepDetail>` line whenever `prepManager` is set; the chat S07 report never shows preparation lines.

## Registry and health

Installing an entry creates one JSON file per entry in `plugins/database/<id>.json`, matching `plugins/registry.schema.json`:

```json
{
  "id": "playwright-mcp",
  "type": "mcp",
  "name": "Playwright MCP",
  "source": "npx @playwright/mcp@latest",
  "version": "1",
  "installedAt": "2026-12-23T19:10:00Z",
  "enabled": true,
  "requiresKey": false,
  "keyEnv": null,
  "health": "ok",
  "command": "npx @playwright/mcp@latest",
  "url": null,
  "prepared": true,
  "prepManager": "npm",
  "prepDetail": "npm cache ok"
}
```

- **Files:** `plugins/downloaded/<id>/` holds the clone (with its prepared `node_modules/` or `.venv/`) or a `command.txt` / `source.txt`; `plugins/database/<id>.json` is the registry entry.
- **Health values:** the health check stores `ok`, `waiting` or `external`; the schema also allows `failed`, and marks are `✅` ok, `⏸` waiting, `ℹ️` external, `❌` failed (used in the chat install report).
- **Checks:** non-MCP entries are `ok` when their downloaded folder is non-empty; MCP URLs are checked with a 5-second HTTP GET and are `ok` only when it succeeds with a 2xx/3xx response (a 4xx/5xx status leaves them `waiting`); MCP commands are `ok` when the executable is on `PATH`; any other MCP is `external` when its source kind is `external` (for example `claude-in-chrome`), otherwise `waiting`.
- **Enable/disable:** toggling flips `enabled` in the registry without deleting files.
- **Re-check:** `python vault.py connect <id|all>` or Settings -> `8.) Health check`.

## Sessions

Every install from a project (and every resumed session) writes `sessions/<YYYYmmdd-HHMMSS>-<slug>.md`:

```markdown
# Session 20261223-194000 - roblox-game-ui

project: roblox game ui
plugins: taste-skill, playwright-mcp

## Plan
- [ ] work on the project

## Progress
- [ ]
```

- `<slug>` is the lowercase project description reduced to alphanumeric runs joined by `-`, trimmed and cut to 40 characters (or `session` when empty).
- If no description was given, the project line reads `(not described)`.
- `2.) Resume last session` opens the newest session file, checks missing companion apps (S41 if any) and reinstalls the catalog entries listed after `plugins:` when you reply `y`.

## API keys

API keys are never stored in `plugins.txt`, expansions or registry files. The registry only records `requiresKey` and `keyEnv`.

- Entries that need a key are MCP servers with an id containing one of: `supabase`, `notion`, `figma`, `firecrawl`, `exa`, `tavily`, `apify`, `github`, `meshy`, `context7`, `openai`, `anthropic`.
- The environment variable name is `UNIX_VAULT_<ID>_KEY`, where `<ID>` is the id uppercased with `-` replaced by `_` (`github-mcp` -> `UNIX_VAULT_GITHUB_MCP_KEY`).
- Set it outside the Vault and restart your tool, for example on Windows:

```powershell
setx UNIX_VAULT_GITHUB_MCP_KEY "your-key-here"
```

- Settings -> `7.) API keys & tokens` prints the variables and example commands only; never share real keys in chat.

## Files and folders

```text
Unix Vault/
├─ vault.py                    CLI + interactive menu (stdlib only)
├─ vault.json                  config: name, version, home, catalogs, instruction files, paths
├─ plugins.txt                 master catalog (91 entries)
├─ agent.md                    chat protocol + screen templates S01-S41 (injected)
├─ rules.md                    binding Vault rules (injected)
├─ skill.md                    unix-vault skill card (injected)
├─ templates/                  scaffolding for `vault new` (mcp.json, plugin.json, skill.md)
├─ expansions/
│  ├─ expansion rules.txt      expansion format and semantics
│  └─ expansion database/      one <slug>.txt per expansion (2 shipped)
├─ plugins/
│  ├─ plugin list.txt          generated view: type = plugin
│  ├─ skill list.txt           generated view: type = skill
│  ├─ mcp list.txt             generated view: type = mcp
│  ├─ registry.schema.json     JSON schema for installed entries
│  ├─ downloaded/<id>/         installed files or source.txt/command.txt
│  ├─ database/<id>.json       installed-entry registry
│  └─ cache/                   temporary downloads
├─ sessions/                   one Markdown session file per install/resume
├─ backups/                    unix-vault-<timestamp>.zip backups
├─ exports/                    unix-vault-<timestamp>.zip exports (created on export)
├─ integration/                web app mirror: page, API, JS, CSS, tests (see integration/README.md)
├─ site_src/                   website source: layout, landing, docs, 100 lessons, FAQ, build.py
├─ site/                       generated static website + hand-written CSS/JS/fonts/logo assets
├─ figcraft/                   FigCraft design source, homepage preview and logo lockup
├─ sync-integration.ps1        re-sync integration/ from the web app repo
├─ .github/workflows/ci.yml    CI checks
└─ LICENSE                     MIT
```

## CLI reference

`vault.py` uses only the Python standard library (CI runs Python 3.12). Run `python vault.py --help` for the full list.

| Command | What it does |
|---|---|
| `python vault.py` / `python vault.py menu` | Opens the interactive terminal menu (same 1-10 options). |
| `python vault.py validate` | Checks the catalog, registry and expansions; prints `Validation: OK (<N> entries)` or lists problems and exits 1. |
| `python vault.py sync` | Regenerates the per-type list views; prints `Synced <N> entries.` |
| `python vault.py list [--type skill\|mcp\|plugin\|agent] [--installed]` | Lists catalog entries, or installed entries with health and on/off state. |
| `python vault.py add <id> <type> <name> <source> [description]` | Adds an entry to `plugins.txt` and regenerates the list views (`Added <id>.`). |
| `python vault.py remove <id> [--installed]` | Removes an entry from the catalog; `--installed` also deletes its downloaded folder and registry JSON. |
| `python vault.py install <id\|all> [--force] [--apps]` | Downloads/registers entries and runs health checks: clones get their dependencies prepared, `npx` commands are prefetched into the npm cache, `--force` re-downloads and re-prepares, `--apps` first offers missing companion apps for `winget`. `install all` ends with `Health check: O ok, P pending`. |
| `python vault.py connect <id\|all>` | Re-runs health checks on installed entries and prints marks (`✅`, `⏸`, `ℹ️`). |
| `python vault.py new <id> [--type skill\|mcp\|plugin\|agent] [--name ...] [--source ...] [--description ...]` | Scaffolds a new entry from `templates/` into `plugins/downloaded/<id>/` and adds it to the catalog. |
| `python vault.py backup` | Zips catalogs, instructions, expansions and registry into `backups/unix-vault-<timestamp>.zip` and prints the path. |

## Web app integration

`integration/` mirrors the Flask-side Unix Vault page and JSON API served at `/vault` and `/api/vault/*` inside the web app (admin-only). It includes the page template, `vault.js`, `vault.css`, engine tests and the Vault seed. See `integration/README.md` for the full file map, wiring and API table. The Vault home resolves as `UNIX_VAULT_HOME` -> `DATA_DIR/vault` when `DATA_DIR` is set -> `~/Downloads/Unix Vault` -> `DATA_DIR/vault`.

Re-sync the mirror after a web app change:

```powershell
powershell -File .\sync-integration.ps1 -AppDir "<path-to-app-repo>"
```

## Website and local preview

The full website is in `site/`: the landing page with catalog explorer and scripted chat simulator, 20 documentation pages, the 100-lesson course plan plus 10 module pages, and `404.html`. Pages, lesson HTML and `site/assets/js/catalog-data.js` are generated from `site_src/` and `plugins.txt`; the CSS, simulator JS, fonts and logo in `site/assets/` are hand-written. Do not edit generated HTML by hand.

Preview it locally from the repo root:

```powershell
cd site
python -m http.server 8080 --bind 127.0.0.1
```

Then open `http://localhost:8080/`. Rebuild after changing content, lessons, the catalog or site source:

```powershell
python site_src/build.py
```

- `site_src/` - `build.py`, `layout.py`, `landing.py`, `docs.py`, `learn.py`, `curriculum.py`, `content_docs.py`, `content_docs2.py`, `content_faq.py`, and lesson modules `lessons_a.py`...`lessons_j.py` (10 lessons per module).
- `site/` - generated HTML plus `assets/` (self-hosted OFL fonts, `site.css`, `site.js`, logo SVGs). See `site/README.md` for a quick guide.
- `figcraft/` - design artifacts created in FigCraft: `unix-vault-website.figcraft` and `unix-vault-card.figcraft` (editable), `unix-vault-homepage.png` and `unix-vault-logo-lockup.svg`.
- **Simulator caveats:** the browser simulator is a demo only and writes nothing to disk. It uses the real 91-entry catalog and mirrors suggestion scoring, fallback picks, binding expansion rules and the S41 companion-apps prompt (always listing the apps the picked MCPs need, because the browser cannot inspect your machine; simulated `y` writes nothing), but implements only Settings 7-10 and `b` (not Settings 1-6 or 1a-6a), and ignores empty replies.
- **Course progress:** each lesson has a `Mark done` button. Progress is stored only in your browser's `localStorage` under `unix-vault-course-v1` as `{"version":1,"done":{"1":true}}`; it is not sent anywhere and does not sync between browsers.
- **Checks:** after a rebuild run `node --check site/assets/js/site.js` and `node --check site/assets/js/catalog-data.js`; the site is plain static HTML, so any static host can serve `site/`.

### Deploy on Vercel

The site is live at **<https://unix-vault.vercel.app/>** (Vercel project `unix-vault`).

`vercel.json` at the repo root configures Vercel to serve the generated `site/` folder as a static site with no build step. Either import the GitHub repository at [vercel.com/new](https://vercel.com/new) (no settings need changing), or deploy from a terminal after signing in:

```powershell
vercel login
vercel --prod
```

Vercel serves `site/404.html` for unknown paths automatically. After changing content, rebuild `site/` locally, commit and push, then Vercel redeploys (or run `vercel --prod` again).

## Maintenance and CI

Run the same checks CI runs (`.github/workflows/ci.yml`, Python 3.12 + Node 20 on pushes to `main`/`master` and pull requests):

```powershell
python vault.py validate
python integration/app/tests/vault_engine.py
python -m py_compile vault.py integration/app/modules/unix_vault.py integration/app/routes/vault_api.py
node --check integration/app/static/js/vault.js
```

- `python vault.py validate` - 91 entries, registry and expansion ids consistent.
- `python integration/app/tests/vault_engine.py` - engine checks (55 checks: catalog, suggest, install, dependency preparation, companion apps, npm prefetch, toggle, expansions, capacity, session, catalog edit, state, bootstrap seed).
- The API tests (`tests/vault_api.py` in the web app repo) need the web app's dependencies.
- After editing `plugins.txt` by hand, run `python vault.py sync`; after editing an expansion by hand, run `python vault.py validate`.
- Keep `plugins.txt` ids kebab-case and unique, and never commit real API keys.

## License

MIT - see [LICENSE](LICENSE).
