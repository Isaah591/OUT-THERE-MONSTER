"""python package.py      builds the download PurpleMonsterV5_ShutterCloseCall_V2.zip"""
import os, zipfile
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOP = "PurpleMonsterV5_ShutterCloseCall_V2"
FILES = {
    "START_HERE_Roblox_Setup.txt": "guide/START_HERE_Roblox_Setup.txt",
    "Animation/PurpleMonsterV5_ShutterA_PlayerWins.fbx": "PurpleMonsterV5_ShutterA_PlayerWins.fbx",
    "Animation/PurpleMonsterV5_ShutterB_MonsterWins.fbx": "PurpleMonsterV5_ShutterB_MonsterWins.fbx",
    "Scripts/1_PlayPurpleShutter_Simple.lua": "scripts/1_PlayPurpleShutter_Simple.lua",
    "Scripts/2_PurpleShutterCloseCall_LocalScript.lua": "scripts/2_PurpleShutterCloseCall_LocalScript.lua",
    "Scripts/ShutterHeights.lua": "scripts/ShutterHeights.lua",
    "Blender/PurpleMonsterV5_ShutterCloseCall.blend": "PurpleMonsterV5_ShutterCloseCall.blend",
    "Preview/A_PlayerWins.mp4": "preview/A_PlayerWins.mp4",
    "Preview/B_MonsterWins.mp4": "preview/B_MonsterWins.mp4",
    "Preview/Storyboard.png": "preview/Storyboard.png"}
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
