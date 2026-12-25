# Unix Vault - host app integration

Snapshot of the Flask integration that serves Unix Vault at `/vault` inside the host
app (Aurex Checker). The host app repo stays the source of truth; this copy lives here
so the whole Unix Vault product is in one place.

Re-sync after a host app change:

```powershell
powershell -File .\sync-integration.ps1 -AppDir "C:\ult checkier\app"
```

CI (`.github/workflows/ci.yml`) runs `vault.py validate`, the engine tests, a Python
compile check and a JS syntax check on every push.

## Files (mirror of `app/`)

| path | role |
|---|---|
| `modules/unix_vault.py` | Vault engine: catalog, registry, install with dependency preparation, companion apps, MCP handshake, expansions, sessions, backup |
| `routes/vault_api.py` | `/vault` page + JSON API (`/api/vault/*`), admin-gated |
| `templates/vault.html` | Menu, picker, AI suggest, confirm loop, install, settings |
| `static/js/vault.js` | Vanilla JS driving the page |
| `static/css/vault.css` | Section 18 of the app's `ui.css` (tokens only) |
| `tests/vault_engine.py` | Engine tests (stdlib only) |
| `tests/vault_api.py` | Route tests (needs the host app deps) |
| `vault_seed/` | Catalog + instructions + expansions used to bootstrap a fresh home |

## Wiring

```python
# app.py
from modules.unix_vault import Vault, resolve_home
unix_vault = Vault(resolve_home(DATA_DIR))

# after the other blueprints
from routes import vault_api
app.register_blueprint(vault_api.bp)
```

- Home resolution: `UNIX_VAULT_HOME` -> `DATA_DIR/vault` when `DATA_DIR` is set ->
  `~/Downloads/Unix Vault` -> `DATA_DIR/vault`.
- `/vault` and `/api/vault/*` are admin-only; anonymous requests get 302 / 401.
- `vault.css` is appended to `static/css/ui.css` (one design layer).

## API

| method | path | what |
|---|---|---|
| GET | `/vault` | page |
| GET | `/api/vault/state` | counts, listing limit, expansions, rules, installed, session |
| GET | `/api/vault/catalog` | catalog capped at the listing limit |
| POST | `/api/vault/suggest` | `{description}` -> ranked picks with reasons |
| POST | `/api/vault/apps` | `{ids}` -> missing companion apps / toolchains; `{ids, install: true}` installs them with `winget` -> `{needed, results}` |
| POST | `/api/vault/install` | `{ids, description}` -> results (with `prepared`, `prepDetail`), session file, session context |
| POST | `/api/vault/health` | re-test every installed MCP |
| POST | `/api/vault/toggle` | `{id}` enable/disable |
| POST | `/api/vault/context` | `{ids}` -> composed session context |
| POST | `/api/vault/catalog` | add a catalog entry |
| DELETE | `/api/vault/catalog/<id>?installed=1` | remove entry (and files) |
| POST | `/api/vault/expansion` | add expansion `{name, ids, capacity, rules}` |
| PUT | `/api/vault/expansion/<name>` | edit ids / capacity / rules |
| DELETE | `/api/vault/expansion/<name>` | remove expansion |
| POST | `/api/vault/import` | `{text, filename}` catalog lines or mcp.json |
| POST | `/api/vault/backup` | zip catalog + registry |
| POST | `/api/vault/restore` | restore the latest backup |
| POST | `/api/vault/reset` | `{confirm: "RESET"}` wipe downloaded/registry/cache |
