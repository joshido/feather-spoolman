# SPDX-License-Identifier: GPL-3.0-or-later
"""One reconciliation of Moonraker's active Spoolman spool to Orca lane_data."""
import json
import re
import sys
import urllib.error
import urllib.request

BASE = 'http://127.0.0.1:7125'
SPOOL = '/server/spoolman/spool_id'
DB = '/server/database/item'
KEY = DB + '?namespace=lane_data&key=lane1'


def api(path, data=None, method=None):
    body = None if data is None else json.dumps(data).encode('utf-8')
    req = urllib.request.Request(BASE + path, data=body, method=method,
                                 headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=5) as response:
        return json.load(response)['result']


def lane_for(sid, spool):
    f = spool['filament']
    material = str(f.get('material') or '').strip().upper()
    material = {'PLA+': 'PLA', 'PLA PLUS': 'PLA', 'PLA PRO': 'PLA',
                'PETG+': 'PETG'}.get(material, material)
    color = str(f.get('color_hex') or '').lstrip('#')
    return {'lane': '0', 'material': material,
            'color': '#' + color.upper() if re.fullmatch('[0-9a-fA-F]{6}', color) else '',
            'spool_id': sid, 'name': f.get('name') or '',
            'vendor': (f.get('vendor') or {}).get('name') or ''}


def sync():
    sid = api(SPOOL)['spool_id']
    lane = None
    if sid is not None:
        spool = api('/server/spoolman/proxy', {'request_method': 'GET',
                                               'path': '/v1/spool/%s' % sid})
        lane = lane_for(sid, spool)
    try:
        current = api(KEY)['value']
        exists = True
    except urllib.error.HTTPError as exc:
        if exc.code != 404:
            raise
        current, exists = None, False
    # Do not publish a spool that changed during the metadata request.
    if api(SPOOL)['spool_id'] != sid:
        raise RuntimeError('Active spool changed during synchronization; retry')
    if lane is None:
        if exists:
            api(KEY, method='DELETE')
            print('Cleared virtual lane')
    elif current != lane:
        api(DB, {'namespace': 'lane_data', 'key': 'lane1', 'value': lane})
        print(json.dumps(lane))


if __name__ == '__main__':
    try:
        sync()
    except Exception as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(1)
