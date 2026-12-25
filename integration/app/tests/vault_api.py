"""Unix Vault routes: auth gate, state, catalog cap, suggest, install context.

Runs the real Flask app against a temp DATA_DIR and a temp vault home, so the
developer's Downloads vault is never touched.
"""

import os
import sys
import tempfile
from unittest import mock

TMP = tempfile.mkdtemp(prefix='unichk-vault-api-')
os.environ['DATA_DIR'] = TMP
os.environ['SECRET_KEY'] = 'vault-api-test'
os.environ['UNIX_VAULT_HOME'] = os.path.join(TMP, 'vault')

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import accounts, app, unix_vault  # noqa: E402

n = 0


def ok(label, cond):
    global n
    assert cond, label
    n += 1


def client(admin=True):
    c = app.test_client()
    if admin:
        user = accounts.bootstrap_admin()
        with c.session_transaction() as sess:
            sess['user_id'] = user['id']
    return c


def test_gate():
    c = app.test_client()
    ok('page is login-gated', c.get('/vault').status_code == 302)
    ok('api needs auth', c.get('/api/vault/state').status_code == 401)


def test_state():
    c = client()
    r = c.get('/api/vault/state')
    data = r.get_json()
    ok('state 200', r.status_code == 200)
    ok('seed catalog loaded', data['catalog'] > 0)
    ok('listing limit is base + expansions', data['listing_limit'] >= 100)
    ok('rules exposed', isinstance(data['rules'], list))


def test_catalog_cap():
    c = client()
    entries = c.get('/api/vault/catalog').get_json()
    limit = c.get('/api/vault/state').get_json()['listing_limit']
    ok('catalog capped by listing limit', len(entries) <= limit)


def test_suggest_rules():
    c = client()
    picks = c.post('/api/vault/suggest',
                   json={'description': 'art direction for the ui'}).get_json()
    ok('suggest returns picks', isinstance(picks, list) and picks)
    ok('expansion rule pulled an entry in',
       any(p['why'] == 'rule: AI Design Studio' for p in picks))


def test_install_context():
    c = client()
    r = c.post('/api/vault/install', json={'ids': ['playwright-mcp'], 'description': 'test'})
    data = r.get_json()
    ok('install returns results', r.status_code == 200 and data['results'])
    ok('session saved', bool(data['session']))
    ok('session context composed', 'Unix Vault session' in data['context']
       and '## agent.md' in data['context'])


def test_apps_endpoint():
    c = client()
    Vault = type(unix_vault)
    with mock.patch.object(Vault, '_app_installed', return_value=False):
        r = c.post('/api/vault/apps', json={'ids': ['blender-mcp', 'unknown-id', 7]})
        data = r.get_json()
        ok('apps check lists missing companion apps', r.status_code == 200
           and [a['id'] for a in data['needed']] == ['blender']
           and data['results'] == [])
        with mock.patch.object(Vault, '_install_app', side_effect=[(True, 'installed'), (False, 'winget failed (1)')]) as ia:
            r = c.post('/api/vault/apps', json={'ids': ['blender-mcp', 'playwright-mcp'], 'install': True})
            data = r.get_json()
            ok('apps install runs winget wrapper per needed app',
               r.status_code == 200 and ia.call_count == 2
               and [x['ok'] for x in data['results']] == [True, False])


def test_toggle():
    c = client()
    r = c.post('/api/vault/toggle', json={'id': 'playwright-mcp'})
    ok('toggle works', r.status_code == 200 and r.get_json()['enabled'] is False)


def test_expansion_roundtrip():
    c = client()
    r = c.post('/api/vault/expansion', json={'name': 'Route Test', 'ids': ['context7'],
                                             'capacity': 25, 'rules': ['prefer docs']})
    ok('expansion add', r.status_code == 200)
    state = c.get('/api/vault/state').get_json()
    before = state['listing_limit']
    info = next(x for x in state['expansion_details'] if x['file'] == 'route-test')
    ok('capacity applied', info['capacity'] == 25)
    ok('rule stored', info['rules'] == ['prefer docs'])
    r = c.put('/api/vault/expansion/route-test', json={'capacity': 5, 'rules': []})
    ok('expansion update', r.status_code == 200)
    state = c.get('/api/vault/state').get_json()
    ok('listing limit updated', state['listing_limit'] == before - 20)
    ok('delete expansion', c.delete('/api/vault/expansion/route-test').status_code == 200)


def test_import():
    c = client()
    r = c.post('/api/vault/import',
               json={'text': 'route-mcp | mcp | Route MCP | npx route-mcp | imported'})
    ok('import added one', r.get_json()['added'] == 1)
    ok('imported entry visible',
       any(e['id'] == 'route-mcp' for e in c.get('/api/vault/catalog').get_json()))
    ok('remove imported', c.delete('/api/vault/catalog/route-mcp').status_code == 200)


def test_backup_restore():
    c = client()
    out = c.post('/api/vault/backup').get_json()
    ok('backup written', os.path.exists(out['backup']))
    ok('restore latest', c.post('/api/vault/restore').status_code == 200)


if __name__ == '__main__':
    for fn in (test_gate, test_state, test_catalog_cap, test_suggest_rules,
               test_install_context, test_apps_endpoint, test_toggle,
               test_expansion_roundtrip, test_import, test_backup_restore):
        fn()
        print(f'{fn.__name__}: ok')
    print(f'unix vault api: {n}/{n} checks passed')
