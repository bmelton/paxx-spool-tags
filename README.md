# paxx-spool-tags

Write and read NFC spool tags with the Snapmaker U1's own RFID reader on
[Paxx extended firmware](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware),
driven by LayerLab's [Spool Tags](https://layerlab.store/pages/spool-tags) add-on for OrcaSlicer.

LayerLab's Spool Tags Writer (`spool_tags_writer.py`, `quiet_cover.py`) runs unchanged. It was
built for Bespok3d's reader patch; `paxx_ntag_hooks.py` gives Paxx's reader the same card hooks,
in memory at Klipper start, without touching Paxx's files.

**Status: proof of concept.** Tested end to end on an emulated NTAG215 (`python3 -I tests/test_paxx.py`),
not yet on a printer.

## Install (proof of concept)

Needs Paxx with **Snapmaker Components > Filament Detection = Snapmaker**, and SSH enabled.

    ./install.sh <printer-ip>        # root password: snapmaker

This turns on `/oem/.debug` persistence and adds a Klipper start hook that loads `.py` files from
`extended/klipper/extras/`. Firmware upgrades remove both; run it again afterwards.

Tags: NTAG215 or NTAG216 (NTAG213 is too small).

## Layout

- `klipper/` - what goes on the printer
- `klipper.d/50-user-extras.sh` - start hook that loads user Klipper extras
- `upstream/` - LayerLab's Spool Tags Writer 1.0.6 package as received
- `tests/` - emulated-tag test; `tests/paxx/` holds Paxx's tag parser, copied unchanged

## Credits and license

GPL-3.0. Spool Tags Writer by LayerLab, used and adapted with the author's permission. Builds on
Paxx extended firmware (@paxx12) and Snapmaker's u1-klipper, both GPL-3.0. Unofficial: not made by
LayerLab, Paxx, Bespok3d or Snapmaker.
