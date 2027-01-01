"""python package.py      builds the download PurpleMonsterV5_Jumpscare_V2_Final.zip"""
import os, zipfile
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOP = "PurpleMonsterV5_Jumpscare_V2_Final"
FILES = {
    "START_HERE_Roblox_Setup.txt": "guide/START_HERE_Roblox_Setup.txt",
    "Animation/PurpleMonsterV5_Jumpscare_V2.fbx": "PurpleMonsterV5_Jumpscare_V2.fbx",
    "Scripts/PurpleJumpscare_LocalScript.lua": "scripts/PurpleJumpscare_LocalScript.lua",
    "Blender/PurpleMonsterV5_Jumpscare_V2.blend": "PurpleMonsterV5_Jumpscare_V2.blend",
    "Preview/1_PlayersView.mp4": "preview/1_PlayersView.mp4",
    "Preview/2_SideView.mp4": "preview/2_SideView.mp4",
    "Preview/3_FrameByFrame.png": "preview/3_FrameByFrame.png"}
out = os.path.join(HERE, TOP + ".zip")
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for to, frm in FILES.items():
        data = open(os.path.join(HERE, frm), "rb").read()
        if to.endswith(".txt"):
            data = data.replace(b"\n", b"\r\n")
        z.writestr(zipfile.ZipInfo(f"{TOP}/{to}", (2027, 1, 1, 12, 0, 0)), data, zipfile.ZIP_DEFLATED)
with zipfile.ZipFile(out) as z:
    assert z.testzip() is None
    for to, frm in FILES.items():
        assert z.read(f"{TOP}/{to}").replace(b"\r\n", b"\n") == open(os.path.join(HERE, frm), "rb").read().replace(b"\r\n", b"\n"), to
print("[package]", out, os.path.getsize(out) // 1024, "KB,", len(FILES), "files, all identical to the originals")
