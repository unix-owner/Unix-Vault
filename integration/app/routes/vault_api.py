"""Unix Vault page and JSON API."""

from flask import Blueprint, abort, g, jsonify, render_template, request

from app import unix_vault

bp = Blueprint('vault_api', __name__)


@bp.before_request
def _admin_only():
    user = g.get('user')
    if not user or not user['is_admin']:
        if request.path.startswith('/api/'):
            return jsonify({'error': 'Admin only'}), 403
        abort(403)


def _body() -> dict:
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else {}


@bp.route('/vault')
def page():
    return render_template('vault.html', vault_home=str(unix_vault.home))


@bp.route('/api/vault/state')
def state():
    return jsonify(unix_vault.state())


@bp.route('/api/vault/catalog')
def catalog():
    # The picker shows at most the current listing capacity:
    # 100 base entries + 100 per expansion.
    return jsonify(unix_vault.listing())


@bp.route('/api/vault/suggest', methods=['POST'])
def suggest():
    description = str(_body().get('description') or '')[:4000]
    return jsonify(unix_vault.suggest(description))


@bp.route('/api/vault/install', methods=['POST'])
def install():
    ids = [i for i in _body().get('ids') or [] if isinstance(i, str)]
    description = str(_body().get('description') or '')[:1000]
    results = unix_vault.install_many(ids)
    session = unix_vault.session_save(ids, description) if ids else None
    context = unix_vault.session_context(ids) if ids else ''
    return jsonify({'results': results, 'session': session, 'context': context})


@bp.route('/api/vault/apps', methods=['POST'])
def apps():
    """List the companion apps the picked MCPs need; install them with winget on request."""
    body = _body()
    ids = [i for i in body.get('ids') or [] if isinstance(i, str)][:50]
    entries = [e for e in (unix_vault.entry(i) for i in ids) if e]
    needed = unix_vault.needed_apps(entries)
    results = unix_vault.install_apps(needed) if body.get('install') and needed else []
    return jsonify({'needed': needed, 'results': results})


@bp.route('/api/vault/health', methods=['POST'])
def health():
    return jsonify(unix_vault.check_all())


@bp.route('/api/vault/toggle', methods=['POST'])
def toggle():
    meta = unix_vault.toggle(str(_body().get('id') or ''))
    if not meta:
        return jsonify({'error': 'Not installed'}), 404
    return jsonify(meta)


@bp.route('/api/vault/catalog', methods=['POST'])
def catalog_add():
    data = _body()
    try:
        entry = unix_vault.add_entry(
            str(data.get('id') or ''), str(data.get('type') or ''),
            str(data.get('name') or ''), str(data.get('source') or ''),
            str(data.get('description') or ''))
    except ValueError as exc:
        return jsonify({'error': str(exc)}), 400
    return jsonify(entry)


@bp.route('/api/vault/catalog/<entry_id>', methods=['DELETE'])
def catalog_remove(entry_id):
    installed = request.args.get('installed') == '1'
    if not unix_vault.remove_entry(entry_id, installed=installed):
        return jsonify({'error': 'Not in catalog'}), 404
    return jsonify({'removed': entry_id})


@bp.route('/api/vault/expansion', methods=['POST'])
def expansion_add():
    data = _body()
    raw_rules = data.get('rules') or []
    if isinstance(raw_rules, str):
        rules = [r.strip() for r in raw_rules.replace(';', '\n').splitlines() if r.strip()]
    elif isinstance(raw_rules, list):
        rules = [str(r).strip() for r in raw_rules if str(r).strip()]
    else:
        rules = []
    try:
        capacity = max(0, int(data.get('capacity', 100)))
    except (TypeError, ValueError):
        capacity = 100
    try:
        expansions = unix_vault.add_expansion(
            str(data.get('name') or ''),
            [i for i in data.get('ids') or [] if isinstance(i, str)],
            capacity=capacity, rules=rules,
            description=str(data.get('description') or ''))
    except ValueError as exc:
        return jsonify({'error': str(exc)}), 400
    return jsonify(expansions)


@bp.route('/api/vault/expansion/<name>', methods=['DELETE'])
def expansion_remove(name):
    if not unix_vault.remove_expansion(name):
        return jsonify({'error': 'Not found'}), 404
    return jsonify({'removed': name})


@bp.route('/api/vault/expansion/<name>', methods=['PUT'])
def expansion_update(name):
    data = _body()
    rules = data.get('rules')
    if rules is not None:
        if isinstance(rules, str):
            rules = [r.strip() for r in rules.replace(';', '\n').splitlines() if r.strip()]
        elif isinstance(rules, list):
            rules = [str(r).strip() for r in rules if str(r).strip()]
        else:
            rules = []
    info = unix_vault.update_expansion(
        name, ids=data.get('ids'), capacity=data.get('capacity'), rules=rules,
        description=data.get('description'))
    if not info:
        return jsonify({'error': 'Not found'}), 404
    return jsonify(info)


@bp.route('/api/vault/import', methods=['POST'])
def import_setup():
    data = _body()
    try:
        added = unix_vault.import_text(str(data.get('text') or ''),
                                      str(data.get('filename') or 'import.txt'))
    except ValueError as exc:
        return jsonify({'error': str(exc)}), 400
    return jsonify({'added': added})


@bp.route('/api/vault/restore', methods=['POST'])
def restore():
    name = unix_vault.restore_latest()
    if not name:
        return jsonify({'error': 'No backups yet'}), 404
    return jsonify({'restored': name})


@bp.route('/api/vault/reset', methods=['POST'])
def reset():
    if str(_body().get('confirm') or '') != 'RESET':
        return jsonify({'error': 'Type RESET to confirm'}), 400
    unix_vault.reset()
    return jsonify({'reset': True})


@bp.route('/api/vault/context', methods=['POST'])
def context():
    ids = [i for i in _body().get('ids') or [] if isinstance(i, str)]
    return jsonify({'context': unix_vault.session_context(ids)})


@bp.route('/api/vault/backup', methods=['POST'])
def backup():
    return jsonify({'backup': unix_vault.backup()})
