# Huawei Y5 2019 (AMN-LX9 / MT6761) Cyberdeck & Custom Kernel

Custom kernel patches, dual-boot recovery scripts (Magisk + TWRP 11), and a native 64-bit Alpine Linux 3.21 Cyberdeck chroot setup for **Huawei Y5 2019 (`AMN-LX9`, MediaTek Helio A22 / MT6761, `kaeru` unlocked LK)**.

## Contents

- [`kernel/patches/kansas-beast.patch`](kernel/patches/kansas-beast.patch) — Fixes in-tree MediaTek connectivity build (`wmt_drv`, `wlan_drv_gen4m`, `bt`, `gps_drv`, `fmradio`) and sets ZRAM default compressor to `lz4`.
- [`kernel/build_beast.py`](kernel/build_beast.py) — Builds `4.9.117-KansasBeast+` (`deadline`, `HZ_300`, `schedutil`, `TCP BBR`).
- [`cyberdeck/`](cyberdeck/) — Builds a 64-bit Alpine Linux 3.21 `aarch64` chroot (`cyberdeck_aarch64.tar.gz`) + Magisk `zram_opt_2gb` (`1.2 GB` LZ4 ZRAM + sysctl tuning) + `enter.sh` launcher.
- [`recovery/`](recovery/) — Ports TWRP 11 (`twrp_x665b_ramdisk.img`) to `AMN-LX9` (`erecovery_ramdisk`) and patches `recovery_vendor` (`init.recovery.huawei.rc`) so TWRP does not auto-reboot after 20s.
- [`unlock/unlock_kaeru.py`](unlock/unlock_kaeru.py) — `mtkclient` script for `seccfg` unlock + `kansas-kaeru.bin` LK flash.

## Partition Map (Dual-Boot Recovery)

- `boot`: Stock `boot.img` (use stock for working RIL/IMEI) or `custom_boot_beast.img` (`4.9.117-KansasBeast+`, Wi-Fi/BBR/LZ4/Cyberdeck).
- `recovery_ramdisk`: Magisk-patched ramdisk (`Vol+` unplugged).
- `erecovery_ramdisk` + `erecovery_kernel`: TWRP 11 (`Vol+` with USB plugged in).
- Always run `fastboot erase misc` if the device keeps booting into `erecovery` or `fastboot` after flashing.

## Bare-Metal Alpine Linux + Hardware KVM

In addition to the Android/chroot Cyberdeck setup, bare-metal **Alpine Linux 3.25.0 (`aarch64`)** and **ARM64 Hardware KVM (`/dev/kvm`)** are maintained in dedicated repositories:

- **[`encipherdev/kansas-alpine-linux`](https://github.com/encipherdev/kansas-alpine-linux)** — Initramfs/boot.img build system (`build_embedded.sh`), `CONSYS_6761` Wi-Fi userspace (`wmt_loader`, `wmt_launcher`), 60 Hz framebuffer refresher (`fb_pan`), Mobile X11 GUI setup, and kernel patches (`0001`–`0009`).
- **[`encipherdev/kansas-kernel-4.9-kvm`](https://github.com/encipherdev/kansas-kernel-4.9-kvm)** — Patched `4.9.117` kernel source with `fbcon`, built-in `CONSYS_6761` Wi-Fi (`ioremap_wc` fix), `skip_initramfs` bypass, and ARM64 KVM (`VGICv3` SRE + `S1PTW` readonly memslot fixes for EDK2 UEFI / Windows 11 ARM64 / Fedora 45 Live VMs).

## Release Assets

Prebuilt binaries are attached to the GitHub Release:
- `custom_boot_beast.img` — `4.9.117-KansasBeast+` kernel image
- `twrp_x665b_ramdisk.img` — TWRP 11 for `erecovery_ramdisk`
- `recovery_vendor_twrp.img` — Patched `recovery_vendor`
- `magisk_patched_rec.img` — Magisk v31.1 patched `recovery_ramdisk`
- `cyberdeck_aarch64.tar.gz` — Prebuilt Alpine 3.21 `aarch64` Cyberdeck rootfs (108 packages)
