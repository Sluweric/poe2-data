-- Load a PoB build (XML file path) and print its main calculated stats as JSON.
-- Optional extra args: node ids to add ("+123") or remove ("-123") before calculating, to test changes.
-- Use scripts/pob.py, which turns a PoB share code into XML and calls this.
local args = { ... }
dofile("HeadlessWrapper.lua")
local dkjson = require "dkjson"
local f = assert(io.open(args[1], "rb")); local xml = f:read("*a"); f:close()
loadBuildFromXML(xml, "import")
local keys = { "FullDPS", "CombinedDPS", "TotalDPS", "TotalDot", "IgniteDPS", "PoisonDPS", "BleedDPS", "AverageHit",
	"Speed", "CritChance", "CritMultiplier", "HitChance", "Life", "EnergyShield", "Mana", "Spirit", "Armour",
	"Evasion", "FireResist", "ColdResist", "LightningResist", "ChaosResist", "BlockChance", "TotalEHP",
	"Str", "Dex", "Int", "LifeRegenRecovery", "ManaRegenRecovery", "EffectiveMovementSpeedMod",
	"MovementSpeedWhileUsingSkill", "ReqStr", "ReqDex", "ReqInt" }
local function collect(out)
	local r = {}
	for _, k in ipairs(keys) do if out[k] ~= nil then r[k] = out[k] end end
	return r
end
local calcFunc, base = build.calcsTab:GetMiscCalculator()
local result = { base = collect(base), main_skill = build.mainSocketGroup and build.skillsTab.socketGroupList[build.mainSocketGroup]
	and build.skillsTab.socketGroupList[build.mainSocketGroup].displayLabel, class = build.spec.curClassName,
	ascendancy = build.spec.curAscendClassName, level = build.characterLevel, tree_version = build.spec.treeVersion }
local add, rem = {}, {}
for i = 2, #args do
	local sign, id = args[i]:match("^([+-])(%d+)$")
	local node = id and build.spec.nodes[tonumber(id)]
	if node then if sign == "+" then add[node] = true else rem[node] = true end end
end
if next(add) or next(rem) then
	result.changed = collect(calcFunc({ addNodes = add, removeNodes = rem }))
end
io.write("@@", dkjson.encode(result), "\n")
