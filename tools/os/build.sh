#!/bin/bash
# Makes the image: build.sh WHERE. Run it as root. The slow first part is kept in WHERE/root, so take that folder away to start from nothing.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd); W=$(mkdir -p "$1" && cd "$1" && pwd); R=$W/root; V=${VERSION:-1.0}; SOVNET=${SOVNET:?the folder with the browser}; FONTS=${FONTS:?a folder with the two fonts}; MIRROR=${MIRROR:-http://archive.ubuntu.com/ubuntu}
N=$(mktemp -d "$W/work.XXXXXX"); T=$N/tree; I=$N/iso          # each go has a folder of its own
say() { echo "== $*"; }
if [ ! -e "$R/.done" ]; then say the system underneath
  [ -d "$R/usr" ] || debootstrap --variant=minbase --components=main,universe,restricted noble "$R" "$MIRROR"
  for s in noble noble-updates noble-security; do echo "deb $MIRROR $s main universe restricted"; done > "$R/etc/apt/sources.list"; echo 'APT::Install-Recommends "false";' > "$R/etc/apt/apt.conf.d/99small"; cp -L /etc/resolv.conf "$R/etc/resolv.conf"; cp /etc/apt/apt.conf.d/*proxy* "$R/etc/apt/apt.conf.d/" 2>/dev/null || true
  printf '#!/bin/sh\nexit 101\n' > "$R/usr/sbin/policy-rc.d"; chmod +x "$R/usr/sbin/policy-rc.d"; mount -t proc p "$R/proc"; trap 'umount "$R/proc" 2>/dev/null || true' EXIT
  chroot "$R" sh -ec "export DEBIAN_FRONTEND=noninteractive; apt-get update -q; apt-get dist-upgrade -y -q; apt-get install -y -q $(grep -v '^#' "$HERE/packages" | tr '\n' ' ')"; umount "$R/proc"; trap - EXIT; touch "$R/.done"
fi
K=$(ls "$R/usr/lib/modules"); say "a copy to work on, kernel $K"; cp -a "$R" "$T"; dpkg-query --admindir="$T/var/lib/dpkg" -W -f '${Package} ${Version} ${source:Package}\n' > "$N/packages.txt"

say ours
L=$T/usr/lib/sovnet-os; S=$T/etc/systemd/system; cp -r --no-preserve=ownership "$HERE/files/etc" "$T/"; mkdir -p "$L"/{art,fonts} "$T"/usr/share/{sovnet-os,fonts/sovnet} "$T/stick" "$T/opt"
cp "$HERE"/shell/{shell.py,page.py,serve.py,session} "$HERE"/sys/{disks,stick} "$L/"; cp "$HERE"/art/*.map "$L/art/"; cp "$FONTS"/*.ttf "$L/fonts/"; cp "$FONTS"/*.ttf "$T/usr/share/fonts/sovnet/"
gcc -O3 -march=x86-64 -shared -fPIC -o "$L/libstrokes.so" "$HERE/art/strokes.c" -lm; for f in dawn sweep; do gcc -Os -static -march=x86-64 -o "$L/$f" "$HERE/sys/$f.c" -lm; strip "$L/$f"; done; chmod 755 "$L"/{session,disks,stick,dawn,sweep}
python3 "$HERE/near.py" "$T/usr/share/sovnet-os/site"; cp -a "$SOVNET" "$T/opt/sovnet"; chown -R 0:0 "$T/opt/sovnet"
printf 'NAME="Sovnet OS"\nPRETTY_NAME="Sovnet OS %s"\nID=sovnet\nID_LIKE=debian\nVERSION_ID="%s"\nHOME_URL="https://invariancetech.info/sovnet/os/"\n' "$V" "$V" > "$T/usr/lib/os-release"; echo 'Sovnet OS' > "$T/etc/issue"; echo localhost > "$T/etc/hostname"; printf '127.0.0.1 localhost\n::1 localhost\n' > "$T/etc/hosts"
: > "$T/etc/machine-id"; : > "$T/etc/fstab"; ln -sfn /run/NetworkManager/resolv.conf "$T/etc/resolv.conf"; echo UTC > "$T/etc/timezone"; ln -sfn /usr/share/zoneinfo/UTC "$T/etc/localtime"; echo 'LANG=C.UTF-8' > "$T/etc/default/locale"
chroot "$T" useradd -m -u 1000 -s /bin/sh -G audio,video,render person; chroot "$T" passwd -l root >/dev/null; chmod 440 "$T/etc/sudoers.d/stick"; chmod 755 "$T/etc/nftables.conf"
mkdir -p "$T"/etc/systemd/{journald.conf.d,system.conf.d,logind.conf.d} "$S"/{sysinit,multi-user}.target.wants; printf '[Journal]\nStorage=volatile\nRuntimeMaxUse=16M\nForwardToConsole=no\n' > "$T/etc/systemd/journald.conf.d/s.conf"; printf '[Manager]\nDefaultTimeoutStopSec=5s\nShowStatus=no\nStatusUnitFormat=name\n' > "$T/etc/systemd/system.conf.d/s.conf"; printf '[Login]\nNAutoVTs=0\nReserveVT=0\nHandlePowerKey=ignore\n' > "$T/etc/systemd/logind.conf.d/s.conf"
for s in sweep; do ln -sfn ../$s.service "$S/sysinit.target.wants/$s.service"; done; for s in site desk; do ln -sfn ../$s.service "$S/multi-user.target.wants/$s.service"; done
chroot "$T" systemctl -q enable nftables NetworkManager systemd-timesyncd; chroot "$T" systemctl -q set-default multi-user.target
for u in getty@tty1.service apt-daily.timer apt-daily-upgrade.timer dpkg-db-backup.timer e2scrub_all.timer fstrim.timer NetworkManager-wait-online.service NetworkManager-dispatcher.service systemd-networkd.service systemd-networkd.socket systemd-networkd-wait-online.service systemd-pstore.service hibernate.target sleep.target suspend.target ctrl-alt-del.target; do ln -sfn /dev/null "$S/$u"; done
chroot "$T" fc-cache -f >/dev/null 2>&1 || true; chroot "$T" depmod "$K"; [ -z "${EXTRA:-}" ] || . "$EXTRA"

say the first program
P=$N/first; mkdir -p "$P"/{bin,etc,art,proc,sys,dev,run,lib/modules/$K}; cp "$T/usr/bin/busybox" "$P/bin/"; for a in sh mount umount cat echo sleep killall dd od tr sed readlink mkdir modprobe switch_root cp printf; do ln -s busybox "$P/bin/$a"; done; cp "$L/dawn" "$P/bin/"; cp "$HERE"/art/*.map "$P/art/"; cp "$HERE/sys/init" "$P/init"; chmod 755 "$P/init"
EARLY="nls_iso8859_1 vfat ehci_pci uhci_hcd ohci_pci xhci_pci_renesas usb_storage uas sr_mod isofs overlay nls_utf8"; LATER="sdhci_pci sdhci_acpi rtsx_pci_sdmmc rtsx_usb_sdmmc mmc_block ahci ata_piix virtio_pci virtio_blk virtio_scsi usbhid hid_generic"
: > "$P/etc/early"; : > "$P/etc/modules"; need() { for m in $1; do chroot "$T" modprobe -S "$K" --show-depends $m 2>/dev/null | awk '$1=="insmod"{print $2}'; done | awk '!s[$0]++' || true; }
for g in early:"$EARLY" modules:"$LATER"; do for f in $(need "${g#*:}"); do o="$P/lib/modules/$K/$(basename "${f%.zst}")"; [ -e "$o" ] || zstd -q -d "$T$f" -o "$o"; basename "${f%.ko.zst}" >> "$P/etc/${g%%:*}"; done; done; depmod -b "$P" "$K" 2>/dev/null
(cd "$P" && find . | cpio -o -H newc -R 0:0 --quiet | zstd -q -19 -T0) > "$N/start"
# newer microcode for the processor goes in front, where the kernel looks for it
U=$N/ucode; F=$T/usr/lib/firmware; mkdir -p "$U/kernel/x86/microcode"; each() { for f in "$@"; do case $f in *.zst) zstd -q -d -c "$f";; *.bin|*/??-??-??) cat "$f";; esac; done; }; each "$F"/amd-ucode/*.bin* > "$U/kernel/x86/microcode/AuthenticAMD.bin"; each "$F"/intel-ucode/* > "$U/kernel/x86/microcode/GenuineIntel.bin"; (cd "$U" && find . | cpio -o -H newc -R 0:0 --quiet) > "$N/early.cpio"

say squeezing
ID=$(head -c 9 /dev/urandom | od -An -tx1 | tr -d ' \n'); mkdir -p "$I/sovnet" "$I/boot/grub/fonts" "$I/EFI/boot"; mksquashfs "$T" "$I/sovnet/root.sfs" -comp zstd -Xcompression-level "${LEVEL:-19}" -b 1M -noappend -no-progress -quiet -no-xattrs -wildcards -ef "$HERE/leave-out"; echo "$ID" > "$I/sovnet/id"; cp "$R/boot/vmlinuz-$K" "$I/sovnet/kernel"; cat "$N/early.cpio" "$N/start" > "$I/sovnet/start"

say the menu
mkdir -p "$I/.disk"; echo "Sovnet OS $V" > "$I/.disk/info"      # the signed loader looks for this file to know which disk it came from
python3 "$HERE/art/menu.py" "$I/boot/grub/menu.png"; for z in 22 44; do grub-mkfont -s $z -o "$I/boot/grub/fonts/o$z.pf2" "$FONTS/InvarianceOrbit.ttf"; done; grub-mkfont -s 20 -o "$I/boot/grub/fonts/t20.pf2" "$FONTS/InvarianceText.ttf"; sed "s/@ID@/$ID/g" "$HERE/files/grub.cfg" > "$I/boot/grub/grub.cfg"; cp "$HERE/files/theme.txt" "$I/boot/grub/"; cp "$HERE/files/readme.txt" "$I/READ ME.txt"; cp "$N/packages.txt" "$I/sovnet/"
cp /usr/lib/shim/shimx64.efi.signed.latest "$I/EFI/boot/bootx64.efi"; cp /usr/lib/shim/mmx64.efi "$I/EFI/boot/mmx64.efi"; cp /usr/lib/grub/x86_64-efi-signed/gcdx64.efi.signed "$I/EFI/boot/grubx64.efi"; cp -r /usr/lib/grub/i386-pc "$I/boot/grub/"
grub-mkimage -O i386-pc-eltorito -o "$I/boot/grub/bios.img" -p /boot/grub biosdisk iso9660
E=$N/efi.img; mkfs.vfat -C -n SOVNET-EFI "$E" 6144 >/dev/null; mmd -i "$E" ::EFI ::EFI/boot; mcopy -i "$E" "$I"/EFI/boot/* ::EFI/boot/; printf 'search --no-floppy --set=root --file /sovnet/%s\nset prefix=($root)/boot/grub\nconfigfile $prefix/grub.cfg\n' id > "$N/find.cfg"; mmd -i "$E" ::boot ::boot/grub; mcopy -i "$E" "$N/find.cfg" ::boot/grub/grub.cfg
xorriso -as mkisofs -quiet -V SOVNET_OS -o "$W/Sovnet-OS.iso" -J -joliet-long -r --grub2-mbr /usr/lib/grub/i386-pc/boot_hybrid.img --protective-msdos-label -partition_cyl_align off -partition_offset 16 -append_partition 2 0xef "$E" -appended_part_as_gpt -c /boot/boot.cat -b /boot/grub/bios.img -no-emul-boot -boot-load-size 4 -boot-info-table --grub2-boot-info -eltorito-alt-boot -e '--interval:appended_partition_2:::' -no-emul-boot "$I"
cd "$W"; sha256sum Sovnet-OS.iso > Sovnet-OS.sha256; ls -la Sovnet-OS.iso; say "done. The working copy is in $N and can go."
