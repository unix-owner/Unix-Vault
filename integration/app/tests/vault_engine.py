"""Unix Vault engine: catalog parsing, suggestions, install/registry, expansions.

Uses a throwaway vault home per test, so the real catalog is never touched.
"""

import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.unix_vault import Vault  # noqa: E402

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
               test_bootstrap_seed):
        fn()
        print(f'{fn.__name__}: ok')
    print(f'unix vault engine: {n}/{n} checks passed')
