#!/system/bin/sh
# Cyberdeck Alpine Linux aarch64 chroot launcher
ROOT=/data/local/cyberdeck
for mp in proc sys dev dev/pts; do
    mkdir -p "$ROOT/$mp"
done
mountpoint -q "$ROOT/proc" || mount -t proc proc "$ROOT/proc"
mountpoint -q "$ROOT/sys" || mount -t sysfs sysfs "$ROOT/sys"
mountpoint -q "$ROOT/dev" || mount -o bind /dev "$ROOT/dev"
mountpoint -q "$ROOT/dev/pts" || mount -o bind /dev/pts "$ROOT/dev/pts"
mkdir -p "$ROOT/sdcard"
mountpoint -q "$ROOT/sdcard" || mount -o bind /sdcard "$ROOT/sdcard" 2>/dev/null
cp /etc/resolv.conf "$ROOT/etc/resolv.conf" 2>/dev/null || echo "nameserver 1.1.1.1" > "$ROOT/etc/resolv.conf"
exec chroot "$ROOT" /bin/bash -l
