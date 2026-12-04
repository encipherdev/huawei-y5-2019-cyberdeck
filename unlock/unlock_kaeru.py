#!/usr/bin/env python3
import os
import sys
import mtk_api
from mtkclient.Library.Partitions.gpt import GptSettings

if os.path.exists(".state"):
    os.remove(".state")

mtk = mtk_api.init(preloader=None, loader=None)
mtk.config.gpt_settings = GptSettings(0, 0, 0)
mtk, da_handler = mtk_api.connect(mtk=mtk, directory=".")
if mtk is None:
    print("FAILED TO CONNECT")
    sys.exit(1)

print(">>> Step 1: Unlocking seccfg...")
v = mtk.daloader.seccfg("unlock", critical=False)
print("seccfg result:", v)
if not v[0]:
    print("seccfg unlock failed, aborting lk flash!")
    sys.exit(1)

print(">>> Step 2: Flashing kansas-kaeru.bin to lk...")
da_handler.da_write("user", ["kansas-kaeru.bin"], ["lk"])
print(">>> DONE! Unplug cable, reconnect battery, and boot!")
