"""Builds the download: PurpleMonsterV5_Movement_Final.zip.      python package.py"""
import os, zipfile

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOP = "PurpleMonsterV5_Movement_Final"
CLIPS = ("BlindWalk", "FlashLaunch_LeftFoot", "FlashLaunch_RightFoot", "AggressiveSprint")
FILES = {"START_HERE_Roblox_Setup.txt": "guide/START_HERE_Roblox_Setup.txt", **{f"Animation/PurpleMonsterV5_{c}.fbx": f"PurpleMonsterV5_{c}.fbx" for c in CLIPS},
         "Scripts/PurpleMonster_LocalScript.lua": "scripts/PurpleMonster_LocalScript.lua", "Blender/PurpleMonsterV5_Movement.blend": "PurpleMonsterV5_Movement.blend",
         **{f"Preview/{n}": f"preview/{n}" for n in ("1_FromThePlayersDoor.mp4", "2_SideViews_WalkFlashSprint.mp4", "Overview.png")}}
out = os.path.join(HERE, TOP + ".zip")
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for to, frm in FILES.items():
        data = open(os.path.join(HERE, frm), "rb").read()
        if to.endswith(".txt"):
            data = data.replace(b"\n", b"\r\n")
        z.writestr(zipfile.ZipInfo(f"{TOP}/{to}", (2027, 1, 1, 12, 0, 0)), data, zipfile.ZIP_DEFLATED)
print("[package]", out, os.path.getsize(out) // 1024, "KB")
