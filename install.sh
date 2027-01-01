#!/bin/sh
# Install onto a Paxx U1 over SSH. Needs /oem/.debug, which this turns on. Redo after a firmware
# upgrade. Usage: ./install.sh <printer-ip>     (root password: snapmaker)
# FORCE=1 skips the "is it printing?" check, e.g. when Klipper won't start.
set -eu
printer=${1:?usage: $0 <printer-ip>}
host=root@$printer
cd "$(dirname "$0")"
ext=/oem/printer_data/config/extended

# Restarting Klipper ends a print, so only carry on when the printer says it isn't printing.
if [ "${FORCE:-}" != 1 ]; then
    state=$(curl -s --max-time 5 "http://$printer:7125/printer/objects/query?print_stats" |
        sed -n 's/.*"state": *"\([a-z]*\)".*/\1/p')
    case "$state" in
        standby|complete|cancelled|error) ;;
        "") echo "Couldn't read the printer's state from $printer - not installing. FORCE=1 skips this check." >&2; exit 1;;
        *) echo "Printer is $state - not installing mid-print." >&2; exit 1;;
    esac
fi

# spoollink reads the card_uids Spool Tags writes to Spoolman. Patched from the printer's own copy,
# so it matches the Paxx version installed, and first, so a failed patch leaves the printer alone.
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
scp "$host:/home/lava/moonraker/moonraker/components/spoollink.py" "$tmp/spoollink.py"
python3 -I moonraker/patch_spoollink.py "$tmp/spoollink.py"

ssh "$host" "mkdir -p $ext/klipper/extras $ext/moonraker /etc/hooks/klipper.d /etc/hooks/moonraker.d && touch /oem/.debug"
scp klipper/extras/*.py "$host:$ext/klipper/extras/"
scp klipper/spool_tags.cfg "$host:$ext/klipper/"
scp klipper.d/50-user-extras.sh "$host:/etc/hooks/klipper.d/"
scp "$tmp/spoollink.py" "$host:$ext/moonraker/spoollink.patched.py"
scp moonraker.d/50-spoollink-card-uids.sh "$host:/etc/hooks/moonraker.d/"

ssh "$host" "chown -R lava:lava $ext/klipper $ext/moonraker && /etc/init.d/S61moonraker restart && /etc/init.d/S60klipper restart"
echo "Installed. In the console: RFID_DUMP CHANNEL=0 with a tagged spool on head 1."
