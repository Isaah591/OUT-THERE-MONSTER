"""Builds the download: GreenStalkerV17_ShutterCloseCall_Final.zip.      python package.py            (from anywhere)"""
import os, zipfile

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOP = "GreenStalkerV17_ShutterCloseCall_Final"
FILES = {
    "START_HERE_Roblox_Setup.txt": "guide/START_HERE_Roblox_Setup.txt",
    "Animation/GreenStalkerV17_ShutterA_PlayerWins.fbx": "GreenStalkerV17_ShutterA_PlayerWins.fbx",
    "Animation/GreenStalkerV17_ShutterB_MonsterWins.fbx": "GreenStalkerV17_ShutterB_MonsterWins.fbx",
    "Scripts/1_PlayShutter_Simple.lua": "scripts/1_PlayShutter_Simple.lua",
    "Scripts/2_ShutterCloseCall_LocalScript.lua": "scripts/2_ShutterCloseCall_LocalScript.lua",
    "Scripts/ShutterHeights.lua": "scripts/ShutterHeights.lua",
    "Blender/GreenStalkerV17_ShutterCloseCall.blend": "GreenStalkerV17_ShutterCloseCall.blend",
    "Preview/A_PlayerWins.mp4": "preview/A_PlayerWins.mp4",
    "Preview/B_MonsterWins.mp4": "preview/B_MonsterWins.mp4",
    "Preview/Storyboard.png": "preview/Storyboard.png"}
out = os.path.join(HERE, TOP + ".zip")
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for to, frm in FILES.items():
        data = open(os.path.join(HERE, frm), "rb").read()
        if to.endswith(".txt"):
            data = data.replace(b"\n", b"\r\n")
        z.writestr(zipfile.ZipInfo(f"{TOP}/{to}", (2026, 12, 28, 12, 0, 0)), data, zipfile.ZIP_DEFLATED)
print("[package]", out, os.path.getsize(out) // 1024, "KB")
