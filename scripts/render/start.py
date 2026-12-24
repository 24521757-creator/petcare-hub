"""Start Odoo on Render using an already prepared database, never log credentials."""
import configparser
import os
import re
import subprocess
import tempfile
from urllib.parse import unquote, urlsplit

import psycopg2


database_url = os.environ['DATABASE_URL']
url = urlsplit(database_url)
if url.scheme not in ('postgres', 'postgresql') or not all((url.hostname, url.username, url.path.strip('/'))):
    raise ValueError('DATABASE_URL is not a PostgreSQL connection URL')
dbname = unquote(url.path.lstrip('/'))
if not re.fullmatch(r'[A-Za-z0-9_]+', dbname):
    raise ValueError('Unexpected database name')
master_password = os.environ['ODOO_MASTER_PASSWORD']
if len(master_password) < 24:
    raise ValueError('ODOO_MASTER_PASSWORD must be at least 24 characters')

config = configparser.ConfigParser(interpolation=None)
config['options'] = {
    'admin_passwd': master_password,
    'addons_path': '/mnt/extra-addons',
    'data_dir': '/var/lib/odoo',
    'db_host': url.hostname,
    'db_port': str(url.port or 5432),
    'db_user': unquote(url.username),
    'db_password': unquote(url.password or ''),
    'db_name': dbname,
    'dbfilter': '^' + re.escape(dbname) + '$',
    'list_db': 'False',
    'proxy_mode': 'True',
    'http_interface': '0.0.0.0',
    'http_port': os.environ.get('PORT', '10000'),
    'workers': '0',
    'max_cron_threads': '0',
}
fd, path = tempfile.mkstemp(prefix='petcare-odoo-', suffix='.conf')
os.fchmod(fd, 0o600)
with os.fdopen(fd, 'w', encoding='utf-8') as stream:
    config.write(stream)

# Apply the reviewed UC-06 demo change once, before accepting traffic.  The
# original price script checks the expected rules and stops on custom data.
marker = 'petcare.render.uc06_prices_20261220'
shared_addons = ('petcare_ghn_staging', 'petcare_stock_count')
view_versions = {
    'petcare_profile_ai_bridge': (19, 0, 1, 1, 1),
    'petcare_pet_profile': (19, 0, 1, 0, 1),
    'petcare_grooming': (19, 0, 1, 0, 3),
}
with psycopg2.connect(host=url.hostname, port=url.port or 5432,
                      user=unquote(url.username), password=unquote(url.password or ''),
                      dbname=dbname) as conn:
    with conn.cursor() as cur:
        cur.execute('SELECT value FROM ir_config_parameter WHERE key = %s', (marker,))
        completed = cur.fetchone()
        cur.execute(
            'SELECT name FROM ir_module_module WHERE name IN %s AND state = %s',
            (shared_addons, 'installed'),
        )
        installed_addons = {name for name, in cur.fetchall()}
        cur.execute(
            'SELECT name, latest_version FROM ir_module_module WHERE name IN %s AND state IN %s',
            (tuple(view_versions), ('installed', 'to upgrade')),
        )
        installed_view_versions = cur.fetchall()
if not completed:
    if dbname != 'petcare_hub':
        raise RuntimeError('UC-06 migration is only enabled for petcare_hub')
    subprocess.run(['odoo', '-c', path, '-d', dbname,
                    '-u', 'petcare_foundation,petcare_grooming',
                    '--stop-after-init', '--no-http'], check=True)
    with open('/opt/petcare/upgrade_grooming_prices.py', encoding='utf-8') as source:
        migration = source.read()
    migration += "\nenv['ir.config_parameter'].sudo().set_param(%r, 'done')\nenv.cr.commit()\n" % marker
    subprocess.run(['odoo', 'shell', '-c', path, '-d', dbname, '--no-http'],
                   input=migration, text=True, check=True)
missing_addons = [name for name in shared_addons if name not in installed_addons]
if missing_addons and dbname == 'petcare_hub':
    subprocess.run([
        'odoo', '-c', path, '-d', dbname,
        '-i', ','.join(missing_addons), '--stop-after-init', '--no-http',
    ], check=True)
# Reload changed QWeb views in the existing database before accepting traffic.
outdated_addons = [
    name for name, version in installed_view_versions
    if tuple(int(part) for part in (version or '0').split('.')) < view_versions[name]
    and (completed or name != 'petcare_grooming')
]
if outdated_addons:
    subprocess.run([
        'odoo', '-c', path, '-d', dbname,
        '-u', ','.join(outdated_addons), '--stop-after-init', '--no-http',
    ], check=True)
os.execvp('odoo', ['odoo', '-c', path])
