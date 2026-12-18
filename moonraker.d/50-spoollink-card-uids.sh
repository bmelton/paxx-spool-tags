# Quick test: mount the patched spoollink.py (reads Spool Tags' card_uids too) over Paxx's own before
# Moonraker starts. Sourced by /etc/init.d/S61moonraker. Remove this file to go back to stock.
case "$1" in start|restart)
    src=/oem/printer_data/config/extended/moonraker/spoollink.patched.py
    dst=/home/lava/moonraker/moonraker/components/spoollink.py
    if [ -f "$src" ] && ! awk -v t="$dst" '$2 == t { f = 1 } END { exit !f }' /proc/mounts; then
        mount -o ro --bind "$src" "$dst"
    fi
    ;;
esac
