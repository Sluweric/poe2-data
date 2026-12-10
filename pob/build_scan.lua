-- Find what scales a build's main skill, with Path of Building's own calculator. Run through scripts/pob.py.
--   build_scan.lua <build.xml> weights          main-skill breakdown (increased/more/base totals per factor) and the
--                                               damage change from adding one generic modifier at a time
--   build_scan.lua <build.xml> supports [all]   every support gem in place of the main skill's weakest support
--                                               (all: in place of each support; about 4x slower, ~9 minutes)
--   build_scan.lua <build.xml> uniques          every unique from PoB's list in each matching gear slot (median rolls)
local args = { ... }
dofile("HeadlessWrapper.lua")
local dkjson = require "dkjson"
local f = assert(io.open(args[1], "rb")); local xml = f:read("*a"); f:close()
loadBuildFromXML(xml, "import")

local function recalc() build.buildFlag = true; runCallback("OnFrame"); return build.calcsTab.mainOutput end
local function dps(o) local d = o.FullDPS; if not d or d == 0 then d = o.CombinedDPS end; return d or 0 end
local function pick(o)
	return { dps = dps(o), ehp = o.TotalEHP or 0, life = o.Life, es = o.EnergyShield, fire = o.FireResist, cold = o.ColdResist,
		lightning = o.LightningResist, chaos = o.ChaosResist, str = o.Str, dex = o.Dex, int = o.Int,
		req_str = o.ReqStr, req_dex = o.ReqDex, req_int = o.ReqInt, crit = o.CritChance, crit_mult = o.CritMultiplier }
end
local base = recalc()
local res = { base = pick(base), skill = build.calcsTab.mainEnv.player.mainSkill.activeEffect.grantedEffect.name }

if args[2] == "weights" then
	local skill = build.calcsTab.mainEnv.player.mainSkill
	local mods, cfg = skill.skillModList, skill.skillCfg
	-- totals per factor: a large increased total with a small base is where flat additions pay most
	res.factors = {}
	for _, q in ipairs({ { "BASE", "CritChance" }, { "INC", "CritChance" }, { "MORE", "CritChance" }, { "BASE", "CritMultiplier" },
		{ "INC", "CritMultiplier" }, { "INC", "Damage" }, { "INC", "PhysicalDamage" }, { "INC", "ElementalDamage" },
		{ "INC", "LightningDamage" }, { "INC", "ColdDamage" }, { "INC", "FireDamage" }, { "INC", "ChaosDamage" },
		{ "MORE", "Damage" }, { "MORE", "PhysicalDamage" }, { "INC", "Speed" }, { "MORE", "Speed" }, { "INC", "AreaOfEffect" },
		{ "BASE", "DamageGainAsLightning" }, { "BASE", "DamageGainAsCold" }, { "BASE", "DamageGainAsFire" },
		{ "BASE", "DamageGainAsChaos" }, { "BASE", "PhysicalDamageGainAsChaos" }, { "BASE", "PhysicalDamageGainAsLightning" } }) do
		local v = q[1] == "MORE" and mods:More(cfg, q[2]) or mods:Sum(q[1], cfg, q[2])
		local src = {}
		for _, t in ipairs(mods:Tabulate(q[1], cfg, q[2])) do table.insert(src, tostring(t.mod.source) .. " " .. tostring(t.value)) end
		table.insert(res.factors, { type = q[1], stat = q[2], total = v, sources = src })
	end
	res.output = { AverageHit = base.AverageHit, CritChance = base.CritChance, CritMultiplier = base.CritMultiplier,
		Speed = base.Speed, HitChance = base.HitChance, TotalDPS = base.TotalDPS, CombinedDPS = base.CombinedDPS }
	local tests = {
		"10% increased Damage", "10% more Damage", "10% increased Physical Damage", "10% increased Elemental Damage",
		"10% increased Lightning Damage", "10% increased Cold Damage", "10% increased Fire Damage", "10% increased Chaos Damage",
		"Adds 10 to 20 Physical Damage to Attacks", "Adds 1 to 60 Lightning Damage to Attacks",
		"+1% to Critical Hit Chance", "+5% to Critical Hit Chance", "20% increased Critical Hit Chance",
		"+20% to Critical Damage Bonus", "+100% to Critical Damage Bonus", "20% increased Critical Damage Bonus",
		"Gain 10% of Damage as Extra Lightning Damage", "Gain 10% of Damage as Extra Cold Damage",
		"Gain 10% of Damage as Extra Fire Damage", "Gain 10% of Damage as Extra Chaos Damage",
		"Damage Penetrates 10% Elemental Resistances", "10% increased Attack Speed", "10% increased Cast Speed",
		"10% increased Area of Effect", "+1 to Level of all Melee Skills", "+1 to Level of all Spell Skills",
		"+1 to Maximum Power Charges", "+1 to Maximum Frenzy Charges", "+100 to Accuracy Rating",
		"10% increased Skill Effect Duration",
	}
	if args[3] and args[3] ~= "" then for line in args[3]:gmatch("[^|]+") do table.insert(tests, line) end end
	res.weights = {}
	local b = dps(base)
	for _, line in ipairs(tests) do
		build.configTab.input.customMods = line; build.configTab:BuildModList()
		local d = dps(recalc())
		table.insert(res.weights, { mod = line, pct = b > 0 and 100 * (d / b - 1) or 0 })
	end
	build.configTab.input.customMods = ""; build.configTab:BuildModList(); recalc()
elseif args[2] == "supports" then
	local group = build.skillsTab.socketGroupList[build.mainSocketGroup]
	local b = dps(base)
	local sup = {}
	res.current = {}
	for i, g in ipairs(group.gemList) do
		if g.enabled ~= false and g.gemData and g.gemData.grantedEffect and g.gemData.grantedEffect.support then
			g.enabled = false; build.skillsTab:ProcessSocketGroup(group)
			local d = dps(recalc())
			g.enabled = true; build.skillsTab:ProcessSocketGroup(group)
			table.insert(sup, { i = i, loss = b > 0 and 100 * (d / b - 1) or 0 })
			table.insert(res.current, { gem = g.gemData.name, without = sup[#sup].loss })
		end
	end
	recalc()
	table.sort(sup, function(x, y) return x.loss > y.loss end)
	local slots = args[3] == "all" and sup or { sup[1] }
	local have = {}
	for _, s in ipairs(res.current) do have[s.gem] = true end
	res.rows = {}
	for id, gd in pairs(data.gems) do
		if gd.grantedEffect and gd.grantedEffect.support and not gd.grantedEffect.hidden and not have[gd.name] then
			for _, s in ipairs(slots) do
				local g = group.gemList[s.i]; local old, oldName, oldId = g.gemData, g.nameSpec, g.gemId
				g.gemData = gd; g.nameSpec = gd.name; g.gemId = id
				build.skillsTab:ProcessSocketGroup(group)
				local ok, o = pcall(recalc)
				if ok then table.insert(res.rows, { gem = gd.name, replaces = old.name, pct = b > 0 and 100 * (dps(o) / b - 1) or 0 }) end
				g.gemData = old; g.nameSpec = oldName; g.gemId = oldId
				build.skillsTab:ProcessSocketGroup(group)
			end
		end
	end
	recalc()
elseif args[2] == "uniques" then
	local calcFunc = build.calcsTab:GetMiscCalculator()
	local slotsFor = { amulet = { "Amulet" }, ring = { "Ring 1", "Ring 2" }, belt = { "Belt" }, gloves = { "Gloves" },
		boots = { "Boots" }, helmet = { "Helmet" }, body = { "Body Armour" }, jewel = {} }
	local w = build.itemsTab.items[build.itemsTab.slots["Weapon 1"].selItemId or 0]
	local wtype = w and w.base and w.base.type
	local typeFile = { Staff = "staff", Bow = "bow", Crossbow = "crossbow", Wand = "wand", Sceptre = "sceptre", Spear = "spear",
		Flail = "flail", Dagger = "dagger", Claw = "claw", ["One Hand Mace"] = "mace", ["Two Hand Mace"] = "mace",
		["One Hand Sword"] = "sword", ["Two Hand Sword"] = "sword", ["One Hand Axe"] = "axe", ["Two Hand Axe"] = "axe", Talisman = "talisman" }
	if wtype and typeFile[wtype] then slotsFor[typeFile[wtype]] = { "Weapon 1" } end
	for slotName, slot in pairs(build.itemsTab.slots) do
		if slot.nodeId and slot.selItemId and slot.selItemId ~= 0 then table.insert(slotsFor.jewel, slotName) end
	end
	res.rows = {}
	for typ, slots in pairs(slotsFor) do
		for _, raw in ipairs(data.uniques[typ] or {}) do
			local okItem, item = pcall(function() return new("Item"):Item("Rarity: UNIQUE\n" .. raw) end)
			if okItem and item and item.base and (slots[1] ~= "Weapon 1" or item.base.type == wtype) then
				for _, slotName in ipairs(slots) do
					local ok, out = pcall(calcFunc, { repSlotName = slotName, repItem = item })
					if ok and out then
						local o = pick(out); o.slot = slotName; o.name = item.title or item.name; o.base_type = item.baseName
						table.insert(res.rows, o)
					end
				end
			end
		end
	end
end
io.write("@@", dkjson.encode(res), "\n")
