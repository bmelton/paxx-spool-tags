# Installing from Windows

`install.sh` needs a Linux shell. On Windows, run it in WSL, Microsoft's Linux for Windows.

> **Not tested on Windows yet.** The same installer works from a Mac. If you try this, please
> [open an issue](https://github.com/bmelton/paxx-spool-tags/issues) and say how it went, good or bad.

You need Windows 11, or Windows 10 version 2004 or later, on the same network as the printer.

## 1. Get the printer ready

- Install [Paxx extended firmware](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware).
- In a browser, open `http://<printer-ip>/firmware-config/` and set
  **Snapmaker Components > Filament Detection** to **Snapmaker**. If the page won't open, turn on
  **Settings > Maintenance > Advanced Mode** on the printer and restart it.
- Turn on SSH: **Settings > Maintenance > Root Access** on the printer.
- Write down the printer's IP address, such as `192.168.1.50`. Use the IP, not a name: names that
  work in Windows may not work in WSL.
- Make sure nothing is printing. The install restarts Klipper.

## 2. Install WSL (once)

Right-click **PowerShell**, choose **Run as administrator**, and run:

    wsl --install

Restart Windows, then open **Ubuntu** from the Start menu. The first time, it asks you to make up a
username and password. These are for Ubuntu only, not for Windows or the printer.

If `wsl --install` only prints help text, run `wsl --install -d Ubuntu`.

## 3. Run the installer

Type these in the **Ubuntu** window, not in PowerShell:

    sudo apt update
    sudo apt install -y git curl openssh-client python3
    cd ~
    git clone https://github.com/bmelton/paxx-spool-tags.git
    cd paxx-spool-tags
    ./install.sh 192.168.1.50

Put your printer's IP in the last line.

- `sudo` asks for the Ubuntu password you just made up.
- The first time it connects to the printer, it asks whether to continue. Type `yes`.
- It then asks for the **printer's** root password, which is `snapmaker` unless you changed it. It
  asks 8 times, once per step. Nothing shows as you type; that's normal.

It's done when it prints `Installed.` If it stops before that, it didn't finish: fix the problem and
run it again.

## After a firmware upgrade

Firmware upgrades remove the install. To put it back, open Ubuntu and run:

    cd ~/paxx-spool-tags
    git pull
    ./install.sh 192.168.1.50

## If something goes wrong

- **`Couldn't read the printer's state`**: check the IP and that the printer is on. If you use a VPN,
  turn it off and try again.
- **`Printer is printing` (or `paused`)**: wait for the print to finish, or cancel it.
- **`Connection refused`**: SSH is off. See step 1.
- **`REMOTE HOST IDENTIFICATION HAS CHANGED`**: this can happen if the printer was reset or its IP
  now belongs to a different device. If you're sure the IP is your printer's, run
  `ssh-keygen -R 192.168.1.50` with that IP, then run the installer again.
- **`bad interpreter` or `$'\r'` errors**: the files have Windows line endings. Clone them again
  inside Ubuntu, as in step 3, rather than using a copy made in Windows.
