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

The same steps work on Windows 10 and 11, Mac and Linux. There's nothing to install on your computer:
it only needs `ssh`, which comes with all three. The installer runs on the printer.

1. Get the printer ready:
   - It runs Paxx, with **Filament Detection** set to **Snapmaker** at
     `http://<printer-ip>/firmware-config/`, under **Snapmaker Components**.
   - SSH is on: **Settings > Maintenance > Root Access** on the printer's screen.
   - Nothing is printing. The install restarts Klipper.
2. Open a terminal (PowerShell on Windows) and run this, with your printer's IP address in place of
   `<printer-ip>`:

       ssh root@<printer-ip> "curl -fsSL https://github.com/bmelton/paxx-spool-tags/releases/latest/download/paxx-spool-tags.tar.gz | tar xzf - -C /tmp && sh /tmp/paxx-spool-tags/install.sh"

   The first time you connect, it asks whether to continue: type `yes`. Then it asks for the printer's
   root password, which is `snapmaker` unless you changed it. Nothing shows as you type it.

It's done when it prints `Installed.` It stops without changing anything if the printer is printing,
or if it can't tell.

**Firmware upgrades remove the install.** Run the same command again afterwards.

If the printer has no internet access, download
[paxx-spool-tags.tar.gz](https://github.com/bmelton/paxx-spool-tags/releases/latest/download/paxx-spool-tags.tar.gz)
on your computer and, from that folder, copy it over and install it:

    scp paxx-spool-tags.tar.gz root@<printer-ip>:/tmp/
    ssh root@<printer-ip> "tar xzf /tmp/paxx-spool-tags.tar.gz -C /tmp && sh /tmp/paxx-spool-tags/install.sh"

From a clone of this repo on a Mac or Linux, `./install.sh <printer-ip>` does it all in one step.
If Klipper won't start, `FORCE=1` in front of `sh` or `./install.sh` skips the printing check.

If `ssh` says `REMOTE HOST IDENTIFICATION HAS CHANGED`, the printer was reset or its IP address now
belongs to something else. If you're sure it's your printer, run `ssh-keygen -R <printer-ip>` and try
again.

The installer turns on `/oem/.debug` persistence and adds two start hooks: one loads `.py` files from
`extended/klipper/extras/` into Klipper, the other mounts a patched `spoollink.py` so Paxx finds
spools by the tag IDs Spool Tags saves in Spoolman.

Tags: NTAG215 or NTAG216 (NTAG213 is too small).

## Layout

- `install.sh` - the installer; runs on the printer
- `klipper/` - Klipper modules and config; `klipper/extras/SOURCE.txt` says where LayerLab's came from
- `klipper.d/50-user-extras.sh` - start hook that loads user Klipper extras
- `moonraker/patch_spoollink.py` - the spoollink patch; `moonraker.d/` holds the hook that mounts it
- `tests/` - the tests; `tests/paxx/` holds Paxx's tag parser and spoollink, copied unchanged

## Credits and license

GPL-3.0. Spool Tags Writer by LayerLab, used and adapted with the author's permission. Builds on
Paxx extended firmware (@paxx12) and Snapmaker's u1-klipper, both GPL-3.0. Unofficial: not made by
LayerLab, Paxx, Bespok3d or Snapmaker.
