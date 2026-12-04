import os, struct, hashlib, shutil, subprocess

shutil.copy(
    "/mnt/c/Users/geyming/mtkclient/custom_kernel/recovery_vendor.img",
    "/mnt/c/Users/geyming/mtkclient/backup/recovery_vendor.img",
)

os.chdir("/root/twrp_port/rv")
p = "vendor/etc/init/init.recovery.huawei.rc"
lines = open(p).readlines()
out_lines = []
for line in lines:
    if line.strip() in ("critical", "start oeminfo_nvm"):
        out_lines.append("# " + line)
    else:
        out_lines.append(line)
open(p, "w").writelines(out_lines)

subprocess.check_call("find . -mindepth 1 | sed 's|^\\./||' | cpio -o -H newc --quiet | gzip -9 > ../rv_patched.cpio.gz", shell=True)
ram = open("../rv_patched.cpio.gz", "rb").read()
rsize = len(ram)

hdr = bytearray(open("/mnt/c/Users/geyming/mtkclient/backup/recovery_vendor.img", "rb").read(2048))
struct.pack_into("<I", hdr, 8, 0)
struct.pack_into("<I", hdr, 16, rsize)
h = hashlib.sha1()
h.update(struct.pack("<I", 0))
h.update(ram)
h.update(struct.pack("<I", rsize))
h.update(struct.pack("<I", 0))
hdr[576:596] = h.digest()
hdr[596:608] = b"\x00" * 12

pad = (2048 - (rsize % 2048)) % 2048
out_rv = "/mnt/c/Users/geyming/mtkclient/custom_kernel/recovery_vendor_twrp.img"
open(out_rv, "wb").write(bytes(hdr) + ram + b"\x00" * pad)
print("Packed recovery_vendor_twrp.img, size:", os.path.getsize(out_rv))
