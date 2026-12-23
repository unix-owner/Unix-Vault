# Unix Vault

Local home for the Unix Vault plugin system: catalogs, installed plugins, expansions and session state.

## Layout

```
Unix Vault\
├─ vault.py                    CLI + interactive menu (stdlib only)
├─ vault.json                  config: paths, catalogs, version
├─ plugins.txt                 MASTER catalog (90 entries)
├─ agent.md                    global agent instructions
├─ rules.md                    global rules / constraints
├─ skill.md                    default skill injected into sessions
├─ templates\                  scaffolding for `vault new`
├─ expansions\
│  ├─ expansion rules.txt      what an expansion may contain
│  └─ expansion database\      one file per expansion pack
├─ plugins\
│  ├─ plugin list.txt          generated view: type = plugin
│  ├─ skill list.txt           generated view: type = skill
│  ├─ mcp list.txt             generated view: type = mcp
│  ├─ registry.schema.json     shape of database entries
│  ├─ downloaded\              installed plugin files (<id>\)
│  ├─ database\                registry (<id>.json)
│  └─ cache\                   temp downloads, context.md, plans.md
├─ sessions\                   one Markdown file per session
└─ backups\                    zips from `vault backup`
```

## Commands

```
python vault.py                          open the interactive menu
python vault.py menu
python vault.py validate                 check catalog, registry and expansions
python vault.py sync                     regenerate the per-type list views
python vault.py list [--type mcp] [--installed]
python vault.py add <id> <type> <name> <source> [description]
python vault.py remove <id> [--installed]
python vault.py install <id|all> [--force]   download + register + health check
python vault.py connect <id|all>             re-run MCP health checks
python vault.py new <id> --type skill --name "..." --source "..." --description "..."
python vault.py backup
```

## Tutorial

### 1. Open the Vault

```
python vault.py
```

The menu is the whole product:

```
 1.) Start a project        (pick plugins / skills / MCPs)
 ...
10.) Close vault
```

Type `10` (or `q`) to leave.

### 2. Pick plugins for a project

- `1` → Start a project opens the catalog, capped at your listing capacity.
- Pick entries by number (they toggle ✅), `n` / `p` to page, `s` to search, `d`
  when done.
- Or choose `1.) AI will suggest`, describe the project in a sentence ("a
  Roblox game with a custom UI"), and the Vault ranks the catalog against it.
- Confirm with `1.) Let's start working!` - or `2/3/4` to add more, remove some,
  or re-ask with a custom message.

### 3. What "install" does

For every selected entry the Vault:

1. downloads it into `plugins/downloaded/<id>/` (git sources) or registers its
   command / endpoint,
2. writes `plugins/database/<id>.json` (source, health, key needed),
3. health-checks MCPs (`✅ ok` / `⏸ waiting`),
4. saves `sessions/<date>-<slug>.md` with the project, the picks and the
   composed session context (instructions + expansion rules).

### 4. Add your own plugin

```
python vault.py add my-mcp mcp "My MCP" "npx my-mcp" "what it does"
python vault.py install my-mcp
python vault.py connect my-mcp
```

Or in the menu: `4 Settings → 04 Add plugin`.

### 5. Create an expansion

`4 Settings → 01 Add expansion` asks for a name, ids, capacity and rules:

```
# expansion: UI Pack
# capacity: 100
# rule: always include Playwright MCP with a design skill
```

With one 100-slot expansion the listing capacity is `100 + 100 = 200`
entries, and the rule is binding: suggestions and sessions must follow it.

### 6. Use it from the web UI

The host app serves the same menu at `/vault` (admin only): picker, AI suggest,
confirm loop, install + health check, and settings for expansions, import,
backup / restore / reset.

### 7. Keep the repo healthy

```
python vault.py validate                 # catalog, registry and expansions
python vault.py sync                     # regenerate the per-type list views
powershell -File .\sync-integration.ps1   # mirror the host app integration
```

CI runs the same checks on every push.

## Catalog format (`plugins.txt`)

```
# id | type | name | source | what it does
taste-skill | skill | TasteSkill | github.com/Leonxlnx/taste-skill | art direction + browser check
playwright-mcp | mcp | Playwright MCP | npx @playwright/mcp@latest | real browser control
```

- `id` kebab-case, unique, used as the folder name when installed
- `type` `skill` | `mcp` | `plugin` | `agent`
- `source` repo URL, npx/uvx command, MCP endpoint, or "built-in"
- Lines starting with `#` are comments.

## Registry (`plugins/database/<id>.json`)

One file per installed plugin, validated by `plugins/registry.schema.json`:

```json
{
  "id": "context7",
  "type": "mcp",
  "name": "Context7",
  "source": "https://mcp.context7.com/mcp",
  "version": "1",
  "installedAt": "2026-12-23T19:10:00Z",
  "enabled": true,
  "requiresKey": false,
  "keyEnv": null,
  "health": "ok",
  "command": null,
  "url": "https://mcp.context7.com/mcp"
}
```

Health: `ok` | `waiting` (offline / needs key or app) | `external` (built-in, nothing to run) | `failed`.

## Expansions

`expansions/expansion database/<name>.txt` lists catalog ids **plus rules that
change how the Vault lists and responds**:

```
# expansion: AI Design Studio
# description: the 5-tool frontend design stack
# capacity: 100
# rule: when a design skill is picked, also offer Playwright MCP
awesome-design-md
impeccable
taste-skill
```

- **capacity** = extra listing slots (default 100). Listing limit = 100 base +
  every expansion's capacity: one expansion -> 200, two -> 300, ...
- **rules** are binding instructions: the AI must update its behaviour to match
  them and account for them in every response while the expansion is active.
- `0` capacity adds ids without raising the limit. `vault validate` checks that
  every id exists in `plugins.txt`.

The full format lives in `expansions/expansion rules.txt`.

## Sessions

`vault install` writes `sessions/<YYYYmmdd-HHMMSS>-<slug>.md`:

```markdown
# Session 20261223-194000 - roblox game ui

project: roblox game ui
plugins: taste-skill, playwright-mcp

## Plan
- [ ] work on the project

## Progress
- [ ]
```

## Keys

API keys are never stored in catalog or registry files. The registry only records
`requiresKey` and `keyEnv`; set the value in the environment, e.g. on Windows:

```
setx UNIX_VAULT_GITHUB_MCP_KEY "your-key"
```

## Workflow

1. Activate the Vault -> menu
2. Pick entries (or let the AI suggest from a project description)
3. Install: download -> `plugins/downloaded/<id>`, register -> `plugins/database/<id>.json`
4. Connect (MCP): config + health check
5. Work; `sessions/` keeps state between runs

## Host app integration

`integration/` mirrors the Flask-side copy of the `/vault` page, API, JS, CSS and tests
(see `integration/README.md`). The host app repo remains the source of truth.
