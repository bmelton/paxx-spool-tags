# paxx-spool-tags

Write and read NFC spool tags with the Snapmaker U1's own RFID reader on
[Paxx extended firmware](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware),
driven by LayerLab's [Spool Tags](https://layerlab.store/pages/spool-tags) add-on for OrcaSlicer.

LayerLab's Spool Tags Writer 1.0.7 and Quiet Cover run unchanged. The writer was built for
Bespok3d's reader patch; `paxx_ntag_hooks.py` gives Paxx's reader the same card hooks, in memory at
Klipper start, without touching Paxx's files.

**Status: working.** Writes real tags on a U1 running Paxx, from the console and from the Spool Tags
add-on. Run the tests, which use an emulated NTAG215, before changing anything:

    python3 -I tests/test_paxx.py
    python3 -I tests/test_spoollink_patch.py

## Install

Needs Paxx with **Snapmaker Components > Filament Detection = Snapmaker**, and SSH enabled.

    ./install.sh <printer-ip>        # root password: snapmaker

On Windows, follow [WINDOWS.md](WINDOWS.md) instead.

This restarts Klipper and Moonraker, so it stops if the printer is printing or can't be asked
(`FORCE=1 ./install.sh <printer-ip>` skips that check).

It turns on `/oem/.debug` persistence and adds two start hooks: one loads `.py` files from
`extended/klipper/extras/` into Klipper, the other mounts a patched `spoollink.py` so Paxx finds
spools by the tag IDs Spool Tags saves in Spoolman. Firmware upgrades remove these; run it again
afterwards.

Tags: NTAG215 or NTAG216 (NTAG213 is too small).

## Layout

- `klipper/` - Klipper modules and config; `klipper/extras/SOURCE.txt` says where LayerLab's came from
- `klipper.d/50-user-extras.sh` - start hook that loads user Klipper extras
- `moonraker/patch_spoollink.py` - the spoollink patch; `moonraker.d/` holds the hook that mounts it
- `tests/` - the tests; `tests/paxx/` holds Paxx's tag parser and spoollink, copied unchanged

## Credits and license

GPL-3.0. Spool Tags Writer by LayerLab, used and adapted with the author's permission. Builds on
Paxx extended firmware (@paxx12) and Snapmaker's u1-klipper, both GPL-3.0. Unofficial: not made by
LayerLab, Paxx, Bespok3d or Snapmaker.
