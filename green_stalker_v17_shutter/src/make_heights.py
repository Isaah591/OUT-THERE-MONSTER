"""Writes scripts/ShutterHeights.lua: the shutter's height on every frame of both approved endings.   python make_heights.py"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import blocking as B, scene as C
LAST = 178
E = {e: [round(max(B.edge(k / 2, e), C.CLOSED), 3) for k in range(LAST + 1)] for e in ("safe", "fail")}
same = max(k for k in range(LAST + 1) if E["safe"][:k + 1] == E["fail"][:k + 1])
SPLIT = int(2 * B.SPLIT)
assert same >= SPLIT
sec = lambda f: f"{2 * f / 60:.3f}"


def rows(v):
    return "\n".join("\t" + " ".join(f"{x:g}," for x in v[i:i + 12]) for i in range(0, len(v), 12))


open(os.path.join(HERE, "../scripts/ShutterHeights.lua"), "w").write(f'''--[[
	ShutterHeights  (ModuleScript in ReplicatedStorage)

	How high the bottom edge of the shutter is above the floor, in studs, at every moment of the two
	Green Stalker shutter animations. The monster's hands were animated against exactly these heights, so
	the shutter has to follow them, or his palm and the shutter come apart.

		local Heights = require(game.ReplicatedStorage.ShutterHeights)
		local studs = Heights.at(playerWins, track.TimePosition)      -- playerWins: true or false

	All times are seconds from the start of the animation, which is the moment the shutter begins to fall.
]]

local Heights = {{}}

Heights.OPEN = {C.OPENING:g} -- studs: fully open
Heights.CLOSED = {C.CLOSED:g} -- studs: shut

-- Moments, for sounds and effects
Heights.HIT = {sec(B.CATCH)} -- both endings: his hand stops the shutter
Heights.DECIDE = {(SPLIT - 4) / 60:.3f} -- both endings are the same until just after this: the winner has to be known now
Heights.SLIP = {sec(B.SLIP)} -- player wins: his hand slips off
Heights.SHUT = {sec(B.SHUT)} -- player wins: the shutter slams shut
Heights.GRIP = {sec(B.GRIP)} -- monster wins: the second hand grips, and the throw starts
Heights.THROWN = {sec(B.RELEASE)} -- monster wins: the shutter leaves his hands
Heights.OPENED = {sec(B.OPEN)} -- monster wins: the shutter slams into the top
Heights.LENGTH = {LAST / 60:.3f} -- the end of both animations

local PER_SECOND = 60

-- The part both endings share
local shared = {{
{rows(E["safe"][:same + 1])}
}}

-- The rest, if the player wins
local playerWinsRest = {{
{rows(E["safe"][same + 1:])}
}}

-- The rest, if the monster wins
local monsterWinsRest = {{
{rows(E["fail"][same + 1:])}
}}

local function join(rest)
	local all = table.clone(shared)
	for _, height in ipairs(rest) do
		table.insert(all, height)
	end
	return all
end
local byPlayerWins = {{ [true] = join(playerWinsRest), [false] = join(monsterWinsRest) }}

function Heights.at(playerWins, seconds)
	local list = byPlayerWins[playerWins == true]
	local place = math.clamp(seconds * PER_SECOND, 0, #list - 1)
	local before = math.floor(place)
	local a = list[before + 1]
	local b = list[before + 2] or a
	return a + (b - a) * (place - before)
end

return Heights
''')
print("[make_heights] same up to frame", same, "split", SPLIT, {e: (len(v), max(v), min(v)) for e, v in E.items()})
