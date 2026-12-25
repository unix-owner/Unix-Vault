"""Unix Vault engine: catalog parsing, suggestions, install/registry, expansions.

Uses a throwaway vault home per test, so the real catalog is never touched.
"""

import os
import shutil
import sys
import tempfile
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.unix_vault import APPS, Vault  # noqa: E402

n = 0


def ok(label, cond):
    global n
    assert cond, label
    n += 1


CATALOG = """# test catalog
taste-skill | skill | TasteSkill | github.com/Leonxlnx/taste-skill | art direction for the ui
playwright-mcp | mcp | Playwright MCP | npx @playwright/mcp@latest | browser control for pages
context7 | mcp | Context7 | https://mcp.context7.com/mcp | library docs
"""


def make_home():
    home = tempfile.mkdtemp(prefix='unix-vault-')
    os.makedirs(os.path.join(home, 'plugins'), exist_ok=True)
    with open(os.path.join(home, 'plugins.txt'), 'w', encoding='utf-8') as fh:
        fh.write(CATALOG)
    return home


def test_catalog():
    v = Vault(make_home())
    entries = v.catalog()
    ok('catalog parses 3 entries', len(entries) == 3)
    ok('type kept', entries[1]['type'] == 'mcp')
    ok('entry lookup by id', v.entry('context7').name == 'Context7')


def test_suggest():
    v = Vault(make_home())
    picks = v.suggest('browser ui for my project')
    ok('suggest returns matches', picks and picks[0]['id'] in ('playwright-mcp', 'taste-skill'))
    ok('why is filled in', bool(picks[0]['why']))


def test_install():
    home = make_home()
    v = Vault(home)
    res = v.install('playwright-mcp')
    ok('mcp command registered', res['status'] in ('installed', 'queued'))
    ok('registry file written',
       os.path.exists(os.path.join(home, 'plugins', 'database', 'playwright-mcp.json')))
    meta = v.meta('playwright-mcp')
    ok('command recorded', (meta['command'] or '').startswith('npx'))
    ok('health is a known status', meta['health'] in ('ok', 'waiting'))
    again = v.install('playwright-mcp')
    ok('second install is a no-op', again['detail'] == 'already installed')


def test_toggle():
    v = Vault(make_home())
    v.install('playwright-mcp')
    ok('starts enabled', v.meta('playwright-mcp')['enabled'])
    v.toggle('playwright-mcp')
    ok('toggles off', not v.meta('playwright-mcp')['enabled'])


def test_expansions():
    v = Vault(make_home())
    packs = v.add_expansion('Design Pack', ['taste-skill', 'nope'])
    ok('expansion written', 'design-pack' in packs)
    ok('unknown id skipped', packs['design-pack'] == ['taste-skill'])
    ok('remove works', v.remove_expansion('design-pack') and 'design-pack' not in v.expansions())


def test_session():
    v = Vault(make_home())
    name = v.session_save(['context7'], 'my project')
    latest = v.latest_session()
    ok('session file is latest', latest['name'] == name)
    ok('session ids read back', latest['ids'] == ['context7'])


def test_catalog_edit():
    v = Vault(make_home())
    v.add_entry('my-tool', 'plugin', 'My Tool', 'github.com/x/y', 'does a thing')
    ok('added', v.entry('my-tool') is not None)
    try:
        v.add_entry('my-tool', 'plugin', 'Dup', 'x', 'y')
        ok('duplicate rejected', False)
    except ValueError:
        ok('duplicate rejected', True)
    ok('removed', v.remove_entry('my-tool') and v.entry('my-tool') is None)


def test_state():
    v = Vault(make_home())
    st = v.state()
    ok('state counts catalog', st['catalog'] == 3)
    ok('state groups types', st['types']['mcp'] == 2)


def test_bootstrap_seed():
    v = Vault(tempfile.mkdtemp(prefix='unix-vault-empty-'))
    ok('seed catalog copied into an empty home', len(v.catalog()) > 0)


def test_prepare_and_apps():
    v = Vault(make_home())
    v.add_entry('blender-mcp', 'mcp', 'Blender MCP', 'npx blender-mcp', 'blender scene control')
    v.add_entry('figma-console', 'mcp', 'Figma Console', 'github.com/x/figma-console', 'figma console')
    v.add_entry('chrome-devtools', 'mcp', 'Chrome DevTools', 'github.com/x/chrome-devtools', 'chrome console')
    v.add_entry('claude-in-chrome', 'mcp', 'Claude in Chrome', 'Anthropic built-in connector', 'chrome')

    with mock.patch.object(Vault, '_app_installed', return_value=False):
        needed = v.needed_apps([v.entry('blender-mcp'), v.entry('figma-console')])
        ok('apps map mcp to companion apps + toolchain', [a['id'] for a in needed] == ['blender', 'node', 'figma'])
        deduped = v.needed_apps([v.entry('chrome-devtools'), v.entry('claude-in-chrome')])
        ok('shared app listed once', [a['id'] for a in deduped] == ['chrome'])
        ok('non-mcp never needs apps', v.needed_apps([v.entry('taste-skill')]) == [])
        ok('playwright-mcp only needs its toolchain, not Chrome',
           [a['id'] for a in v.needed_apps([v.entry('playwright-mcp')])] == ['node'])
    with mock.patch.object(Vault, '_app_installed', return_value=True):
        ok('no apps when already installed', v.needed_apps([v.entry('blender-mcp')]) == [])

    with mock.patch.object(Vault, '_install_app', side_effect=[(True, 'installed'), (False, 'winget failed (1)')]) as inst:
        res = v.install_apps([APPS['blender'], APPS['figma']])
        ok('install_apps reports each app', res[0]['ok'] and not res[1]['ok'] and res[0]['id'] == 'blender')
        ok('install_apps calls winget wrapper per app', inst.call_count == 2)

    root = Path(tempfile.mkdtemp(prefix='unix-vault-prep-'))
    entry = v.entry('figma-console')

    empty = root / 'empty'
    empty.mkdir()
    ok('empty folder not prepared', v._prepare_entry(empty, entry)['detail'] == 'not downloaded')

    plain = root / 'plain'
    plain.mkdir()
    (plain / 'README.md').write_text('x', encoding='utf-8')
    ok('plain repo needs no prepare', v._prepare_entry(plain, entry)['detail'] == 'nothing to prepare')

    node = root / 'node'
    node.mkdir()
    (node / 'package.json').write_text('{"name":"x","devDependencies":{"a":"1"}}', encoding='utf-8')
    with mock.patch.object(Vault, '_run_prepare', return_value=(True, 'npm ok')) as rp:
        out = v._prepare_entry(node, entry)
        ok('node repo is prepared with npm', out['prepared'] and out['manager'] == 'npm' and out['detail'] == 'npm ok')
        ok('npm install is production-only and ignores scripts',
           rp.call_args[0][0][:2] == ['npm', 'install'] and '--omit=dev' in rp.call_args[0][0]
           and '--ignore-scripts' in rp.call_args[0][0] and rp.call_args[0][1] == node)
    (node / 'node_modules').mkdir()
    ok('existing node_modules skipped', v._prepare_entry(node, entry)['detail'] == 'node_modules already present')
    shutil.rmtree(node / 'node_modules')
    (node / 'pnpm-lock.yaml').write_text('lock', encoding='utf-8')
    with mock.patch('modules.unix_vault.shutil.which', side_effect=lambda n: '/bin/pnpm' if n == 'pnpm' else None):
        with mock.patch.object(Vault, '_run_prepare', return_value=(True, 'pnpm ok')) as rp:
            out = v._prepare_entry(node, entry)
            ok('pnpm lock selects pnpm', out['manager'] == 'pnpm' and rp.call_args[0][0] == ['pnpm', 'install', '--prod', '--ignore-scripts'])
    (node / 'package.json').write_text('{bad', encoding='utf-8')
    (node / 'pnpm-lock.yaml').unlink()
    ok('invalid package.json reported', v._prepare_entry(node, entry)['detail'] == 'package.json is not valid JSON')

    py = root / 'py'
    py.mkdir()
    (py / 'requirements.txt').write_text('', encoding='utf-8')
    calls = []
    def fake_run(cmd, cwd, timeout=300):
        calls.append(cmd)
        return True, 'ok'
    with mock.patch.object(Vault, '_run_prepare', side_effect=fake_run):
        out = v._prepare_entry(py, entry)
        ok('requirements install into a venv', out['prepared'] and out['manager'] == 'pip' and len(calls) == 2)
        ok('requirements pip call', calls[1][1:4] == ['-m', 'pip', 'install'] and calls[1][-2:] == ['-r', 'requirements.txt'])

    uvproj = root / 'uv'
    uvproj.mkdir()
    (uvproj / 'pyproject.toml').write_text('[project]\nname="x"\n', encoding='utf-8')
    with mock.patch('modules.unix_vault.shutil.which', side_effect=lambda n: '/bin/uv' if n == 'uv' else None):
        with mock.patch.object(Vault, '_run_prepare', return_value=(True, 'uv ok')) as rp:
            out = v._prepare_entry(uvproj, entry)
            ok('uv sync when uv is available and runs', out['manager'] == 'uv' and rp.call_args[0][0] == ['uv', 'sync'])
    with mock.patch('modules.unix_vault.shutil.which', return_value=None):
        ok('pyproject without uv explained', v._prepare_entry(uvproj, entry)['detail'] == 'uv not found - install uv first')

    rust = root / 'rust'
    rust.mkdir()
    (rust / 'Cargo.toml').write_text('[package]\nname="x"\n', encoding='utf-8')
    ok('cargo repo noted', v._prepare_entry(rust, entry)['manager'] == 'cargo')

    git_entry = v.add_entry('sample-plugin', 'plugin', 'Sample', 'github.com/a/b', 'demo')
    folder = Path(v.p('downloaded')) / 'sample-plugin'
    def fake_clone(e):
        folder.mkdir(parents=True, exist_ok=True)
        (folder / 'README.md').write_text('x', encoding='utf-8')
        return True, 'https://github.com/a/b'
    with mock.patch.object(Vault, '_git_download', side_effect=fake_clone):
        with mock.patch.object(Vault, '_prepare_entry', return_value={'prepared': True, 'manager': 'npm', 'detail': 'npm ok'}):
            res = v.install('sample-plugin')
            meta = v.meta('sample-plugin')
            ok('install runs prepare after clone', res['prepared'] and meta['prepared'] and meta['prepManager'] == 'npm')
            ok('install returns prep detail', res['prepDetail'] == 'npm ok')

    with mock.patch.object(Vault, '_app_installed', return_value=False):
        with mock.patch.object(Vault, '_install_app', return_value=(True, 'installed')) as ia:
            v.install_many(['blender-mcp'], apps=True)
            ok('install_many apps flag installs missing apps', ia.called)

    cmd_dir = root / 'cmd'
    cmd_dir.mkdir()
    with mock.patch('modules.unix_vault.shutil.which', side_effect=lambda n: '/bin/npm' if n == 'npm' else None):
        with mock.patch.object(Vault, '_run_prepare', return_value=(True, 'npm ok')) as rp:
            out = v._prepare_command(v.entry('playwright-mcp'), cmd_dir)
            ok('npx command prefetched into npm cache',
               out['prepared'] and out['manager'] == 'npm' and out['detail'] == 'npm cache ok'
               and rp.call_args[0][0][:3] == ['npm', 'cache', 'add']
               and rp.call_args[0][0][3] == '@playwright/mcp@latest')
    with mock.patch('modules.unix_vault.shutil.which', return_value=None):
        ok('npx without npm reported', v._prepare_command(v.entry('playwright-mcp'), cmd_dir)['detail'] == 'npm not found')
    with mock.patch.object(Vault, '_run_prepare', return_value=(False, 'npm failed: 404')) as rp:
        with mock.patch('modules.unix_vault.shutil.which', side_effect=lambda n: '/bin/npm' if n == 'npm' else None):
            out = v._prepare_command(v.entry('playwright-mcp'), cmd_dir)
            ok('prefetch failure is recorded, not fatal', not out['prepared'] and '404' in out['detail'])

    with mock.patch.object(Vault, '_prepare_command', return_value={'prepared': True, 'manager': 'npm', 'detail': 'npm cache ok'}) as pc:
        res = v.install('playwright-mcp')
        ok('command install runs prefetch', pc.called and res['prepared'] and res['prepDetail'] == 'npm cache ok')
        ok('command registry records prefetch', v.meta('playwright-mcp')['prepManager'] == 'npm')


def test_expansion_capacity():
    v = Vault(make_home())
    v.add_expansion('Test Pack', ['taste-skill', 'nope'], capacity=50, rules=['prefer skills'])
    infos = {i['file']: i for i in v.expansion_infos()}
    ok('rules parsed', infos['test-pack']['rules'] == ['prefer skills'])
    ok('capacity parsed', infos['test-pack']['capacity'] == 50)
    ok('listing limit sums expansions',
       v.listing_limit() == 100 + sum(i['capacity'] for i in v.expansion_infos()))
    ok('listing is capped by the limit', len(v.listing()) <= v.listing_limit())
    ok('rules are exposed', any(r['rule'] == 'prefer skills' for r in v.expansion_rules()))


if __name__ == '__main__':
    for fn in (test_catalog, test_suggest, test_install, test_toggle, test_expansions,
               test_expansion_capacity, test_session, test_catalog_edit, test_state,
               test_bootstrap_seed, test_prepare_and_apps):
        fn()
        print(f'{fn.__name__}: ok')
    print(f'unix vault engine: {n}/{n} checks passed')
