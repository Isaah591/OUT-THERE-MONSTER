# Purple Monster V5 R4: comparing the colour tests in your own game

Three files, each is R4 with other colours. The shape, teeth, head, hands, size and surface relief are the same as in the file you already imported. Your R4 stays as it is.

| Name | File | What is different |
|---|---|---|
| **A** | the R4 you already have | nothing |
| **C** | `PurpleMonsterV5_R4_Test_C.fbx` | darker: about a third less light than D |
| **D** | `PurpleMonsterV5_R4_Test_D.fbx` | as light and as muted as it looked in the pictures you approved |
| **E** | `PurpleMonsterV5_R4_Test_E.fbx` | like D, with a little more red in the violet, so that blue moonlight does not turn it navy |

(B was a test on my side only. It is explained in the pictures.)

## Step 1: prepare

1. Work in a **copy** of your game: **File > Save to File As**, with a new name.
2. Your R4 must stand in it, in a typical spot in the forest. It marks the place for all tests. Turn it so that you can stand in front of it.
3. Unzip the download. Studio cannot read files that are still inside a ZIP.

## Step 2: import the three tests

**File > Import**, once for each file, with the same settings as R4:

| Setting | Set to |
|---|---|
| Add to Workspace | **on** |
| Anchored | **on** |
| Rig Type | **No Rig** (may not be shown) |
| World Forward / World Up | **Front** / **Top** |
| Scale Unit | **Stud** |
| Merge Meshes | **off** |

Leave the names of the models as they are. It does not matter where they land.

## Step 3: put in the comparison kit

Right-click **ReplicatedStorage** in the Explorer, choose **Insert from File**, and pick `PurpleMonsterV5_Colour.rbxmx`.

The kit only moves the four monsters. It never touches your lighting, effects, lamps, materials or textures.

## Step 4: compare on the same spot

Paste one line at a time into the Command Bar and press Enter. Do not move the camera in between.

```lua
require(game.ReplicatedStorage.PurpleMonsterV5_Colour).show("A")
```

```lua
require(game.ReplicatedStorage.PurpleMonsterV5_Colour).show("C")
```

```lua
require(game.ReplicatedStorage.PurpleMonsterV5_Colour).show("D")
```

```lua
require(game.ReplicatedStorage.PurpleMonsterV5_Colour).show("E")
```

The others are put away in **ServerStorage** meanwhile. To see all four side by side:

```lua
require(game.ReplicatedStorage.PurpleMonsterV5_Colour).lineup()
```

To put the tests away and have only R4 again:

```lua
require(game.ReplicatedStorage.PurpleMonsterV5_Colour).done()
```

Look at each one three ways: by moonlight, by torchlight from a distance, and by torchlight close up.

**If scripts change your lighting while the game runs** (a day and night cycle, for example), press **Play** first. Then switch Studio from the client to the **server** view before you use `show` or `lineup`, and back to the client to look.

## Step 5: read your lighting

```lua
require(game.ReplicatedStorage.PurpleMonsterV5_Colour).report()
```

This changes nothing. It lists your Lighting settings, effects and lamps, and the material settings of the monster, and says what stands out. If scripts change your lighting, run it while the game is playing, in the **client** view.

## What to send back

- the text of the report, from the **Output** window
- one screenshot each of A, C, D and E from the same spot
- which one you like best, or what is still too dark or too light
