import os, struct, hashlib, subprocess

os.chdir("/root/twrp_port/x665b/ramdisk")

# 1. Clean prop.default (remove FBE/metadata props, keep persist.adb.nonblocking_ffs=1)
lines = open("prop.default").readlines()
out = []
for line in lines:
    if any(line.startswith(k) for k in [
        "ro.crypto.", "ro.boot.dynamic_partitions=", "persist.sys.usb.config="
    ]):
        continue
    out.append(line)
out += [
    "ro.boot.dynamic_partitions=false\n",
    "ro.crypto.state=unencrypted\n",
    "persist.sys.usb.config=adb\n",
    "sys.usb.configfs=1\n",
    "sys.usb.controller=musb-hdrc\n",
    "sys.usb.ffs.aio_compat=1\n",
]
open("prop.default", "w").writelines(out)

# 2. Clean init.recovery.mt6761.rc
init_mt6761 = """on early-init
    write /sys/module/musb_hdrc/parameters/kernel_init_done 1
    setprop sys.usb.configfs 1
    setprop sys.usb.controller musb-hdrc
    setprop vendor.usb.controller musb-hdrc
    setprop sys.usb.ffs.aio_compat 1

on init
    setprop ro.crypto.state unencrypted
    start health-hal-2-1

on fs
    write /sys/class/udc/musb-hdrc/device/cmode 2

on post-fs
    symlink /dev/block/mmcblk0boot0 /dev/block/by-name/preloader_a
    symlink /dev/block/mmcblk0boot1 /dev/block/by-name/preloader_b
"""
open("init.recovery.mt6761.rc", "w").write(init_mt6761)

# 3. Write AMN-LX9 fstab
fstab = """# TWRP 11 fstab for Huawei Y5 2019 (AMN-LX9 / kansas)

/system            ext4  /dev/block/platform/bootdevice/by-name/system            flags=display="System";backup=1;wipeingui
/system_image      emmc  /dev/block/platform/bootdevice/by-name/system            flags=display="System Image";backup=1;flashimg=1
/vendor            ext4  /dev/block/platform/bootdevice/by-name/vendor            flags=display="Vendor";backup=1
/vendor_image      emmc  /dev/block/platform/bootdevice/by-name/vendor            flags=display="Vendor Image";backup=1;flashimg=1
/product           ext4  /dev/block/platform/bootdevice/by-name/product           flags=display="Product";backup=1
/odm               ext4  /dev/block/platform/bootdevice/by-name/odm               flags=display="ODM";backup=1
/data              f2fs  /dev/block/platform/bootdevice/by-name/userdata          flags=display="Data"
/cache             ext4  /dev/block/platform/bootdevice/by-name/cache             flags=display="Cache";backup=1;wipeingui;wipeduringfactoryreset
/boot              emmc  /dev/block/platform/bootdevice/by-name/boot              flags=display="Boot";backup=1;flashimg=1
/dtbo              emmc  /dev/block/platform/bootdevice/by-name/dtbo              flags=display="Dtbo";backup=1;flashimg=1
/recovery_ramdisk  emmc  /dev/block/platform/bootdevice/by-name/recovery_ramdisk  flags=display="Recovery Ramdisk";backup=1;flashimg=1
/erecovery_ramdisk emmc  /dev/block/platform/bootdevice/by-name/erecovery_ramdisk flags=display="eRecovery Ramdisk";backup=1;flashimg=1
/erecovery_kernel  emmc  /dev/block/platform/bootdevice/by-name/erecovery_kernel  flags=display="eRecovery Kernel";backup=1;flashimg=1
/vbmeta            emmc  /dev/block/platform/bootdevice/by-name/vbmeta            flags=display="vbmeta";backup=1;flashimg=1
/misc              emmc  /dev/block/platform/bootdevice/by-name/misc              flags=display="Misc";backup=1
/persist           ext4  /dev/block/platform/bootdevice/by-name/persist           flags=display="Persist";backup=1
/nvram             emmc  /dev/block/platform/bootdevice/by-name/nvram             flags=display="NVRAM";backup=1
/nvdata            ext4  /dev/block/platform/bootdevice/by-name/nvdata            flags=display="NVData";backup=1
/nvcfg             ext4  /dev/block/platform/bootdevice/by-name/nvcfg             flags=display="NVCfg";backup=1
/protect_f         ext4  /dev/block/platform/bootdevice/by-name/protect1          flags=display="Protect_f";backup=1
/protect_s         ext4  /dev/block/platform/bootdevice/by-name/protect2          flags=display="Protect_s";backup=1
/oeminfo           emmc  /dev/block/platform/bootdevice/by-name/oeminfo           flags=display="OEMInfo";backup=1
/proinfo           emmc  /dev/block/platform/bootdevice/by-name/proinfo           flags=display="Proinfo";backup=1
/lk                emmc  /dev/block/platform/bootdevice/by-name/lk                flags=display="Bootloader (lk)";backup=1;flashimg=1
/seccfg            emmc  /dev/block/platform/bootdevice/by-name/seccfg            flags=display="SecCfg";backup=1

/external_sd       auto  /dev/block/mmcblk1p1 /dev/block/mmcblk1                  flags=display="MicroSD";storage;wipeingui;removable
/usbotg            auto  /dev/block/sda1      /dev/block/sda                      flags=display="USB-OTG";storage;wipeingui;removable
"""
open("system/etc/recovery.fstab", "w").write(fstab)
if os.path.exists("system/etc/twrp.fstab"):
    open("system/etc/twrp.fstab", "w").write(fstab)
if os.path.exists("system/etc/twrp.flags"):
    open("system/etc/twrp.flags", "w").write(fstab)

# 4. Repack cpio + gzip
subprocess.check_call("find . | cpio -o -H newc --quiet | gzip -9 > ../twrp_x665b_amn.cpio.gz", shell=True)
ram = open("../twrp_x665b_amn.cpio.gz", "rb").read()
rsize = len(ram)

rec_hdr = bytearray(open("/mnt/c/Users/geyming/mtkclient/magisk_patched_rec.img", "rb").read(2048))
struct.pack_into("<I", rec_hdr, 8, 0)
struct.pack_into("<I", rec_hdr, 16, rsize)
h = hashlib.sha1()
h.update(struct.pack("<I", 0))
h.update(ram)
h.update(struct.pack("<I", rsize))
h.update(struct.pack("<I", 0))
rec_hdr[576:596] = h.digest()
rec_hdr[596:608] = b"\x00" * 12

pad = (2048 - (rsize % 2048)) % 2048
out_ram = "/mnt/c/Users/geyming/mtkclient/custom_kernel/twrp_x665b_ramdisk.img"
open(out_ram, "wb").write(bytes(rec_hdr) + ram + b"\x00" * pad)
print("Repacked TWRP 11 X665B port, size:", os.path.getsize(out_ram))
