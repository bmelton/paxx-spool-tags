# Load user Klipper extras: link /oem/printer_data/config/extended/klipper/extras/*.py into
# klippy/extras before Klipper starts. Sourced by /etc/init.d/S60klipper (Paxx service hooks).
# printer_data survives reboots and upgrades; klippy/extras doesn't, so this relinks every start.
case "$1" in start|restart)
    for src in /oem/printer_data/config/extended/klipper/extras/*.py; do
        [ -f "$src" ] || continue
        dst=/home/lava/klipper/klippy/extras/$(basename "$src")
        # never shadow a firmware module
        [ -e "$dst" ] && [ ! -L "$dst" ] && { echo "user-extras: $dst is firmware, skipped" >&2; continue; }
        ln -sfn "$src" "$dst"
    done
    # drop links to extras that were removed
    for dst in /home/lava/klipper/klippy/extras/*.py; do
        [ -L "$dst" ] && [ ! -e "$dst" ] && rm -f "$dst"
    done
    ;;
esac
