#!/bin/sh
# Proof-of-concept install onto a Paxx U1 over SSH (option 2: needs /oem/.debug, redo after a
# firmware upgrade). Usage: ./install.sh <printer-ip>     (root password: snapmaker)
set -eu
host=root@${1:?usage: $0 <printer-ip>}
cd "$(dirname "$0")"
ssh "$host" 'mkdir -p /oem/printer_data/config/extended/klipper/extras /etc/hooks/klipper.d && touch /oem/.debug'
scp klipper/extras/*.py "$host:/oem/printer_data/config/extended/klipper/extras/"
scp klipper/spool_tags.cfg "$host:/oem/printer_data/config/extended/klipper/"
scp klipper.d/50-user-extras.sh "$host:/etc/hooks/klipper.d/"
ssh "$host" 'chown -R lava:lava /oem/printer_data/config/extended/klipper && /etc/init.d/S60klipper restart'
echo "Installed. In the console: RFID_DUMP CHANNEL=0 with a tagged spool on head 1."
