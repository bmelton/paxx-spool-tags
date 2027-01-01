#!/bin/sh
# Installs Spool Tags on a Snapmaker U1 running Paxx. Redo after a firmware upgrade.
#   On the printer:            sh install.sh
#   From a Mac or Linux clone: ./install.sh <printer-ip>   copies this folder over and runs it there
# FORCE=1 skips the "is it printing?" check, e.g. when Klipper won't start.
set -eu
cd "$(dirname "$0")"

if [ $# -gt 0 ]; then
    COPYFILE_DISABLE=1 tar czf - install.sh klipper klipper.d moonraker moonraker.d |
        ssh "root@$1" "d=\$(mktemp -d) && tar xzf - -C \$d && FORCE=${FORCE:+1} sh \$d/install.sh; r=\$?; rm -rf \"\$d\"; exit \$r"
    exit
fi

spoollink=/home/lava/moonraker/moonraker/components/spoollink.py
ext=/oem/printer_data/config/extended
if [ ! -f "$spoollink" ]; then
    echo "This isn't a U1 running Paxx extended firmware (no $spoollink) - not installing." >&2
    echo "To install from a computer: $0 <printer-ip>" >&2
    exit 1
fi

# Restarting Klipper ends a print, so only carry on when the printer says it isn't printing.
if [ "${FORCE:-}" != 1 ]; then
    state=$(python3 -I -c '
import json, urllib.request
url = "http://127.0.0.1:7125/printer/objects/query?print_stats"
print(json.load(urllib.request.urlopen(url, timeout=5))["result"]["status"]["print_stats"]["state"])
' 2>/dev/null) || state=
    case "$state" in
        standby|complete|cancelled|error) ;;
        "") echo "Couldn't read the printer's state - not installing. FORCE=1 skips this check." >&2; exit 1;;
        *) echo "Printer is $state - not installing mid-print." >&2; exit 1;;
    esac
fi

# spoollink reads the card_uids Spool Tags writes to Spoolman. Patched from the printer's own copy,
# so it matches the Paxx version installed, and first, so a failed patch leaves the printer alone.
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp "$spoollink" "$tmp/spoollink.py"
python3 -I moonraker/patch_spoollink.py "$tmp/spoollink.py"

mkdir -p "$ext/klipper/extras" "$ext/moonraker" /etc/hooks/klipper.d /etc/hooks/moonraker.d
touch /oem/.debug       # keeps the hooks in /etc across reboots
cp klipper/extras/*.py "$ext/klipper/extras/"
cp klipper/spool_tags.cfg "$ext/klipper/"
cp "$tmp/spoollink.py" "$ext/moonraker/spoollink.patched.py"
cp klipper.d/50-user-extras.sh /etc/hooks/klipper.d/
cp moonraker.d/50-spoollink-card-uids.sh /etc/hooks/moonraker.d/
chown -R lava:lava "$ext/klipper" "$ext/moonraker"

/etc/init.d/S61moonraker restart
/etc/init.d/S60klipper restart
echo "Installed. In the console: RFID_DUMP CHANNEL=0 with a tagged spool on head 1."
