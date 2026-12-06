#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
from pathlib import Path
root = Path(__file__).resolve().parents[1]
files = [('plugin/config.cfg', 'plugin/config.cfg'),
         ('plugin/plugins/feather_spoolman.py', 'plugin/plugins/feather_spoolman.py'),
         ('service/sync.py', 'sync/sync.py'),
         ('service/sync.sh', 'sync/sync.sh'),
         ('service/S95spoolman-sync', 'init')]
chunks = []
for i, (src, dest) in enumerate(files):
    tag = 'FEATHER_SPOOLMAN_PAYLOAD_%d' % i
    data = (root / src).read_text()
    assert tag not in data
    chunks.append('cat > "$STAGE/%s" <<\'%s\'\n%s\n%s' % (dest, tag, data.rstrip('\n'), tag))
script = (root / 'tools/installer.template').read_text().replace('@@PAYLOAD@@', '\n'.join(chunks))
out = root / 'install.sh'
out.write_text(script)
out.chmod(0o755)
