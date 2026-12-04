import os, shutil, subprocess

os.makedirs("/root/cyberdeck_build/rootfs", exist_ok=True)
os.chdir("/root/cyberdeck_build")
rootfs = "/root/cyberdeck_build/rootfs"
subprocess.check_call(["tar", "-xzf", "/root/pmos_build/alpine.tar.gz", "-C", rootfs])
os.makedirs(f"{rootfs}/usr/bin", exist_ok=True)
shutil.copy("/usr/bin/qemu-aarch64", f"{rootfs}/usr/bin/qemu-aarch64")
shutil.copy("/etc/resolv.conf", f"{rootfs}/etc/resolv.conf")

setup = """#!/bin/sh
set -e
apk update
apk add --no-cache \\
    bash zsh tmux htop btop fastfetch nano vim git curl wget \\
    python3 py3-pip nmap tcpdump net-tools iproute2 iputils \\
    openssh rsync ncdu jq tree

echo "huawei-cyberdeck" > /etc/hostname
cat << 'EOF' > /root/.bashrc
export PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
export TERM=xterm-256color
alias ll='ls -la --color=auto'
clear
fastfetch
echo ""
echo "  [ HUAWEI Y5 2019 // KANSAS-BEAST V2 CYBERDECK ]"
echo "  Tools: btop | htop | tmux | nmap | python3 | git | vim"
echo ""
EOF
"""
open(f"{rootfs}/tmp/setup.sh", "w").write(setup)
os.chmod(f"{rootfs}/tmp/setup.sh", 0o755)
for m in ["proc", "sys", "dev"]:
    os.makedirs(f"{rootfs}/{m}", exist_ok=True)
    subprocess.call(["mount", "--bind", f"/{m}", f"{rootfs}/{m}"])
try:
    subprocess.check_call(["chroot", rootfs, "/usr/bin/qemu-aarch64", "/bin/sh", "/tmp/setup.sh"])
finally:
    for m in ["dev", "sys", "proc"]:
        subprocess.call(["umount", "-l", f"{rootfs}/{m}"])
os.remove(f"{rootfs}/tmp/setup.sh")
os.remove(f"{rootfs}/usr/bin/qemu-aarch64")

out_tar = "/mnt/c/Users/geyming/mtkclient/custom_kernel/cyberdeck_aarch64.tar.gz"
subprocess.check_call(["tar", "-czf", out_tar, "-C", rootfs, "."])
print("[OK] Built cyberdeck_aarch64.tar.gz:", os.path.getsize(out_tar))
