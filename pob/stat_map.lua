-- Print how Path of Building turns gem and support stat ids into its own modifiers (the stat maps PoB's
-- damage math uses): the global map (Data/SkillStatMap.lua) and every skill's own statMap.
-- Output: one JSON object per stat: {"stat", "skill" (null for the global map), "mods": [{name, type, flags,
-- keyword_flags, tags}]}. Used by scripts/pob_modparse.py; see docs/data-model.md.
dofile("HeadlessWrapper.lua")
local dkjson = require "dkjson"

local function names(tbl, v)
	local out = {}
	if type(v) ~= "number" or v == 0 then return out end
	for k, f in pairs(tbl) do
		if type(f) == "number" and f ~= 0 and AND64(v, f) == f then out[#out + 1] = k end
	end
	table.sort(out)
	return out
end

local function tagList(m)
	local tags = {}
	for _, tag in ipairs(m) do
		if type(tag) == "table" then
			local t = {}
			for k, v in pairs(tag) do
				if type(v) ~= "table" and type(v) ~= "function" then t[k] = v end
			end
			tags[#tags + 1] = t
		end
	end
	return tags
end

local function modsOf(map)
	local out = {}
	local function describe(m)
		local d = { name = m.name, type = m.type, flags = names(ModFlag, m.flags),
			keyword_flags = names(KeywordFlag, m.keywordFlags), tags = tagList(m) }
		if type(m.value) == "table" and type(m.value.mod) == "table" then
			d.inner = describe(m.value.mod)
		elseif type(m.value) == "table" then
			d.value = m.value.key
		else
			d.value = m.value
		end
		return d
	end
	local function add(m)
		if type(m) == "table" and m.name then out[#out + 1] = describe(m) end
	end
	for _, m in ipairs(map) do
		if m.name then add(m) else for _, x in ipairs(m) do add(x) end end
	end
	return out
end

for stat, map in pairs(data.skillStatMap) do
	if type(map) == "table" then
		io.write("@@", dkjson.encode({ stat = stat, mods = modsOf(map) }), "\n")
	end
end
for skillId, ge in pairs(data.skills) do
	for _, part in pairs(tableConcat({ ge }, ge.statSets or {})) do
		for stat, map in pairs(rawget(part, "statMap") or {}) do
			if type(stat) == "string" and stat:sub(1, 1) ~= "_" and type(map) == "table" then
				io.write("@@", dkjson.encode({ stat = stat, skill = skillId, mods = modsOf(map) }), "\n")
			end
		end
	end
end
