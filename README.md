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
