"""Unix Vault engine - catalog, registry, expansions, install and health checks.

The Vault home is a plain folder (see its vault.json). Resolution order:
UNIX_VAULT_HOME, DATA_DIR/vault when DATA_DIR is explicitly set, the local
Downloads/Unix Vault folder, then DATA_DIR/vault. Standard library only.
"""

from __future__ import annotations

import glob
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.request
import zipfile
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path

TYPES = ("skill", "mcp", "plugin", "agent")
KEY_HINTS = ("supabase", "notion", "figma", "firecrawl", "exa", "tavily",
             "apify", "github", "meshy", "context7", "openai", "anthropic")
COMMAND_PREFIXES = ("npx", "uvx", "node", "python", "python3", "docker", "deno", "bun")
# Companion desktop apps an MCP entry drives, and the toolchain a command MCP needs.
# Mirrors vault.py: id, name, winget package id, why, and detection (command or glob).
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

DEFAULT_CONFIG = {
    "name": "Unix Vault",
    "version": 1,
    "catalogs": {
        "master": "plugins.txt",
        "pluginList": "plugins/plugin list.txt",
        "skillList": "plugins/skill list.txt",
        "mcpList": "plugins/mcp list.txt",
    },
    "instructions": {"agent": "agent.md", "rules": "rules.md", "skill": "skill.md"},
    "paths": {
        "downloaded": "plugins/downloaded",
        "database": "plugins/database",
        "cache": "plugins/cache",
        "expansions": "expansions",
        "sessions": "sessions",
    },
}

SEED_DIR = Path(__file__).resolve().parent.parent / "vault_seed"


def resolve_home(data_dir: str | os.PathLike) -> Path:
    env_home = os.environ.get("UNIX_VAULT_HOME")
    if env_home:
        return Path(env_home)
    if os.environ.get("DATA_DIR"):
        return Path(data_dir) / "vault"
    downloads = Path.home() / "Downloads" / "Unix Vault"
    if downloads.is_dir():
        return downloads
    return Path(data_dir) / "vault"


def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def valid_id(entry_id: str) -> bool:
    return bool(re.fullmatch(r"[a-z0-9][a-z0-9-]*", entry_id or ""))


@dataclass
class Entry:
    id: str
    type: str
    name: str
    source: str
    description: str

    def line(self) -> str:
        return f"{self.id} | {self.type} | {self.name} | {self.source} | {self.description}"


class Vault:
    def __init__(self, home: str | os.PathLike):
        self.home = Path(home)
        self._bootstrap()

    # ------------------------------------------------------------ setup
    def _bootstrap(self) -> None:
        self.home.mkdir(parents=True, exist_ok=True)
        for rel in ("plugins/downloaded", "plugins/database", "plugins/cache",
                    "expansions/expansion database", "sessions"):
            (self.home / rel).mkdir(parents=True, exist_ok=True)
        config_path = self.home / "vault.json"
        if not config_path.exists():
            config_path.write_text(json.dumps(DEFAULT_CONFIG, indent=2) + "\n", encoding="utf-8")
        self.config = json.loads(config_path.read_text(encoding="utf-8"))
        master = self.path("catalogs", "master")
        if not (self.home / master).exists() and (SEED_DIR / "plugins.txt").exists():
            shutil.copy(SEED_DIR / "plugins.txt", self.home / master)
        for name in ("agent.md", "rules.md", "skill.md"):
            target = self.home / name
            if not target.exists() and (SEED_DIR / name).exists():
                shutil.copy(SEED_DIR / name, target)
        seed_exp = SEED_DIR / "expansions" / "expansion database"
        if seed_exp.is_dir():
            for path in seed_exp.glob("*.txt"):
                target = self.home / "expansions" / "expansion database" / path.name
                if not target.exists():
                    shutil.copy(path, target)

    def path(self, section: str, key: str) -> str:
        return self.config[section][key]

    def p(self, key: str) -> Path:
        return self.home / self.config["paths"][key]

    # ------------------------------------------------------------ catalog
    def catalog(self) -> list[dict]:
        entries, _ = self._parse_catalog()
        return [asdict(e) for e in entries]

    def _parse_catalog(self) -> tuple[list[Entry], list[str]]:
        path = self.home / self.path("catalogs", "master")
        entries: list[Entry] = []
        errors: list[str] = []
        seen: set[str] = set()
        if not path.exists():
            return entries, [f"{path.name} missing"]
        for n, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            parts = [p.strip() for p in line.split("|")]
            if len(parts) != 5:
                errors.append(f"{path.name}:{n}: expected 5 fields")
                continue
            entry = Entry(*parts)
            if not valid_id(entry.id):
                errors.append(f"{path.name}:{n}: bad id {entry.id!r}")
            elif entry.type not in TYPES:
                errors.append(f"{path.name}:{n}: unknown type {entry.type!r}")
            elif entry.id in seen:
                errors.append(f"{path.name}:{n}: duplicate id {entry.id!r}")
            else:
                seen.add(entry.id)
                entries.append(entry)
        return entries, errors

    def entry(self, entry_id: str) -> Entry | None:
        return next((e for e in self._parse_catalog()[0] if e.id == entry_id), None)

    def add_entry(self, entry_id: str, etype: str, name: str, source: str,
                  description: str = "") -> dict:
        if not valid_id(entry_id):
            raise ValueError("id must be kebab-case")
        if etype not in TYPES:
            raise ValueError(f"type must be one of {TYPES}")
        if self.entry(entry_id):
            raise ValueError("id already exists")
        with (self.home / self.path("catalogs", "master")).open("a", encoding="utf-8") as fh:
            fh.write(Entry(entry_id, etype, name, source, description).line() + "\n")
        self.sync_views()
        return asdict(self.entry(entry_id))

    def remove_entry(self, entry_id: str, installed: bool = False) -> bool:
        path = self.home / self.path("catalogs", "master")
        lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
        kept = [ln for ln in lines
                if not (ln.strip() and not ln.lstrip().startswith("#")
                        and ln.split("|")[0].strip() == entry_id)]
        if len(kept) == len(lines):
            return False
        path.write_text("".join(kept), encoding="utf-8")
        self.sync_views()
        if installed:
            shutil.rmtree(self.p("downloaded") / entry_id, ignore_errors=True)
            (self.p("database") / f"{entry_id}.json").unlink(missing_ok=True)
        return True

    def sync_views(self) -> int:
        entries, _ = self._parse_catalog()
        views = {"plugin": "pluginList", "skill": "skillList", "mcp": "mcpList"}
        for ptype, key in views.items():
            lines = [f"# generated from plugins.txt - type = {ptype}",
                     "# id | name | source | what it does"]
            lines += [f"{e.id} | {e.name} | {e.source} | {e.description}"
                      for e in entries if e.type == ptype]
            (self.home / self.path("catalogs", key)).write_text(
                "\n".join(lines) + "\n", encoding="utf-8")
        return len(entries)

    # ------------------------------------------------------------ registry
    def registry(self) -> list[dict]:
        metas = []
        for path in sorted(self.p("database").glob("*.json")):
            try:
                metas.append(json.loads(path.read_text(encoding="utf-8")))
            except json.JSONDecodeError:
                continue
        return metas

    def meta(self, entry_id: str) -> dict | None:
        path = self.p("database") / f"{entry_id}.json"
        if not path.exists():
            return None
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return None

    def _save_meta(self, meta: dict) -> None:
        (self.p("database") / f"{meta['id']}.json").write_text(
            json.dumps(meta, indent=2) + "\n", encoding="utf-8")

    # ------------------------------------------------------------ install
    @staticmethod
    def _source_kind(source: str) -> str:
        if source.startswith(("http://", "https://")):
            return "url"
        first = source.split()[0] if source.split() else ""
        if first in COMMAND_PREFIXES:
            return "command"
        if source.startswith("github.com/"):
            return "git"
        return "external"

    @staticmethod
    def _key_info(entry: Entry) -> tuple[bool, str | None]:
        if entry.type == "mcp" and any(h in entry.id for h in KEY_HINTS):
            return True, "UNIX_VAULT_" + entry.id.upper().replace("-", "_") + "_KEY"
        return False, None

    def _git_download(self, entry: Entry) -> tuple[bool, str]:
        url = "https://" + entry.source if entry.source.startswith("github.com/") else entry.source
        tmp = self.p("cache") / f"{entry.id}.tmp"
        target = self.p("downloaded") / entry.id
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

    @staticmethod
    def _app_installed(app: dict) -> bool:
        for cmd in app.get("commands", []):
            if shutil.which(cmd):
                return True
        for pattern in app.get("paths", []):
            if glob.glob(os.path.expandvars(pattern)):
                return True
        return False

    def needed_apps(self, entries: list[Entry]) -> list[dict]:
        """Companion apps/toolchains the picked entries need that are not installed yet."""
        want: list[str] = []
        for entry in entries:
            ids = list(APP_HINTS.get(entry.id, []))
            if entry.type == "mcp" and self._source_kind(entry.source) == "command":
                ids += COMMAND_APPS.get(entry.source.split()[0], [])
            for app_id in ids:
                if app_id not in want:
                    want.append(app_id)
        return [APPS[a] for a in want if not self._app_installed(APPS[a])]

    @staticmethod
    def _install_app(app: dict) -> tuple[bool, str]:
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

    def install_apps(self, apps: list[dict]) -> list[dict]:
        """Install every listed app in order; a failure never stops the rest."""
        results = []
        for app in apps:
            ok, detail = self._install_app(app)
            results.append({"id": app["id"], "name": app["name"], "winget": app["winget"],
                            "ok": ok, "detail": detail})
        return results

    @staticmethod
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

    def _prepare_entry(self, folder: Path, entry: Entry) -> dict:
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
            ok, detail = self._run_prepare(cmd, folder)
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
                ok, detail = self._run_prepare(["uv", "sync"], folder)
                result.update(prepared=ok, manager="uv", detail=detail)
                return result
            if has_reqs:
                vpy = folder / (".venv/Scripts/python.exe" if os.name == "nt" else ".venv/bin/python")
                ok, detail = self._run_prepare([sys.executable, "-m", "venv", ".venv"], folder, 180)
                if ok:
                    ok, detail = self._run_prepare([str(vpy), "-m", "pip", "install",
                                                    "-r", "requirements.txt"], folder, 600)
                result.update(prepared=ok, manager="pip", detail=detail)
                return result
            result.update(manager="uv", detail="uv not found - install uv first")
            return result
        if (folder / "Cargo.toml").exists():
            result.update(manager="cargo", detail="Rust project - run cargo build --release")
        return result

    def _prepare_command(self, entry: Entry, folder: Path) -> dict:
        """Prefetch an npx package into the npm cache so the command MCP is ready to run."""
        result = {"prepared": False, "manager": None, "detail": "runs on first use"}
        parts = entry.source.split()
        if len(parts) > 1 and parts[0] == "npx":
            spec = parts[1]
            if not shutil.which("npm"):
                result.update(manager="npm", detail="npm not found")
                return result
            ok, detail = self._run_prepare(["npm", "cache", "add", spec, "--no-audit", "--no-fund"],
                                           folder, 300)
            result.update(prepared=ok, manager="npm", detail="npm cache ok" if ok else detail)
        return result

    def health(self, meta: dict) -> str:
        if meta.get("type") != "mcp":
            folder = self.p("downloaded") / meta["id"]
            return "ok" if folder.exists() and any(folder.iterdir()) else "waiting"
        if meta.get("url"):
            return "ok" if self._mcp_handshake(meta["url"]) else "waiting"
        command = meta.get("command") or ""
        exe = command.split()[0] if command else ""
        if exe:
            return "ok" if shutil.which(exe) else "waiting"
        return "external" if self._source_kind(meta.get("source", "")) == "external" else "waiting"

    def _mcp_handshake(self, url: str) -> bool:
        """Speak the first MCP message (initialize) instead of just pinging.

        A JSON-RPC result OR error means the endpoint really is an MCP server;
        a plain web page or a dead host answers neither.
        """
        payload = json.dumps({
            "jsonrpc": "2.0", "id": 1, "method": "initialize",
            "params": {"protocolVersion": "2025-06-18", "capabilities": {},
                       "clientInfo": {"name": "unix-vault", "version": "1"}},
        }).encode()
        req = urllib.request.Request(url, data=payload, method="POST", headers={
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
            "User-Agent": "unix-vault/1",
        })
        try:
            with urllib.request.urlopen(req, timeout=4) as resp:
                body = resp.read(4096).decode("utf-8", "replace")
        except Exception:
            return False
        return '"result"' in body or '"error"' in body

    def install(self, entry_id: str, force: bool = False) -> dict:
        entry = self.entry(entry_id)
        if not entry:
            return {"id": entry_id, "name": entry_id, "status": "failed",
                    "detail": "not in catalog", "health": "failed"}
        meta = self.meta(entry_id)
        folder = self.p("downloaded") / entry_id
        if meta and folder.exists() and not force:
            return {"id": entry_id, "name": entry.name, "status": "installed",
                    "detail": "already installed", "health": meta.get("health", "waiting"),
                    "requiresKey": meta.get("requiresKey", False), "keyEnv": meta.get("keyEnv"),
                    "prepared": meta.get("prepared", False),
                    "prepDetail": meta.get("prepDetail", "")}
        kind = self._source_kind(entry.source)
        requires_key, key_env = self._key_info(entry)
        detail = ""
        prep = {"prepared": False, "manager": None, "detail": "nothing to prepare"}
        if kind == "git":
            ok, detail = self._git_download(entry)
            if ok:
                prep = self._prepare_entry(folder, entry)
            else:
                folder.mkdir(parents=True, exist_ok=True)
        else:
            folder.mkdir(parents=True, exist_ok=True)
            filename = {"url": "source.txt", "command": "command.txt"}.get(kind, "source.txt")
            (folder / filename).write_text(entry.source + "\n", encoding="utf-8")
            detail = {"url": "remote MCP endpoint registered",
                      "command": "command registered"}.get(kind, "built-in / external")
            if kind == "command":
                prep = self._prepare_command(entry, folder)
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
        meta["health"] = self.health(meta)
        self._save_meta(meta)
        status = {"ok": "installed", "waiting": "queued", "external": "external"}.get(
            meta["health"], "installed")
        return {"id": entry_id, "name": entry.name, "status": status,
                "detail": detail, "health": meta["health"],
                "requiresKey": requires_key, "keyEnv": key_env,
                "prepared": bool(prep.get("prepared")),
                "prepDetail": prep.get("detail", "")}

    def install_many(self, ids: list[str], apps: bool = False) -> list[dict]:
        if apps:
            entries = [e for e in (self.entry(i) for i in ids[:50]) if e]
            needed = self.needed_apps(entries)
            if needed:
                self.install_apps(needed)
        results = []
        for entry_id in ids[:50]:
            try:
                results.append(self.install(entry_id))
            except Exception as exc:  # one failure never blocks the batch
                results.append({"id": entry_id, "name": entry_id,
                                "status": "failed", "detail": str(exc),
                                "health": "failed"})
        return results

    def check_all(self) -> list[dict]:
        out = []
        for meta in self.registry():
            meta["health"] = self.health(meta)
            self._save_meta(meta)
            out.append(meta)
        return out

    def toggle(self, entry_id: str) -> dict | None:
        meta = self.meta(entry_id)
        if not meta:
            return None
        meta["enabled"] = not meta.get("enabled", True)
        self._save_meta(meta)
        return meta

    # ------------------------------------------------------------ expansions
    def _expansion_info(self, path: Path) -> dict:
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

    def expansion_infos(self) -> list[dict]:
        folder = self.p("expansions") / "expansion database"
        return [self._expansion_info(path) for path in sorted(folder.glob("*.txt"))]

    def expansions(self) -> dict[str, list[str]]:
        return {info["file"]: info["ids"] for info in self.expansion_infos()}

    def listing_limit(self) -> int:
        """Base listing is 100 entries; every expansion adds its capacity."""
        return 100 + sum(info["capacity"] for info in self.expansion_infos())

    def expansion_rules(self) -> list[dict]:
        return [{"expansion": info["name"], "rule": rule}
                for info in self.expansion_infos() for rule in info["rules"]]

    def listing(self) -> list[dict]:
        return self.catalog()[:self.listing_limit()]

    def _save_expansion(self, info: dict) -> None:
        folder = self.p("expansions") / "expansion database"
        folder.mkdir(parents=True, exist_ok=True)
        header = [f"# expansion: {info['name']}", f"# capacity: {info['capacity']}"]
        if info.get("description"):
            header.append(f"# description: {info['description']}")
        header += [f"# rule: {rule}" for rule in info["rules"]]
        (folder / f"{info['file']}.txt").write_text(
            "\n".join(header + info["ids"]) + "\n", encoding="utf-8")

    def add_expansion(self, name: str, ids: list[str], capacity: int = 100,
                      rules: list[str] | None = None,
                      description: str = "") -> dict[str, list[str]]:
        clean = [i for i in ids if self.entry(i)]
        safe = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
        if not safe:
            raise ValueError("name required")
        try:
            capacity = max(0, int(capacity))
        except (TypeError, ValueError):
            capacity = 100
        self._save_expansion({
            "file": safe, "name": name.strip() or safe, "description": description,
            "capacity": capacity,
            "rules": [r.strip() for r in (rules or []) if r.strip()], "ids": clean,
        })
        return self.expansions()

    def update_expansion(self, name: str, ids: list[str] | None = None,
                         capacity: int | None = None, rules: list[str] | None = None,
                         description: str | None = None) -> dict | None:
        info = {i["file"]: i for i in self.expansion_infos()}.get(name)
        if not info:
            return None
        if ids is not None:
            info["ids"] = [i for i in ids if self.entry(i)]
        if capacity is not None:
            try:
                info["capacity"] = max(0, int(capacity))
            except (TypeError, ValueError):
                pass
        if rules is not None:
            info["rules"] = [r.strip() for r in rules if r.strip()]
        if description is not None:
            info["description"] = description
        self._save_expansion(info)
        return info

    def remove_expansion(self, name: str) -> bool:
        path = self.p("expansions") / "expansion database" / f"{name}.txt"
        if not path.exists():
            return False
        path.unlink()
        return True

    # ------------------------------------------------------------ misc
    def suggest(self, description: str, limit: int = 6) -> list[dict]:
        words = {w for w in re.findall(r"[a-z0-9]+", (description or "").lower())
                 if len(w) > 2 and w not in STOP_WORDS}
        scored: list[tuple[int, Entry, list[str]]] = []
        for entry in self._parse_catalog()[0]:
            text = f"{entry.name} {entry.description} {entry.type} {entry.source}".lower()
            hits = [w for w in words if re.search(rf"\b{re.escape(w)}\b", text)]
            if hits:
                scored.append((len(hits), entry, hits))
        scored.sort(key=lambda pair: (-pair[0], pair[1].name))
        if not scored:
            defaults = ("taste-skill", "superpowers", "context7",
                        "playwright-mcp", "repomix", "planning-with-files")
            picks = [dict(asdict(e), why="popular default")
                     for e in (self.entry(i) for i in defaults) if e][:limit]
        else:
            picks = [dict(asdict(e), why="matches: " + ", ".join(hits[:3]))
                     for _, e, hits in scored[:limit]]
        return self._apply_expansion_rules(picks)

    def _apply_expansion_rules(self, picks: list[dict]) -> list[dict]:
        """Rules are binding: an active expansion's rule can pull extra entries in."""
        picked = {p["id"] for p in picks}
        extra: list[dict] = []
        for info in self.expansion_infos():
            if not set(info["ids"]) & picked:
                continue
            for rule in info["rules"]:
                low = rule.lower()
                for entry in self._parse_catalog()[0]:
                    if entry.id in picked:
                        continue
                    if entry.name.lower() in low or entry.id in low:
                        extra.append(dict(asdict(entry), why=f"rule: {info['name']}"))
                        picked.add(entry.id)
        return picks + extra

    def session_context(self, ids: list[str] | None = None) -> str:
        """The prompt a session starts with: instructions + expansion rules + picks."""
        ids = ids or []
        chunks = ["# Unix Vault session", ""]
        for name in ("agent.md", "rules.md", "skill.md"):
            path = self.home / name
            text = path.read_text(encoding="utf-8").strip() if path.exists() else ""
            if text:
                chunks += [f"## {name}", text, ""]
        rules = self.expansion_rules()
        if rules:
            chunks.append("## Expansion rules (binding)")
            chunks += [f"- [{r['expansion']}] {r['rule']}" for r in rules]
            chunks.append("")
        entries = [e for e in (self.entry(i) for i in ids) if e]
        if entries:
            chunks.append("## Selected plugins")
            chunks += [f"- {e.name} ({e.type}) - {e.description}" for e in entries]
            chunks.append("")
        chunks.append(f"listing capacity: {self.listing_limit()}")
        return "\n".join(chunks)

    def session_save(self, ids: list[str], description: str = "") -> str:
        ts = datetime.now().strftime("%Y%m%d-%H%M%S")
        slug = re.sub(r"[^a-z0-9]+", "-", (description or "session").lower()).strip("-")[:40]
        lines = [f"# Session {ts} - {slug or 'session'}", "",
                 f"project: {description or '(not described)'}",
                 "plugins: " + ", ".join(ids), "",
                 self.session_context(ids), "",
                 "## Plan", "- [ ] work on the project", "",
                 "## Progress", "- [ ]"]
        path = self.p("sessions") / f"{ts}-{slug or 'session'}.md"
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return path.name

    def latest_session(self) -> dict | None:
        files = sorted(self.p("sessions").glob("*.md"))
        if not files:
            return None
        text = files[-1].read_text(encoding="utf-8")
        line = next((ln for ln in text.splitlines() if ln.startswith("plugins:")), "")
        return {"name": files[-1].name, "text": text,
                "ids": [i.strip() for i in line.replace("plugins:", "").split(",") if i.strip()]}

    def backup(self) -> str:
        folder = self.home / "backups"
        folder.mkdir(exist_ok=True)
        target = folder / f"unix-vault-{datetime.now():%Y%m%d-%H%M%S}.zip"
        with zipfile.ZipFile(target, "w") as zf:
            for name in ("vault.json", "plugins.txt", "agent.md", "rules.md", "skill.md"):
                path = self.home / name
                if path.exists():
                    zf.write(path, name)
            for path in (self.p("expansions") / "expansion database").glob("*.txt"):
                zf.write(path, f"expansions/{path.name}")
            for path in self.p("database").glob("*.json"):
                zf.write(path, f"plugins/database/{path.name}")
        return str(target)

    def import_text(self, text: str, filename: str = "import") -> int:
        """Merge catalog lines (id | type | name | source | desc) or an mcp.json."""
        text = text or ""
        added = 0
        if filename.endswith(".json") or text.strip().startswith("{"):
            try:
                data = json.loads(text)
            except json.JSONDecodeError as exc:
                raise ValueError("not valid JSON") from exc
            servers = data.get("mcpServers", data) if isinstance(data, dict) else {}
            for name, conf in servers.items():
                if not isinstance(conf, dict) or self.entry(name) or not valid_id(str(name)):
                    continue
                args = " ".join(conf.get("args", []))
                source = (conf.get("url")
                          or (conf.get("command", "") + (" " + args if args else ""))
                          or "imported")
                self.add_entry(name, "mcp", name, source, f"imported from {filename}")
                added += 1
            return added
        for line in text.splitlines():
            parts = [p.strip() for p in line.split("|")]
            if (len(parts) == 5 and parts[1] in TYPES and valid_id(parts[0])
                    and not self.entry(parts[0])):
                self.add_entry(*parts)
                added += 1
        return added

    def restore_latest(self) -> str | None:
        backups = sorted((self.home / "backups").glob("*.zip"))
        if not backups:
            return None
        with zipfile.ZipFile(backups[-1]) as zf:
            for member in zf.namelist():
                if ".." in member or member.startswith(("/", "\\")):
                    raise ValueError("unsafe backup member")
            zf.extractall(self.home)
        self.config = json.loads((self.home / "vault.json").read_text(encoding="utf-8"))
        return backups[-1].name

    def reset(self) -> None:
        for key in ("downloaded", "database", "cache"):
            shutil.rmtree(self.p(key), ignore_errors=True)
            self.p(key).mkdir(parents=True, exist_ok=True)

    def state(self) -> dict:
        entries = self.catalog()
        return {
            "home": str(self.home),
            "catalog": len(entries),
            "types": {t: sum(1 for e in entries if e["type"] == t) for t in TYPES},
            "installed": self.registry(),
            "expansions": self.expansions(),
            "expansion_details": self.expansion_infos(),
            "listing_limit": self.listing_limit(),
            "rules": self.expansion_rules(),
            "session": self.latest_session(),
        }
