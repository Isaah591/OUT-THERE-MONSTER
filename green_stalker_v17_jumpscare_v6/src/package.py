"""Builds the download: GreenStalkerV17_Jumpscare_Final.zip. The approved FBX and .blend go in byte for byte.

    python package.py            (from anywhere)
"""
import os, zipfile

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAME, TOP = "GreenStalkerV17_JumpscareV6", "GreenStalkerV17_Jumpscare_Final"
FILES = {
    "START_HERE_Roblox_Setup.txt": "guide/START_HERE_Roblox_Setup.txt",
    f"Animation/{NAME}.fbx": f"{NAME}.fbx",
    "Scripts/1_PlayJumpscare_Simple.lua": "scripts/1_PlayJumpscare_Simple.lua",
    "Scripts/2_FullJumpscare_LocalScript.lua": "scripts/2_FullJumpscare_LocalScript.lua",
    "Scripts/JumpscareCameraShake.lua": "scripts/JumpscareCameraShake.lua",
    f"Blender/{NAME}.blend": f"{NAME}.blend",
    "Preview/JumpscareV6_player_view.mp4": "preview/JumpscareV6_player_view.mp4",
    "Preview/JumpscareV6_side_view.mp4": "preview/JumpscareV6_side_view.mp4",
    "Preview/JumpscareV6_every_frame.png": "preview/JumpscareV6_every_frame.png"}
out = os.path.join(HERE, TOP + ".zip")
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for to, frm in FILES.items():
        data = open(os.path.join(HERE, frm), "rb").read()
        if to.endswith(".txt"):
            data = data.replace(b"\n", b"\r\n")
        z.writestr(zipfile.ZipInfo(f"{TOP}/{to}", (2026, 12, 24, 12, 0, 0)), data, zipfile.ZIP_DEFLATED)
print("[package]", out, os.path.getsize(out) // 1024, "KB")
