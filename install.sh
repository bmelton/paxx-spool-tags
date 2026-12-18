#!/bin/sh
# Proof-of-concept install onto a Paxx U1 over SSH (option 2: needs /oem/.debug, redo after a
# firmware upgrade). Usage: ./install.sh <printer-ip>     (root password: snapmaker)
set -eu
host=root@${1:?usage: $0 <printer-ip>}
cd "$(dirname "$0")"
ext=/oem/printer_data/config/extended
# restarting Klipper ends a print
state=$(curl -s --max-time 5 "http://$1:7125/printer/objects/query?print_stats" | grep -o '"state": *"[a-z]*"' || true)
case "$state" in *printing*|*paused*) echo "Printer is $state - not installing mid-print." >&2; exit 1;; esac
ssh "$host" "mkdir -p $ext/klipper/extras $ext/moonraker /etc/hooks/klipper.d /etc/hooks/moonraker.d && touch /oem/.debug"

# Spool Tags Writer on Paxx's reader
scp klipper/extras/*.py "$host:$ext/klipper/extras/"
scp klipper/spool_tags.cfg "$host:$ext/klipper/"
scp klipper.d/50-user-extras.sh "$host:/etc/hooks/klipper.d/"

# Quick test patch: spoollink reads the card_uids Spool Tags writes to Spoolman. Patched from the
# printer's own copy, so it matches the Paxx version installed.
tmp=$(mktemp -d)
scp "$host:/home/lava/moonraker/moonraker/components/spoollink.py" "$tmp/spoollink.py"
python3 -I moonraker/patch_spoollink.py "$tmp/spoollink.py"
scp "$tmp/spoollink.py" "$host:$ext/moonraker/spoollink.patched.py"
scp moonraker.d/50-spoollink-card-uids.sh "$host:/etc/hooks/moonraker.d/"
rm -rf "$tmp"

ssh "$host" "chown -R lava:lava $ext/klipper $ext/moonraker && /etc/init.d/S61moonraker restart && /etc/init.d/S60klipper restart"
echo "Installed. In the console: RFID_DUMP CHANNEL=0 with a tagged spool on head 1."
