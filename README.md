# Feather Spoolman

Native [Spoolman](https://github.com/Donkie/Spoolman) integration for the [Forge-X](https://github.com/DrA1ex/ff5m) Feather touchscreen, with single-extruder filament synchronization for [OrcaSlicer](https://github.com/SoftFever/OrcaSlicer).

- Select spools on the touchscreen with color, material and remaining weight.
- Change spools from the native filament menu, including while paused.
- Synchronize the active spool with OrcaSlicer via Moonraker `lane_data`.
- No additional Python dependencies or permanent Python process.

Tested on Flashforge Adventurer 5M with Forge-X 1.4.2 (`73fb4d6b`). Other revisions and printer models are unverified.

![Feather Spoolman selector](docs/spool-selector.png)

## Installation

Enable Spoolman in `mod_data/user.moonraker.conf` and restart Moonraker while idle:

```ini
[spoolman]
server: http://SPOOLMAN_HOST:7912
sync_rate: 30
```

With the printer idle, back up your configuration and upload `install.sh`:

```sh
scp -O install.sh root@PRINTER_IP:/tmp/
ssh root@PRINTER_IP
```

Run from the printer's host SSH shell:

```sh
/usr/sbin/chroot /data/.mod/.forge-x /bin/sh -s -- install < /tmp/install.sh
```

Reboot the idle printer. Open **Spoolman** in Feather, select a spool and verify it in Fluidd. OrcaSlicer should detect a single filament slot within approximately 10–15 seconds.

## Maintenance

Use the same installer command with `status`, `rollback` or `uninstall` instead of `install` (re-upload the script if needed). Reboot after rollback or removal. Removal preserves Moonraker's Spoolman configuration and existing lane data.

For developers:

```sh
python3 -m unittest discover -s tests -v
python3 tools/build-installer.py
```

## Notes

The plugin uses private Feather interfaces, so firmware updates may require adaptation or reinstalling the service. The worker is intended for single-extruder printers without another `lane_data/lane1` publisher. If Spoolman is offline, Orca may show stale spool information. Do not start a print from another client while changing spools. The separate M600 popup is not integrated.

Independent community project. Thanks to DrA1ex and the Forge-X, Klipper, Moonraker, Spoolman and OrcaSlicer developers.

License: [GPL-3.0-or-later](LICENSE). The filament page layouts adapt Forge-X's native UI implementation.
