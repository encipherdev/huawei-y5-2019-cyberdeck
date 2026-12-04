import os, shutil, subprocess, sys

os.chdir("/root/kansas-kernel")

cfg_cmds = [
    "./scripts/config",
    "--set-str", "LOCALVERSION", "-KansasBeast",
    "-d", "DEFAULT_CFQ",
    "-e", "DEFAULT_DEADLINE",
    "-d", "HZ_250",
    "-e", "HZ_300",
    "-e", "CPU_FREQ_GOV_SCHEDUTIL",
    "-d", "CPU_FREQ_DEFAULT_GOV_INTERACTIVE",
    "-e", "CPU_FREQ_DEFAULT_GOV_SCHEDUTIL",
    "-e", "TCP_CONG_ADVANCED",
    "-e", "TCP_CONG_BBR",
    "-e", "DEFAULT_BBR",
    "-d", "DEFAULT_CUBIC",
]
subprocess.check_call(cfg_cmds)

env_make = [
    "make",
    "ARCH=arm64",
    "CROSS_COMPILE=/root/aarch64-linux-android-4.9/bin/aarch64-linux-android-",
]
subprocess.check_call(env_make + ["olddefconfig"])
ret = subprocess.call(env_make + ["-j12", "Image.gz-dtb"])
if ret == 0:
    shutil.copy(
        "arch/arm64/boot/Image.gz-dtb",
        "/mnt/c/Users/geyming/mtkclient/custom_kernel/Image_beast.gz-dtb",
    )
    print("[OK] Copied Image_beast.gz-dtb")
sys.exit(ret)
