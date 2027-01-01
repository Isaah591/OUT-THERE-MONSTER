--[[
	ShutterHeights  (ModuleScript in ReplicatedStorage)

	How high the bottom edge of the shutter is above the floor, in studs, at every moment of the two
	Green Stalker shutter animations. The monster's hands were animated against exactly these heights, so
	the shutter has to follow them, or his palm and the shutter come apart.

		local Heights = require(game.ReplicatedStorage.ShutterHeights)
		local studs = Heights.at(playerWins, track.TimePosition)      -- playerWins: true or false

	All times are seconds from the start of the animation, which is the moment the shutter begins to fall.
]]

local Heights = {}

Heights.OPEN = 8.1 -- studs: fully open
Heights.CLOSED = 0.1 -- studs: shut

-- Moments, for sounds and effects
Heights.HIT = 0.517 -- both endings: his hand stops the shutter
Heights.DECIDE = 1.600 -- both endings are the same until just after this: the winner has to be known now
Heights.SLIP = 2.117 -- player wins: his hand slips off
Heights.SHUT = 2.317 -- player wins: the shutter slams shut
Heights.GRIP = 2.167 -- monster wins: the second hand grips, and the throw starts
Heights.THROWN = 2.400 -- monster wins: the shutter leaves his hands
Heights.OPENED = 2.467 -- monster wins: the shutter slams into the top
Heights.LENGTH = 2.967 -- the end of both animations

local PER_SECOND = 60

-- The part both endings share
local shared = {
	8.1, 8.099, 8.096, 8.091, 8.084, 8.075, 8.064, 8.051, 8.037, 8.02, 8.002, 7.982,
	7.96, 7.921, 7.854, 7.762, 7.651, 7.525, 7.39, 7.227, 7.019, 6.772, 6.493, 6.187,
	5.86, 5.48, 5.025, 4.52, 3.942, 3.293, 2.64, 2, 1.931, 1.902, 1.885, 1.873,
	1.87, 1.871, 1.873, 1.877, 1.88, 1.884, 1.888, 1.893, 1.898, 1.904, 1.911, 1.918,
	1.927, 1.937, 1.949, 1.962, 1.976, 1.99, 2.004, 2.019, 2.036, 2.054, 2.073, 2.091,
	2.108, 2.123, 2.134, 2.144, 2.152, 2.16, 2.167, 2.174, 2.182, 2.192, 2.202, 2.214,
	2.225, 2.238, 2.251, 2.265, 2.28, 2.297, 2.317, 2.338, 2.36, 2.381, 2.4, 2.417,
	2.431, 2.442, 2.453, 2.463, 2.473, 2.483, 2.495, 2.508, 2.523, 2.539, 2.555, 2.573,
	2.591, 2.61, 2.631, 2.654, 2.678, 2.702, 2.726, 2.748, 2.767, 2.782,
}

-- The rest, if the player wins
local playerWinsRest = {
	2.795, 2.807, 2.819, 2.831, 2.846, 2.863, 2.881, 2.9, 2.92, 2.939, 2.957, 2.976,
	2.995, 3.014, 3.032, 3.05, 3.067, 3.082, 3.098, 3.112, 3.127, 3.14, 3.118, 3.053,
	2.944, 2.791, 2.595, 2.355, 2.072, 1.744, 1.374, 0.959, 0.502, 0.1, 0.1, 0.1,
	0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1,
	0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1,
	0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1,
	0.1,
}

-- The rest, if the monster wins
local monsterWinsRest = {
	2.796, 2.808, 2.82, 2.832, 2.846, 2.86, 2.874, 2.889, 2.904, 2.92, 2.937, 2.955,
	2.974, 2.994, 3.015, 3.035, 3.055, 3.074, 3.092, 3.111, 3.129, 3.147, 3.165, 3.183,
	3.2, 3.22, 3.275, 3.363, 3.481, 3.63, 3.808, 4.014, 4.25, 4.513, 4.804, 5.122,
	5.468, 5.84, 6.24, 6.665, 7.117, 7.596, 8.1, 8.1, 8.1, 8.1, 8.1, 8.1,
	8.1, 8.1, 8.1, 8.1, 8.1, 8.1, 8.1, 8.1, 8.1, 8.1, 8.1, 8.1,
	8.1, 8.1, 8.1, 8.1, 8.1, 8.1, 8.1, 8.1, 8.1, 8.1, 8.1, 8.1,
	8.1,
}

local function join(rest)
	local all = table.clone(shared)
	for _, height in ipairs(rest) do
		table.insert(all, height)
	end
	return all
end
local byPlayerWins = { [true] = join(playerWinsRest), [false] = join(monsterWinsRest) }

function Heights.at(playerWins, seconds)
	local list = byPlayerWins[playerWins == true]
	local place = math.clamp(seconds * PER_SECOND, 0, #list - 1)
	local before = math.floor(place)
	local a = list[before + 1]
	local b = list[before + 2] or a
	return a + (b - a) * (place - before)
end

return Heights
