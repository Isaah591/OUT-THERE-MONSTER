"""Builds the download: GreenStalkerV17_StalkWalk_Final.zip. The animation FBX goes in byte for byte.

    python package.py            (from anywhere; reads and writes green_stalker_v17_walk/)

Also strips the V17 test clips from the walk's own .blend, so that it holds StalkWalk only.
"""
import os, zipfile
import bpy

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAME, CLIP = "GreenStalkerV17_StalkWalk", "StalkWalk"
TOP = NAME + "_Final"
blend = os.path.join(HERE, NAME + ".blend")
bpy.ops.wm.open_mainfile(filepath=blend)
extra = [a for a in bpy.data.actions if a.name != CLIP]
if extra:
    for a in extra:
        bpy.data.actions.remove(a)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True)
FILES = {
    "START_HERE_Import_Guide.txt": "guide/START_HERE_Import_Guide.txt",
    f"Animation/{NAME}.fbx": f"{NAME}.fbx",
    "Scripts/WalkToTarget_Example.lua": "guide/WalkToTarget_Example.lua",
    "Scripts/StalkWalk_Module.lua": "StalkWalk.luau",
    f"Blender/{NAME}.blend": f"{NAME}.blend",
    "Preview/StalkWalk_preview.mp4": "preview/StalkWalk_preview.mp4"}
out = os.path.join(HERE, TOP + ".zip")
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for to, frm in FILES.items():
        data = open(os.path.join(HERE, frm), "rb").read()
        if to.endswith(".txt"):
            data = data.replace(b"\n", b"\r\n")
        z.writestr(zipfile.ZipInfo(f"{TOP}/{to}", (2026, 12, 23, 12, 0, 0)), data, zipfile.ZIP_DEFLATED)
print("[package]", out, os.path.getsize(out) // 1024, "KB")
