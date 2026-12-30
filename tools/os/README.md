# Sovnet OS

A small system that starts from a USB stick, runs in memory and forgets everything. `sudo FONTS=… SOVNET=… ./build.sh /somewhere/with/10GB` makes the image from nothing on Ubuntu 24.04 or a relative of it.

- `art/` cuts the pictures into strokes, one for each megabyte of memory. The same C draws them before there's a desk, on the desk, and as it goes dark.
- `sys/init` is the first program to run. `sys/dawn.c` draws while it starts. `sys/sweep.c` wipes the memory and switches off, at the end or when the stick is pulled out. `sys/disks` locks the computer's own disks against writing. `sys/stick` opens a second stick for keeping things.
- `shell/` is the desk, in Python and Qt. `files/` is laid over the system as it stands. `leave-out` lists what isn't packed. `near.py` gathers the pages that work without a connection, and only takes texts that anybody may copy.

`SOVNET` is the folder that `Sovnet-Linux.tar.xz` unpacks to. `FONTS` is a folder with `InvarianceOrbit.ttf` and `InvarianceText.ttf`.

The programs underneath are Ubuntu's, unchanged, under their own licences, which are kept on the stick in `/usr/share/doc`. The list of packages and versions is written next to the image, and each one's source is at archive.ubuntu.com. This isn't Ubuntu, and Canonical has nothing to do with it.
