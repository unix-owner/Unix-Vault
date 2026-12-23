# Unix Vault

Local home for the Unix Vault plugin system: catalogs, installed plugins, expansions and session state.

## Layout

```
Unix Vault\
â”œâ”€ vault.py                    CLI + interactive menu (stdlib only)
â”œâ”€ vault.json                  config: paths, catalogs, version
â”œâ”€ plugins.txt                 MASTER catalog (90 entries)
â”œâ”€ agent.md                    global agent instructions
â”œâ”€ rules.md                    global rules / constraints
â”œâ”€ skill.md                    default skill injected into sessions
â”œâ”€ templates\                  scaffolding for `vault new`
â”œâ”€ expansions\
â”‚  â”œâ”€ expansion rules.txt      what an expansion may contain
â”‚  â””â”€ expansion database\      one file per expansion pack
â”œâ”€ plugins\
â”‚  â”œâ”€ plugin list.txt          generated view: type = plugin
â”‚  â”œâ”€ skill list.txt           generated view: type = skill
â”‚  â”œâ”€ mcp list.txt             generated view: type = mcp
â”‚  â”œâ”€ registry.schema.json     shape of database entries
â”‚  â”œâ”€ downloaded\              installed plugin files (<id>\)
â”‚  â”œâ”€ database\                registry (<id>.json)
â”‚  â””â”€ cache\                   temp downloads, context.md, plans.md
â”œâ”€ sessions\                   one Markdown file per session
â””â”€ backups\                    zips from `vault backup`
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

Unix Vault is a catalog and installer for AI tooling - MCP servers, skills and plugins - that lives in this folder. Open the menu with `python vault.py` (or the same menu at `/vault` in the web app): option 1 starts a project, 3 browses the catalog, 4 opens settings, and 10 closes it. Every entry reads `name - type - what it does` and is numbered, so you pick by number. In chat, say `Activate Unix Vault` (or just `AUV`) and the agent itself types that same menu as a strict response (protocol in `agent.md` + `rules.md`) - no terminal needed.

To start, select entries from the catalog (up to the current listing capacity), or choose `AI will suggest` and describe your project in a sentence - the Vault ranks the catalog against it, explains each pick, and lets you add more, remove some or re-ask before confirming with `Let's start working!`. Installing downloads git sources into `plugins/downloaded/`, registers every entry in `plugins/database/`, health-checks each MCP, and writes a session file holding your instructions, the active expansion rules and the selected plugins.

Everything is extensible: add entries with `vault.py add` or Settings - Add plugin, group them into expansions with a capacity (the listing is 100 entries plus each expansion's capacity) and binding rules the AI must follow, and manage keys, imports, backups and resets from Settings. Keep it healthy with `python vault.py validate`, `python vault.py sync` and `.\sync-integration.ps1` - CI runs the same checks on every push.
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
