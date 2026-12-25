#!/usr/bin/env python3
"""Unix Vault CLI - catalog, installer, health checks and the interactive menu.

Self-contained: standard library only. All paths come from vault.json.
Run `python vault.py` for the menu, or `python vault.py --help` for commands.
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.request
import zipfile
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TYPES = ("skill", "mcp", "plugin", "agent")
CONFIG = json.loads((ROOT / "vault.json").read_text(encoding="utf-8"))
KEY_HINTS = ("supabase", "notion", "figma", "firecrawl", "exa", "tavily",
             "apify", "github", "meshy", "context7", "openai", "anthropic")
COMMAND_PREFIXES = ("npx", "uvx", "node", "python", "python3", "docker", "deno", "bun")

# Companion desktop apps an MCP entry drives, and the toolchain a command MCP needs.
# Each app: id, name, winget package id, why, and how to tell it is already installed
# (command on PATH, or a glob under %PROGRAMFILES% / %PROGRAMFILES(X86)% / %LOCALAPPDATA%).
APPS = {
    "blender": {"id": "blender", "name": "Blender", "winget": "BlenderFoundation.Blender",
                "why": "drives a running Blender scene",
                "paths": ["%PROGRAMFILES%\\Blender Foundation\\Blender *\\blender.exe"]},
    "roblox-studio": {"id": "roblox-studio", "name": "Roblox Studio", "winget": "Roblox.RobloxStudio",
                      "why": "edits a live Studio place",
                      "paths": ["%LOCALAPPDATA%\\Roblox\\Versions\\*\\RobloxStudioBeta.exe"]},
    "unity": {"id": "unity", "name": "Unity Hub", "winget": "Unity.UnityHub",
              "why": "opens Unity projects the MCP editor bridge connects to",
              "paths": ["%PROGRAMFILES%\\Unity Hub\\Unity Hub.exe"]},
    "unreal": {"id": "unreal", "name": "Epic Games Launcher (Unreal Engine)",
               "winget": "EpicGames.EpicGamesLauncher",
               "why": "installs and launches Unreal Engine",
               "paths": ["%PROGRAMFILES%\\Epic Games\\Launcher\\Portal\\Binaries\\Win64\\EpicGamesLauncher.exe"]},
    "godot": {"id": "godot", "name": "Godot", "winget": "GodotEngine.GodotEngine",
              "why": "edits the running Godot project",
              "paths": ["%PROGRAMFILES%\\Godot*\\Godot*.exe", "%LOCALAPPDATA%\\Programs\\Godot*\\Godot*.exe"]},
    "figma": {"id": "figma", "name": "Figma", "winget": "Figma.Figma",
              "why": "runs the Figma desktop app and its local console",
              "paths": ["%LOCALAPPDATA%\\Figma\\Figma.exe"]},
    "chrome": {"id": "chrome", "name": "Google Chrome", "winget": "Google.Chrome",
               "why": "drives a Chrome window",
               "paths": ["%PROGRAMFILES%\\Google\\Chrome\\Application\\chrome.exe",
                         "%PROGRAMFILES(X86)%\\Google\\Chrome\\Application\\chrome.exe",
                         "%LOCALAPPDATA%\\Google\\Chrome\\Application\\chrome.exe"]},
    "node": {"id": "node", "name": "Node.js LTS", "winget": "OpenJS.NodeJS.LTS",
             "why": "runs npx / node MCP servers",
             "commands": ["node", "npm"],
             "paths": ["%PROGRAMFILES%\\nodejs\\node.exe"]},
    "python": {"id": "python", "name": "Python 3.12", "winget": "Python.Python.3.12",
               "why": "runs uvx / python MCP servers",
               "commands": ["python", "python3", "py"],
               "paths": ["%LOCALAPPDATA%\\Programs\\Python\\Python3*\\python.exe"]},
    "uv": {"id": "uv", "name": "uv", "winget": "astral-sh.uv",
           "why": "runs uvx MCP servers",
           "commands": ["uv", "uvx"],
           "paths": ["%USERPROFILE%\\.local\\bin\\uv.exe"]},
    "docker": {"id": "docker", "name": "Docker Desktop", "winget": "Docker.DockerDesktop",
               "why": "runs Docker-based MCP servers",
               "commands": ["docker"],
               "paths": ["%PROGRAMFILES%\\Docker\\Docker\\Docker Desktop.exe"]},
    "deno": {"id": "deno", "name": "Deno", "winget": "DenoLand.Deno",
             "why": "runs Deno MCP servers", "commands": ["deno"],
             "paths": ["%USERPROFILE%\\.deno\\bin\\deno.exe"]},
    "bun": {"id": "bun", "name": "Bun", "winget": "Oven-sh.Bun",
            "why": "runs Bun MCP servers", "commands": ["bun"],
            "paths": ["%USERPROFILE%\\.bun\\bin\\bun.exe"]},
}

APP_HINTS = {
    "blender-mcp": ["blender"],
    "roblox-studio": ["roblox-studio"],
    "unity-mcp": ["unity"],
    "unreal-mcp": ["unreal"],
    "godot-mcp": ["godot"],
    "figma-console": ["figma"],
    "claude-in-chrome": ["chrome"],
    "chrome-devtools": ["chrome"],
}

COMMAND_APPS = {"npx": ["node"], "node": ["node"], "uvx": ["uv"], "python": ["python"],
                "python3": ["python"], "docker": ["docker"], "deno": ["deno"], "bun": ["bun"]}

WINGET_ARGS = ["install", "--exact", "--source", "winget", "--accept-package-agreements",
               "--accept-source-agreements", "--disable-interactivity"]
STOP_WORDS = {"with", "the", "and", "for", "your", "from", "that", "this", "into",
              "using", "use", "can", "will", "would", "should", "need", "needs",
              "want", "like", "just", "more", "some", "any", "all", "are", "was",
              "were", "has", "have", "had", "not", "but", "you", "our", "its",
              "about", "when", "what", "how", "why", "who", "which", "their",
              "them", "they", "there", "here", "then", "than", "also", "very",
              "really", "good", "nice", "cool", "best", "better", "make", "makes"}

MAIN_MENU = """
🧰 Unix Vault activated.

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
10.) Close vault
"""

SETTINGS_MENU = """
⚙️  Settings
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
 b.) Back
"""

HELP = """
How Unix Vault works

- plugins.txt is the master catalog: id | type | name | source | what it does
- The menu lists up to 99 entries; 1 is always "AI will suggest".
- "Let's start working!" installs the selection into plugins/downloaded,
  registers it in plugins/database and health-checks every MCP.
- Cloned repos get their dependencies installed (npm / pnpm / yarn / uv / pip)
  so they are ready to run; companion apps an MCP drives (Blender, Unity, Godot,
  Roblox Studio, Unreal, Figma, Chrome) are offered for install with winget.
- agent.md, rules.md and skill.md are injected at session start.
- Expansions bundle plugin ids into packs (expansions/expansion database).
- API keys are never stored in catalog or registry files: set the env var
  shown by Settings -> 7, e.g.  setx UNIX_VAULT_GITHUB_MCP_KEY "..." (Windows).
"""


# ---------------------------------------------------------------- helpers

def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def P(key: str) -> Path:
    return ROOT / CONFIG["paths"][key]


def ensure_dirs() -> None:
    for key in ("downloaded", "database", "cache", "sessions", "expansions"):
        P(key).mkdir(parents=True, exist_ok=True)


@dataclass
class Entry:
    id: str
    type: str
    name: str
    source: str
    description: str

    def line(self) -> str:
        return f"{self.id} | {self.type} | {self.name} | {self.source} | {self.description}"


def master_path() -> Path:
    return ROOT / CONFIG["catalogs"]["master"]


def parse_catalog(path: Path | None = None) -> tuple[list[Entry], list[str]]:
    path = path or master_path()
    entries: list[Entry] = []
    errors: list[str] = []
    seen: set[str] = set()
    if not path.exists():
        return entries, [f"{path} missing"]
    for n, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = [p.strip() for p in line.split("|")]
        if len(parts) != 5:
            errors.append(f"{path.name}:{n}: expected 5 fields, got {len(parts)}")
            continue
        e = Entry(*parts)
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", e.id):
            errors.append(f"{path.name}:{n}: bad id {e.id!r}")
        elif e.type not in TYPES:
            errors.append(f"{path.name}:{n}: unknown type {e.type!r}")
        elif e.id in seen:
            errors.append(f"{path.name}:{n}: duplicate id {e.id!r}")
        else:
            seen.add(e.id)
            entries.append(e)
    return entries, errors


def all_entries() -> list[Entry]:
    return parse_catalog()[0]


def find(entry_id: str) -> Entry | None:
    return next((e for e in all_entries() if e.id == entry_id), None)


def append_catalog(entry: Entry) -> None:
    with master_path().open("a", encoding="utf-8") as fh:
        fh.write("\n" + entry.line() + "\n")
    sync_views()


def remove_catalog_line(entry_id: str) -> bool:
    path = master_path()
    lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
    kept = [ln for ln in lines if not (ln.strip() and not ln.lstrip().startswith("#")
                                      and ln.split("|")[0].strip() == entry_id)]
    if len(kept) == len(lines):
        return False
    path.write_text("".join(kept), encoding="utf-8")
    sync_views()
    return True


def sync_views() -> int:
    entries, _ = parse_catalog()
    views = {"plugin": CONFIG["catalogs"]["pluginList"],
             "skill": CONFIG["catalogs"]["skillList"],
             "mcp": CONFIG["catalogs"]["mcpList"]}
    for ptype, rel in views.items():
        lines = [f"# generated from plugins.txt - type = {ptype}",
                 "# id | name | source | what it does"]
        lines += [f"{e.id} | {e.name} | {e.source} | {e.description}"
                  for e in entries if e.type == ptype]
        (ROOT / rel).write_text("\n".join(lines) + "\n", encoding="utf-8")
    return len(entries)


# ---------------------------------------------------------------- registry

def registry_path(entry_id: str) -> Path:
    return P("database") / f"{entry_id}.json"


def load_meta(entry_id: str) -> dict | None:
    path = registry_path(entry_id)
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return None


def load_metas() -> list[dict]:
    metas = []
    for path in sorted(P("database").glob("*.json")):
        try:
            metas.append(json.loads(path.read_text(encoding="utf-8")))
        except json.JSONDecodeError:
            continue
    return metas


def save_meta(meta: dict) -> None:
    registry_path(meta["id"]).write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")


def source_kind(source: str) -> str:
    if source.startswith(("http://", "https://")):
        return "url"
    first = source.split()[0] if source.split() else ""
    if first in COMMAND_PREFIXES:
        return "command"
    if source.startswith("github.com/"):
        return "git"
    return "external"


def key_info(entry: Entry) -> tuple[bool, str | None]:
    if entry.type == "mcp" and any(h in entry.id for h in KEY_HINTS):
        return True, "UNIX_VAULT_" + entry.id.upper().replace("-", "_") + "_KEY"
    return False, None


def git_download(entry: Entry) -> tuple[bool, str]:
    url = "https://" + entry.source if entry.source.startswith("github.com/") else entry.source
    tmp = P("cache") / f"{entry.id}.tmp"
    target = P("downloaded") / entry.id
    shutil.rmtree(tmp, ignore_errors=True)
    try:
        proc = subprocess.run(["git", "clone", "--depth", "1", url, str(tmp)],
                              capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return False, f"git error: {exc}"
    if proc.returncode != 0:
        shutil.rmtree(tmp, ignore_errors=True)
        return False, "download failed (offline or private repo)"
    target.mkdir(parents=True, exist_ok=True)
    for item in tmp.iterdir():
        shutil.move(str(item), str(target / item.name))
    shutil.rmtree(tmp, ignore_errors=True)
    return True, url


def _app_installed(app: dict) -> bool:
    for cmd in app.get("commands", []):
        if shutil.which(cmd):
            return True
    for pattern in app.get("paths", []):
        if glob.glob(os.path.expandvars(pattern)):
            return True
    return False


def needed_apps(entries: list[Entry]) -> list[dict]:
    """Companion apps/toolchains the picked entries need that are not installed yet."""
    want: list[str] = []
    for entry in entries:
        ids = list(APP_HINTS.get(entry.id, []))
        if entry.type == "mcp" and source_kind(entry.source) == "command":
            ids += COMMAND_APPS.get(entry.source.split()[0], [])
        for app_id in ids:
            if app_id not in want:
                want.append(app_id)
    return [APPS[a] for a in want if not _app_installed(APPS[a])]


def install_app(app: dict) -> tuple[bool, str]:
    """Install one app with winget on Windows; elsewhere explain how to install it."""
    if os.name != "nt":
        return False, "not Windows - install it from its website"
    winget = shutil.which("winget")
    if not winget:
        return False, "winget not found - install it manually"
    try:
        proc = subprocess.run([winget, *WINGET_ARGS, "--id", app["winget"]],
                              capture_output=True, text=True, timeout=900)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return False, f"winget error: {exc}"
    if proc.returncode != 0:
        return False, f"winget failed ({proc.returncode})"
    return True, "installed"


def install_apps(apps: list[dict]) -> list[dict]:
    """Install every listed app in order; a failure never stops the rest."""
    results = []
    for app in apps:
        ok, detail = install_app(app)
        results.append({"id": app["id"], "name": app["name"], "winget": app["winget"],
                        "ok": ok, "detail": detail})
        print(f"  {'✅' if ok else '❌'} {app['name']} · {detail}")
    return results


def _run_prepare(cmd: list[str], cwd: Path, timeout: int = 300) -> tuple[bool, str]:
    exe = cmd[0] if os.path.isabs(cmd[0]) else shutil.which(cmd[0])
    if not exe:
        return False, f"{cmd[0]} not found"
    env = dict(os.environ)
    env["CI"] = "1"
    try:
        proc = subprocess.run([exe, *cmd[1:]], cwd=str(cwd), capture_output=True,
                              text=True, timeout=timeout, env=env)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return False, f"{cmd[0]} error: {exc}"
    if proc.returncode != 0:
        lines = [ln.strip() for ln in (proc.stderr or proc.stdout or "").splitlines() if ln.strip()]
        pick = next((ln for ln in lines if "error" in ln.lower() and "complete log" not in ln.lower()),
                    lines[0] if lines else "")
        pick = re.sub(r"^npm (error|ERR!)\s*", "", pick)
        detail = pick[:90] if pick else f"exit code {proc.returncode}"
        return False, f"{cmd[0]} failed: {detail}"
    return True, f"{cmd[0]} ok"


def prepare_entry(folder: Path, entry: Entry) -> dict:
    """Install the dependencies of a downloaded repo so it is ready to run."""
    result = {"prepared": False, "manager": None, "detail": "nothing to prepare"}
    if not folder.exists() or not any(folder.iterdir()):
        result["detail"] = "not downloaded"
        return result

    if (folder / "package.json").exists():
        manager, cmd = "npm", ["npm", "install", "--omit=dev", "--no-audit", "--no-fund",
                               "--ignore-scripts"]
        if (folder / "pnpm-lock.yaml").exists() and shutil.which("pnpm"):
            manager, cmd = "pnpm", ["pnpm", "install", "--prod", "--ignore-scripts"]
        elif (folder / "yarn.lock").exists() and shutil.which("yarn"):
            manager, cmd = "yarn", ["yarn", "install", "--production", "--ignore-scripts"]
        if (folder / "node_modules").exists():
            result.update(prepared=True, manager=manager, detail="node_modules already present")
            return result
        try:
            json.loads((folder / "package.json").read_text(encoding="utf-8", errors="replace"))
        except ValueError:
            result.update(manager=manager, detail="package.json is not valid JSON")
            return result
        ok, detail = _run_prepare(cmd, folder)
        result.update(prepared=ok, manager=manager, detail=detail)
        return result

    has_pyproject = (folder / "pyproject.toml").exists()
    has_reqs = (folder / "requirements.txt").exists()
    if has_pyproject or has_reqs:
        if (folder / ".venv").exists():
            result.update(prepared=True, manager="uv" if has_pyproject else "pip",
                          detail=".venv already present")
            return result
        if has_pyproject and shutil.which("uv"):
            ok, detail = _run_prepare(["uv", "sync"], folder)
            result.update(prepared=ok, manager="uv", detail=detail)
            return result
        if has_reqs:
            vpy = folder / (".venv/Scripts/python.exe" if os.name == "nt" else ".venv/bin/python")
            ok, detail = _run_prepare([sys.executable, "-m", "venv", ".venv"], folder, 180)
            if ok:
                ok, detail = _run_prepare([str(vpy), "-m", "pip", "install",
                                           "-r", "requirements.txt"], folder, 600)
            result.update(prepared=ok, manager="pip", detail=detail)
            return result
        result.update(manager="uv", detail="uv not found - install uv first")
        return result

    if (folder / "Cargo.toml").exists():
        result.update(manager="cargo", detail="Rust project - run cargo build --release")
    return result


def prepare_command(entry: Entry, folder: Path) -> dict:
    """Prefetch an npx package into the npm cache so the command MCP is ready to run."""
    result = {"prepared": False, "manager": None, "detail": "runs on first use"}
    parts = entry.source.split()
    if len(parts) > 1 and parts[0] == "npx":
        spec = parts[1]
        if not shutil.which("npm"):
            result.update(manager="npm", detail="npm not found")
            return result
        ok, detail = _run_prepare(["npm", "cache", "add", spec, "--no-audit", "--no-fund"],
                                  folder, 300)
        result.update(prepared=ok, manager="npm", detail="npm cache ok" if ok else detail)
    return result


def health(meta: dict) -> str:
    if meta.get("type") != "mcp":
        folder = P("downloaded") / meta["id"]
        return "ok" if folder.exists() and any(folder.iterdir()) else "waiting"
    if meta.get("url"):
        try:
            req = urllib.request.Request(meta["url"], method="GET",
                                         headers={"User-Agent": "unix-vault/1"})
            with urllib.request.urlopen(req, timeout=5):
                return "ok"
        except Exception:
            return "waiting"
    command = meta.get("command") or ""
    exe = command.split()[0] if command else ""
    if exe:
        return "ok" if shutil.which(exe) else "waiting"
    return "external" if source_kind(meta.get("source", "")) == "external" else "waiting"


def install_one(entry: Entry, force: bool = False) -> dict:
    meta = load_meta(entry.id)
    folder = P("downloaded") / entry.id
    if meta and folder.exists() and not force:
        print(f"  = {entry.name:<28} already installed ({meta.get('health', '?')})")
        return meta

    kind = source_kind(entry.source)
    requires_key, key_env = key_info(entry)
    detail = ""
    prep = {"prepared": False, "manager": None, "detail": "nothing to prepare"}
    if kind == "git":
        ok, detail = git_download(entry)
        if not ok:
            folder.mkdir(parents=True, exist_ok=True)
        else:
            prep = prepare_entry(folder, entry)
    else:
        folder.mkdir(parents=True, exist_ok=True)
        filename = {"url": "source.txt", "command": "command.txt"}.get(kind, "source.txt")
        (folder / filename).write_text(entry.source + "\n", encoding="utf-8")
        detail = {"url": "remote MCP endpoint registered",
                  "command": "command registered"}.get(kind, "built-in / external")
        if kind == "command":
            prep = prepare_command(entry, folder)
        if kind == "external":
            requires_key = requires_key or False

    meta = {
        "id": entry.id, "type": entry.type, "name": entry.name,
        "source": entry.source, "version": "1", "installedAt": now_iso(),
        "enabled": True, "requiresKey": requires_key, "keyEnv": key_env,
        "health": "waiting", "command": None, "url": None,
        "prepared": bool(prep.get("prepared")), "prepManager": prep.get("manager"),
        "prepDetail": prep.get("detail", ""),
    }
    if entry.type == "mcp":
        if kind == "url":
            meta["url"] = entry.source
        elif kind == "command":
            meta["command"] = entry.source
    meta["health"] = health(meta)
    save_meta(meta)
    mark = {"ok": "✅", "waiting": "⏸", "external": "ℹ️"}.get(meta["health"], "•")
    print(f"  {mark} {entry.name:<28} {meta['health']:<8} {detail}")
    if requires_key:
        print(f"      needs a key -> env var {key_env}")
    if prep.get("manager"):
        print(f"      deps: {prep['detail']}")
    return meta


def session_save(picked: list[Entry], description: str = "") -> Path:
    ts = datetime.now().strftime("%Y%m%d-%H%M%S")
    slug = re.sub(r"[^a-z0-9]+", "-", (description or "session").lower()).strip("-")[:40] or "session"
    lines = [f"# Session {ts} - {slug}", "",
             f"project: {description or '(not described)'}",
             "plugins: " + ", ".join(e.id for e in picked), "",
             "## Plan", "- [ ] work on the project", "",
             "## Progress", "- [ ]"]
    path = P("sessions") / f"{ts}-{slug}.md"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


# ---------------------------------------------------------------- menu

def ask(prompt: str) -> str:
    try:
        return input(prompt).strip()
    except (EOFError, KeyboardInterrupt):
        print()
        return "q"


def apply_expansion_rules(picks: list[Entry]) -> list[Entry]:
    """Rules are binding: an active expansion's rule can pull extra entries in."""
    picked = {e.id for e in picks}
    extra: list[Entry] = []
    for info in expansion_infos():
        if not set(info["ids"]) & picked:
            continue
        for rule in info["rules"]:
            low = rule.lower()
            for entry in all_entries():
                if entry.id in picked:
                    continue
                if entry.name.lower() in low or entry.id in low:
                    extra.append(entry)
                    picked.add(entry.id)
    return picks + extra


def suggest(description: str, limit: int = 6) -> list[Entry]:
    words = {w for w in re.findall(r"[a-z0-9]+", description.lower())
             if len(w) > 2 and w not in STOP_WORDS}
    scored: list[tuple[int, Entry]] = []
    for entry in all_entries():
        text = f"{entry.name} {entry.description} {entry.type} {entry.source}".lower()
        hits = sum(1 for w in words if re.search(rf"\b{re.escape(w)}\b", text))
        if hits:
            scored.append((hits, entry))
    scored.sort(key=lambda pair: (-pair[0], pair[1].name))
    if scored:
        picks = [e for _, e in scored[:limit]]
    else:
        defaults = ("taste-skill", "superpowers", "context7", "playwright-mcp",
                    "repomix", "planning-with-files")
        picks = [e for e in (find(i) for i in defaults) if e][:limit]
    return apply_expansion_rules(picks)


def suggest_flow() -> tuple[str, list[Entry]]:
    print("\n🤖 Please talk with other AI agents to plan your project, so I can suggest plugins accurately.")
    description = ask("Describe your project (a long prompt is fine): ")
    if not description:
        return "", []
    picks = suggest(description)
    if not picks:
        print("No matches - browse the catalog instead.")
        return description, []
    print("\nBased on your project, I suggest:")
    for n, entry in enumerate(picks, 1):
        words = [w for w in re.findall(r"[a-z0-9]+", description.lower())
                 if len(w) > 2 and re.search(rf"\b{w}\b", f"{entry.name} {entry.description}".lower())]
        why = f"matches: {', '.join(words[:3])}" if words else "popular default"
        print(f" {n}.) {entry.name} · {entry.type} · {why}")
    rules = expansion_rules()
    if rules:
        print("\nExpansion rules in effect (follow them):")
        for name, rule in rules[:8]:
            print(f" - [{name}] {rule}")
    return description, picks


def picker(initial: list[Entry] | None = None) -> list[Entry] | None:
    selected = {e.id for e in initial or []}
    entries = all_entries()[:listing_limit()]
    page, per = 0, 10
    while True:
        pages = max(1, (len(entries) + per - 1) // per)
        page = min(page, pages - 1)
        chunk = entries[page * per:(page + 1) * per]
        print(f"\nWhat plugins / MCPs would you like to work with?   "
              f"(page {page + 1}/{pages} · capacity {listing_limit()})")
        print(" 1.) ✨ AI will suggest        (describe your project, I'll pick for you)")
        for n, entry in enumerate(chunk, 2 + page * per):
            mark = "✅" if entry.id in selected else "  "
            print(f"{mark}{n:>3}.) {entry.name} · {entry.type} · {entry.description[:60]}")
        print(" n.) Next   p.) Previous   s.) Search   d.) Done   b.) Back")
        choice = ask("> ").lower()
        if choice == "1":
            _, picks = suggest_flow()
            selected |= {e.id for e in picks}
        elif choice == "n":
            page += 1
        elif choice == "p":
            page = max(0, page - 1)
        elif choice == "s":
            query = ask("Search: ").lower()
            found = [e for e in all_entries()[:listing_limit()]
                     if query and query in (e.name + e.description + e.id).lower()]
            if found:
                entries = found
                page = 0
            else:
                print("No matches.")
        elif choice == "d":
            if not selected:
                print("Nothing selected yet.")
                continue
            return [e for e in all_entries() if e.id in selected]
        elif choice == "b":
            return None
        elif choice.isdigit():
            index = int(choice) - 2
            if 0 <= index < len(entries):
                entry = entries[index]
                selected.discard(entry.id) if entry.id in selected else selected.add(entry.id)
            else:
                print("No such number.")
        else:
            print("I didn't get that. Reply with a number, or n / p / s / d / b.")


def confirm_apps(picked: list[Entry]) -> list[dict]:
    """Offer to install the companion apps the picked MCPs drive (menu flow)."""
    apps = needed_apps(picked)
    if not apps:
        return []
    print("\nCompanion apps this setup can use (not installed yet):")
    for app in apps:
        print(f" - {app['name']} · {app['why']} · winget id {app['winget']}")
    if not ask("Install them now with winget? (y/n) ").lower().startswith("y"):
        print("Skipped companion apps.")
        return []
    return install_apps(apps)


def install_and_report(picked: list[Entry], description: str = "") -> None:
    print("\n📦 Installing from Unix Vault...\n")
    metas = [install_one(e) for e in picked]
    healthy = sum(1 for m in metas if m.get("health") in ("ok", "external"))
    print(f"\nHealth check: {healthy} ok, {len(metas) - healthy} pending")
    path = session_save(picked, description)
    print(f"Session saved: sessions/{path.name}")
    print("\nWhat are we building first?")


def start_project() -> None:
    picked = picker()
    if picked is None:
        return
    description = ""
    if not picked:
        description, picked = suggest_flow()
        if not picked:
            return
    while True:
        print("\nSelected:")
        for n, entry in enumerate(picked, 1):
            print(f" {n}.) {entry.name} · {entry.type}")
        print("\n 1.) Let's start working!\n 2.) Add more\n 3.) Remove some\n 4.) Custom message")
        choice = ask("> ")
        if choice == "1":
            break
        if choice == "2":
            extra = picker(picked)
            if extra is not None:
                picked = extra
        elif choice == "3":
            raw = ask("Remove which numbers (comma separated): ")
            drop = {int(x) for x in re.findall(r"\d+", raw)}
            picked = [e for n, e in enumerate(picked, 1) if n not in drop]
        elif choice == "4":
            message = ask("Custom message: ")
            description = (description + " " + message).strip()
            new_picks = suggest(description)
            if new_picks:
                picked = new_picks
            print("Re-suggested from your message.")
        else:
            print("Pick 1-4.")
        if not picked:
            print("Nothing selected - back to the picker.")
            picked = picker() or []
            if not picked:
                return
    confirm_apps(picked)
    install_and_report(picked, description)


def browse_catalog() -> None:
    entries = all_entries()
    print(f"\nCatalog: {len(entries)} entries\n")
    for entry in entries:
        print(f" {entry.name} · {entry.type} · {entry.description}  [{entry.id}]")


def search_catalog() -> None:
    query = ask("Search: ").lower()
    hits = [e for e in all_entries() if query in (e.name + e.description + e.id + e.type).lower()]
    if not hits:
        print("No matches.")
        return
    for entry in hits:
        print(f" {entry.name} · {entry.type} · {entry.description}  [{entry.id}]")


def resume_session() -> None:
    files = sorted(P("sessions").glob("*.md"))
    if not files:
        print("No sessions yet.")
        return
    latest = files[-1]
    text = latest.read_text(encoding="utf-8")
    print(f"\n--- {latest.name} ---\n{text}")
    line = next((ln for ln in text.splitlines() if ln.startswith("plugins:")), "")
    ids = [i.strip() for i in line.replace("plugins:", "").split(",") if i.strip()]
    picked = [e for e in (find(i) for i in ids) if e]
    if picked and ask("Continue with these plugins? (y/n) ").lower().startswith("y"):
        confirm_apps(picked)
        install_and_report(picked, "resumed session")


def expansion_dir() -> Path:
    return P("expansions") / "expansion database"


def parse_expansion(path: Path) -> dict:
    info = {"file": path.stem, "name": path.stem, "description": "",
            "capacity": 100, "rules": [], "ids": []}
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("#"):
            body = line.lstrip("#").strip()
            if ":" not in body:
                continue
            key, value = (part.strip() for part in body.split(":", 1))
            key = key.lower()
            if key == "expansion" and value:
                info["name"] = value
            elif key == "description":
                info["description"] = value
            elif key == "capacity":
                try:
                    info["capacity"] = max(0, int(value))
                except ValueError:
                    pass
            elif key == "rule" and value:
                info["rules"].append(value)
            continue
        info["ids"].append(line)
    return info


def expansion_infos() -> list[dict]:
    return [parse_expansion(p) for p in sorted(expansion_dir().glob("*.txt"))]


def expansions() -> dict[str, list[str]]:
    return {info["file"]: info["ids"] for info in expansion_infos()}


def listing_limit() -> int:
    """Base listing is 100 entries; every expansion adds its capacity."""
    return 100 + sum(info["capacity"] for info in expansion_infos())


def expansion_rules() -> list[tuple[str, str]]:
    return [(info["name"], rule) for info in expansion_infos() for rule in info["rules"]]


def save_expansion(info: dict) -> None:
    expansion_dir().mkdir(parents=True, exist_ok=True)
    header = [f"# expansion: {info['name']}", f"# capacity: {info['capacity']}"]
    if info.get("description"):
        header.append(f"# description: {info['description']}")
    header += [f"# rule: {rule}" for rule in info["rules"]]
    (expansion_dir() / f"{info['file']}.txt").write_text(
        "\n".join(header + info["ids"]) + "\n", encoding="utf-8")


def settings() -> None:
    while True:
        print(SETTINGS_MENU)
        choice = ask("> ").lower()
        if choice in ("b", "q"):
            return
        if choice == "1":
            name = ask("Expansion name: ")
            raw = ask("Plugin ids (comma separated): ")
            ids = [i.strip() for i in raw.split(",") if i.strip()]
            unknown = [i for i in ids if not find(i)]
            if unknown:
                print("Unknown ids (skipped): " + ", ".join(unknown))
            ids = [i for i in ids if find(i)]
            cap_raw = ask("Capacity (extra listing slots, default 100): ") or "100"
            try:
                capacity = max(0, int(cap_raw))
            except ValueError:
                capacity = 100
            rules_raw = ask("Rules (semicolon separated, optional): ")
            rules = [r.strip() for r in rules_raw.split(";") if r.strip()]
            if name and ids:
                safe = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
                save_expansion({"file": safe, "name": name, "description": "",
                                "capacity": capacity, "rules": rules, "ids": ids})
                print(f"Expansion '{safe}' saved: {len(ids)} plugins, capacity {capacity}, {len(rules)} rules.")
        elif choice == "2":
            infos = {i["file"]: i for i in expansion_infos()}
            if not infos:
                print("No expansions yet.")
                continue
            for n, info in enumerate(infos.values(), 1):
                print(f" {n}.) {info['name']} ({len(info['ids'])} ids · capacity {info['capacity']} · {len(info['rules'])} rules)")
            try:
                info = list(infos.values())[int(ask("Edit which: ")) - 1]
            except (ValueError, IndexError):
                print("Bad choice.")
                continue
            action = ask("1.) Add ids  2.) Remove ids  3.) Set capacity  4.) Add rule  5.) Clear rules: ")
            if action in ("1", "2"):
                raw = ask("Ids (comma separated): ")
                ids = [i.strip() for i in raw.split(",") if i.strip()]
                if action == "1":
                    info["ids"] += [i for i in ids if find(i) and i not in info["ids"]]
                else:
                    info["ids"] = [i for i in info["ids"] if i not in ids]
            elif action == "3":
                raw = ask(f"Capacity (now {info['capacity']}): ")
                try:
                    info["capacity"] = max(0, int(raw))
                except ValueError:
                    print("Not a number.")
            elif action == "4":
                rule = ask("Rule: ")
                if rule:
                    info["rules"].append(rule)
            elif action == "5":
                info["rules"] = []
            save_expansion(info)
            print(f"Expansion '{info['file']}' saved: {len(info['ids'])} ids, "
                  f"capacity {info['capacity']}, {len(info['rules'])} rules.")
        elif choice == "3":
            packs = expansions()
            for n, name in enumerate(packs, 1):
                print(f" {n}.) {name}")
            try:
                name = list(packs)[int(ask("Remove which: ")) - 1]
            except (ValueError, IndexError):
                print("Bad choice.")
                continue
            if ask(f"Delete expansion '{name}'? (y/n) ").lower().startswith("y"):
                (expansion_dir() / f"{name}.txt").unlink(missing_ok=True)
                print("Deleted.")
        elif choice == "4":
            entry_id = ask("id (kebab-case): ")
            etype = ask(f"type {TYPES}: ")
            name = ask("name: ")
            source = ask("source (github.com/... / npx ... / https://...): ")
            desc = ask("what it does: ")
            if not all((entry_id, name, source)):
                print("id, name and source are required.")
            elif find(entry_id):
                print("That id already exists.")
            elif etype not in TYPES:
                print(f"Type must be one of {TYPES}.")
            else:
                append_catalog(Entry(entry_id, etype, name, source, desc))
                print(f"Added {entry_id} to the catalog.")
        elif choice == "5":
            entry_id = ask("Plugin id to remove from catalog: ")
            if not remove_catalog_line(entry_id):
                print("Not in catalog.")
            else:
                print("Removed from catalog.")
                if ask("Also delete installed files + registry? (y/n) ").lower().startswith("y"):
                    shutil.rmtree(P("downloaded") / entry_id, ignore_errors=True)
                    registry_path(entry_id).unlink(missing_ok=True)
                    print("Installed files deleted.")
        elif choice == "6":
            metas = load_metas()
            if not metas:
                print("Nothing installed yet.")
                continue
            for n, meta in enumerate(metas, 1):
                state = "on" if meta.get("enabled") else "off"
                print(f" {n}.) {meta['name']} [{meta['id']}] - {state}")
            try:
                meta = metas[int(ask("Toggle which: ")) - 1]
            except (ValueError, IndexError):
                print("Bad choice.")
                continue
            meta["enabled"] = not meta.get("enabled", True)
            save_meta(meta)
            print(f"{meta['name']} is now {'on' if meta['enabled'] else 'off'}.")
        elif choice == "7":
            metas = [m for m in load_metas() if m.get("requiresKey")]
            if not metas:
                print("No plugin needs a key right now.")
                continue
            for meta in metas:
                env = meta.get("keyEnv") or "UNIX_VAULT_KEY"
                print(f" {meta['name']:<24} setx {env} \"your-key-here\"")
            print("\nKeys live in environment variables, never in catalog or registry files.")
        elif choice == "8":
            metas = load_metas()
            if not metas:
                print("Nothing installed yet.")
                continue
            for meta in metas:
                meta["health"] = health(meta)
                save_meta(meta)
                mark = {"ok": "✅", "waiting": "⏸", "external": "ℹ️"}.get(meta["health"], "•")
                print(f" {mark} {meta['name']:<28} {meta['health']}")
        elif choice == "9":
            metas = load_metas()
            if not metas:
                print("Nothing installed yet.")
            for meta in metas:
                mark = {"ok": "✅", "waiting": "⏸", "external": "ℹ️"}.get(meta.get("health"), "•")
                state = "on" if meta.get("enabled") else "off"
                print(f" {mark} {meta['name']:<24} {meta['type']:<7} {state:<3} {meta.get('installedAt', '')}")
        elif choice == "10":
            print(" 1.) Backup  2.) Restore latest  3.) Reset")
            sub = ask("> ")
            if sub == "1":
                backups = ROOT / "backups"
                backups.mkdir(exist_ok=True)
                target = backups / f"unix-vault-{datetime.now():%Y%m%d-%H%M%S}.zip"
                with zipfile.ZipFile(target, "w") as zf:
                    for rel in ("vault.json", "plugins.txt", "agent.md", "rules.md", "skill.md"):
                        zf.write(ROOT / rel, rel)
                    for path in expansion_dir().glob("*.txt"):
                        zf.write(path, f"expansions/{path.name}")
                    for path in P("database").glob("*.json"):
                        zf.write(path, f"plugins/database/{path.name}")
                print(f"Backup: {target}")
            elif sub == "2":
                backups = sorted((ROOT / "backups").glob("*.zip"))
                if not backups:
                    print("No backups.")
                    continue
                with zipfile.ZipFile(backups[-1]) as zf:
                    zf.extractall(ROOT)
                print(f"Restored {backups[-1].name}")
            elif sub == "3":
                if ask("Type RESET to delete downloaded plugins, registry and cache: ") == "RESET":
                    for key in ("downloaded", "database", "cache"):
                        shutil.rmtree(P(key), ignore_errors=True)
                        P(key).mkdir(parents=True, exist_ok=True)
                    print("Reset done.")
                else:
                    print("Cancelled.")
        else:
            print("Pick 1-10 or b.")


def import_setup() -> None:
    raw = ask("Path to file (plugins.txt, plugin list.txt, mcp.json): ")
    path = Path(raw.strip('"'))
    if not path.exists():
        print("File not found.")
        return
    added = 0
    if path.suffix == ".json":
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            print("Not valid JSON.")
            return
        servers = data.get("mcpServers", data)
        for name, conf in servers.items():
            if find(name) or not isinstance(conf, dict):
                continue
            args = " ".join(conf.get("args", []))
            source = conf.get("url") or (conf.get("command", "") + (" " + args if args else "")) or "imported"
            append_catalog(Entry(name, "mcp", name, source, f"imported from {path.name}"))
            added += 1
    else:
        for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
            parts = [p.strip() for p in line.split("|")]
            if len(parts) == 5 and not find(parts[0]):
                append_catalog(Entry(*parts))
                added += 1
    print(f"Imported {added} entries.")


def export_setup() -> None:
    exports = ROOT / "exports"
    exports.mkdir(exist_ok=True)
    target = exports / f"unix-vault-{datetime.now():%Y%m%d-%H%M%S}.zip"
    with zipfile.ZipFile(target, "w") as zf:
        for rel in ("vault.json", "plugins.txt", "agent.md", "rules.md", "skill.md"):
            zf.write(ROOT / rel, rel)
        for path in expansion_dir().glob("*.txt"):
            zf.write(path, f"expansions/{path.name}")
    print(f"Exported: {target}")


def menu() -> None:
    while True:
        print(MAIN_MENU)
        choice = ask("> ").lower()
        if choice in ("10", "q", "quit", "exit"):
            print("Vault closed.")
            return
        if choice == "1":
            start_project()
        elif choice == "2":
            resume_session()
        elif choice == "3":
            browse_catalog()
        elif choice == "4":
            settings()
        elif choice == "5":
            import_setup()
        elif choice == "6":
            export_setup()
        elif choice == "7":
            search_catalog()
        elif choice == "8":
            print(HELP)
        elif choice == "9":
            count = sync_views()
            print(f"Catalog synced: {count} entries.")
            validate()
        else:
            print("I didn't get that. Reply with a number 1-10, or 'q' to quit.")


# ---------------------------------------------------------------- commands

def validate() -> bool:
    problems: list[str] = []
    entries, errors = parse_catalog()
    problems += errors
    ids = {e.id for e in entries}
    for meta in load_metas():
        if meta.get("id") not in ids:
            problems.append(f"registry {meta.get('id')}: not in catalog")
    for name, expansion_ids in expansions().items():
        for entry_id in expansion_ids:
            if entry_id not in ids:
                problems.append(f"expansion {name}: unknown id {entry_id}")
    if problems:
        print(f"Validation: {len(problems)} problem(s)")
        for problem in problems:
            print("  -", problem)
        return False
    print(f"Validation: OK ({len(entries)} entries)")
    return True


def cmd_list(args: argparse.Namespace) -> None:
    if args.installed:
        for meta in load_metas():
            print(f"{meta['id']:<28} {meta['type']:<7} {meta.get('health', '?'):<8} "
                  f"{'on' if meta.get('enabled') else 'off'}")
        return
    for entry in all_entries():
        if args.type and entry.type != args.type:
            continue
        print(f"{entry.id:<28} {entry.type:<7} {entry.name:<28} {entry.description}")


def cmd_add(args: argparse.Namespace) -> None:
    if find(args.id):
        print(f"{args.id} already in the catalog.")
        return
    if args.type not in TYPES:
        print(f"Type must be one of {TYPES}.")
        return
    append_catalog(Entry(args.id, args.type, args.name, args.source, args.description))
    print(f"Added {args.id}.")


def cmd_remove(args: argparse.Namespace) -> None:
    if not remove_catalog_line(args.id):
        print("Not in catalog.")
        return
    print(f"Removed {args.id} from catalog.")
    if args.installed:
        shutil.rmtree(P("downloaded") / args.id, ignore_errors=True)
        registry_path(args.id).unlink(missing_ok=True)
        print("Installed files deleted.")


def cmd_install(args: argparse.Namespace) -> None:
    entries = all_entries() if args.target == "all" else [find(args.target)]
    if not entries or entries[0] is None:
        print("Unknown id.")
        return
    if getattr(args, "apps", False):
        apps = needed_apps(entries)
        if apps:
            install_apps(apps)
        else:
            print("No companion apps missing.")
    results = [install_one(entry, force=args.force) for entry in entries]
    if args.target == "all":
        healthy = sum(1 for m in results if m.get("health") in ("ok", "external"))
        print(f"Health check: {healthy} ok, {len(results) - healthy} pending")


def cmd_connect(args: argparse.Namespace) -> None:
    metas = load_metas() if args.target == "all" else [load_meta(args.target)]
    metas = [m for m in metas if m]
    if not metas:
        print("Nothing installed.")
        return
    for meta in metas:
        meta["health"] = health(meta)
        save_meta(meta)
        mark = {"ok": "✅", "waiting": "⏸", "external": "ℹ️"}.get(meta["health"], "•")
        print(f" {mark} {meta['name']:<28} {meta['health']}")


def cmd_new(args: argparse.Namespace) -> None:
    if find(args.id):
        print("That id already exists.")
        return
    if args.type not in TYPES:
        print(f"Type must be one of {TYPES}.")
        return
    templates = ROOT / "templates"
    target = P("downloaded") / args.id
    target.mkdir(parents=True, exist_ok=True)
    values = {"{{id}}": args.id, "{{name}}": args.name or args.id,
              "{{description}}": args.description or "", "{{source}}": args.source or ""}
    if args.type == "mcp":
        meta = json.loads((templates / "mcp.json").read_text(encoding="utf-8"))
        meta.update({"id": args.id, "name": args.name or args.id,
                     "description": args.description or "", "command": args.source or ""})
        (target / "mcp.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    elif args.type == "skill":
        text = (templates / "skill.md").read_text(encoding="utf-8")
        for key, value in values.items():
            text = text.replace(key, value)
        (target / "SKILL.md").write_text(text, encoding="utf-8")
    else:
        meta = json.loads((templates / "plugin.json").read_text(encoding="utf-8"))
        for key, value in values.items():
            for field, val in meta.items():
                if val == key:
                    meta[field] = value
        meta.update({"id": args.id, "name": args.name or args.id,
                     "description": args.description or "", "source": args.source or ""})
        (target / "plugin.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    append_catalog(Entry(args.id, args.type, args.name or args.id,
                         args.source or "local", args.description or "scaffolded"))
    print(f"Scaffolded {args.id} ({args.type}) in plugins/downloaded/{args.id}")


def cmd_backup(_: argparse.Namespace) -> None:
    backups = ROOT / "backups"
    backups.mkdir(exist_ok=True)
    target = backups / f"unix-vault-{datetime.now():%Y%m%d-%H%M%S}.zip"
    with zipfile.ZipFile(target, "w") as zf:
        for rel in ("vault.json", "plugins.txt", "agent.md", "rules.md", "skill.md"):
            zf.write(ROOT / rel, rel)
        for path in expansion_dir().glob("*.txt"):
            zf.write(path, f"expansions/{path.name}")
        for path in P("database").glob("*.json"):
            zf.write(path, f"plugins/database/{path.name}")
    print(target)


def main() -> None:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    ensure_dirs()

    parser = argparse.ArgumentParser(prog="vault", description="Unix Vault CLI")
    sub = parser.add_subparsers(dest="cmd")

    sub.add_parser("menu", help="interactive menu (default)")
    sub.add_parser("validate", help="check catalog, registry and expansions")
    sub.add_parser("sync", help="regenerate the per-type list views")
    sub.add_parser("backup", help="zip catalogs, instructions and registry")

    p = sub.add_parser("list", help="list catalog or installed entries")
    p.add_argument("--type", choices=TYPES)
    p.add_argument("--installed", action="store_true")

    p = sub.add_parser("add", help="add a catalog entry")
    p.add_argument("id")
    p.add_argument("type")
    p.add_argument("name")
    p.add_argument("source")
    p.add_argument("description", nargs="?", default="")

    p = sub.add_parser("remove", help="remove a catalog entry")
    p.add_argument("id")
    p.add_argument("--installed", action="store_true", help="also delete files + registry")

    p = sub.add_parser("install", help="install one entry or all")
    p.add_argument("target")
    p.add_argument("--force", action="store_true")
    p.add_argument("--apps", action="store_true",
                   help="also install missing companion apps with winget")

    p = sub.add_parser("connect", help="health check one entry or all")
    p.add_argument("target")

    p = sub.add_parser("new", help="scaffold a new plugin from templates")
    p.add_argument("id")
    p.add_argument("--type", default="skill", choices=TYPES)
    p.add_argument("--name")
    p.add_argument("--source")
    p.add_argument("--description")

    args = parser.parse_args()
    if args.cmd in (None, "menu"):
        menu()
    elif args.cmd == "validate":
        sys.exit(0 if validate() else 1)
    elif args.cmd == "sync":
        print(f"Synced {sync_views()} entries.")
    elif args.cmd == "list":
        cmd_list(args)
    elif args.cmd == "add":
        cmd_add(args)
    elif args.cmd == "remove":
        cmd_remove(args)
    elif args.cmd == "install":
        cmd_install(args)
    elif args.cmd == "connect":
        cmd_connect(args)
    elif args.cmd == "new":
        cmd_new(args)
    elif args.cmd == "backup":
        cmd_backup(args)


if __name__ == "__main__":
    main()
