# Green Stalker V17 final - backup record

## The backup point

**Commit `c0ac34f`** on branch `claude/stoic-cori-ek3skf` ("V17 final: V17 C (L4 + L1) rigged for Roblox with a
20-bone skeleton") is the rigged V17 C as approved. It holds the model, export, textures, renders, docs and
scripts.

The Studio work that followed added files only:
- `studio/`;
- `docs/STUDIO_VERIFICATION.md` and this file;
- `src/gs17f_studio.py`;
- `analysis/studio_reference.json`;
- `backup/`.

It also added notes to `README.md` and `docs/ROBLOX_IMPORT.md`. **Nothing in `model/`, `export/`, `textures/` or
`renders/` has changed since `c0ac34f`.** The geometry, the skeleton, the skin weights and the FBX files are as
they were then.

## The files that make the model

| File | Bytes | md5 | sha256 |
|---|---:|---|---|
| `export/GreenStalkerV17.fbx` | 31,479,084 | `9eb17f2ac30f3d3488091f45b35c220b` | `67641aada54c622439782ba9a75e05d7ecc28c884bc7fe5546bec335e9218c52` |
| `export/animations/GreenStalkerV17_PoseTest.fbx` | 1,752,492 | `7c2e5282f5399c5e3595c7ebbcd44f29` | `6c6a9f08a37360f57399ba16d923571124dd9fc634879d8fc7a1aa7516e2da92` |
| `export/animations/GreenStalkerV17_JawOpen.fbx` | 32,620 | `9d7857a505d1d51875b0523b5d6d5f90` | `e7cd4215fe044b7d9982d92f965a41e2c838b69d6f47bc8b52c0e7457cea14b7` |
| `export/animations/GreenStalkerV17_HeadTrack.fbx` | 48,572 | `26a54708c8adf9e85738465605e1f7a1` | `99d2b12c25a0d72c25229f4a716c46530765b23cdfc93284633a94c45b5781d4` |
| `export/animations/GreenStalkerV17_Idle.fbx` | 357,724 | `5e799829ea35396c64d2c8f059964a15` | `000f8733140d13b8b67696d75e7b28d5247bfead0044fa82d287ccca02e54927` |
| `model/green_stalker_v17_final_game.blend` | 4,428,029 | `3b71324efd1ed44f2998af73f8fc3082` | `38cec7a1835881eb8d488e50eba4eb9a5516efcc522a7ecaf87c8b7f72edd301` |
| `model/green_stalker_v17_final_highdetail.blend` | 85,297,275 | `ed27a05f677a4573a0862bf9a189d575` | `a26da9f593a35f63d9c35f9d652fe1266b1c6a79055e75fda63863e5b4d260e2` |

The high-detail model's md5 is the same as V17 C's (L4 + L1) own model.

`backup/v17_final_c0ac34f.md5` lists all 43 files of `model/`, `export/`, `textures/` (the 28 maps) and `renders/`.
To check them, from `green_stalker_v17_final/`:

```bash
md5sum -c backup/v17_final_c0ac34f.md5
```

## The previous versions

`backup/previous_versions.md5` lists the 290 files of `green_stalker_v10/`, `green_stalker_v16/` and
`green_stalker_v17/`. They were checksummed before the final model was begun, and they all still match. Git shows
no change in any other earlier version folder either. To check them, from the repository root:

```bash
md5sum -c green_stalker_v17_final/backup/previous_versions.md5
```

## Restoring

Every earlier state is in git. To put back any file as it was at the backup point, from the repository root:

```bash
git checkout c0ac34f -- green_stalker_v17_final/export/GreenStalkerV17.fbx
```

The same works for a folder, for example `green_stalker_v17_final/model`. `git log -- <path>` lists every commit
that touched a file.
