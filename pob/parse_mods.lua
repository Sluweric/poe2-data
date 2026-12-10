-- Parse stat lines with Path of Building's ModParser (the rules PoB uses for its damage math).
-- Input: a file with one stat line per line (ranges already resolved to one number).
-- Output: one JSON object per input line: {"i": n, "mods": [{name, type, value or inner, flags, keyword_flags, tags}],
-- "extra": text PoB could not read}. inner = the wrapped mod (MinionModifier and similar).
-- Used by scripts/pob_modparse.py; see docs/data-model.md.
local args = { ... }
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

local function plain(v, depth)
	if depth > 3 then return nil end
	local t = type(v)
	if t == "table" then
		local o = {}
		for k, x in pairs(v) do
			if type(k) == "string" or type(k) == "number" then o[k] = plain(x, depth + 1) end
		end
		return o
	elseif t == "function" or t == "userdata" then
		return nil
	end
	return v
end

local function describe(m)
	local tags = {}
	for _, tag in ipairs(m) do tags[#tags + 1] = plain(tag, 0) end
	local d = { name = m.name, type = m.type, flags = names(ModFlag, m.flags),
		keyword_flags = names(KeywordFlag, m.keywordFlags), tags = tags }
	if type(m.value) == "table" and type(m.value.mod) == "table" then
		d.inner = describe(m.value.mod)  -- e.g. MinionModifier: the mod minions get
	else
		d.value = plain(m.value, 0)
	end
	return d
end

local i = 0
for line in io.lines(args[1]) do
	i = i + 1
	local ok, modList, extra = pcall(modLib.parseMod, line)
	local out = { i = i, mods = {} }
	if ok and modList then
		for _, m in ipairs(modList) do out.mods[#out.mods + 1] = describe(m) end
	end
	if not ok then out.error = tostring(modList) end
	if extra then out.extra = extra end
	io.write("@@", dkjson.encode(out), "\n")
end
