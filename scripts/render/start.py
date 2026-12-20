"""Start Odoo on Render using an already prepared database, never log credentials."""
import configparser
import os
import re
import tempfile
from urllib.parse import unquote, urlsplit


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
os.execvp('odoo', ['odoo', '-c', path])
