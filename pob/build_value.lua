-- What each part of a build is worth, with Path of Building's own calculator. Run through scripts/pob.py.
--   build_value.lua <build.xml> value          every allocated passive and every equipped item: stats without it;
--                                              plus Spirit reserved per skill
--   build_value.lua <build.xml> swap <file>    stats with each candidate item from <file> in its slot
-- <file> holds blocks separated by a line "====": "SLOT: <slot name>", "LABEL: <text>", then the item text as
-- PoB's Items tab takes it (copy from the game with Ctrl+C, or from the trade site).
local args = { ... }
dofile("HeadlessWrapper.lua")
local dkjson = require "dkjson"
local f = assert(io.open(args[1], "rb")); local xml = f:read("*a"); f:close()
loadBuildFromXML(xml, "import")
local calcFunc, base = build.calcsTab:GetMiscCalculator()

local function dps(o)
	local d = o.FullDPS
	if not d or d == 0 then d = o.CombinedDPS end
	if not d or d == 0 then d = o.TotalDPS end
	return d or 0
end
local function pick(o)
	return { dps = dps(o), hit = o.TotalDPS or 0, ehp = o.TotalEHP or 0, life = o.Life or 0, es = o.EnergyShield or 0,
		evasion = o.Evasion or 0, armour = o.Armour or 0, spirit = o.Spirit, spirit_unreserved = o.SpiritUnreserved,
		fire = o.FireResist, cold = o.ColdResist, lightning = o.LightningResist, chaos = o.ChaosResist,
		fire_over = o.FireResistOverCap, cold_over = o.ColdResistOverCap, lightning_over = o.LightningResistOverCap,
		str = o.Str, dex = o.Dex, int = o.Int, req_str = o.ReqStr, req_dex = o.ReqDex, req_int = o.ReqInt,
		phys_max_hit = o.PhysicalMaximumHitTaken, movement = o.EffectiveMovementSpeedMod }
end
local spec = build.spec
local used, asc, sasc, sockets, w1, w2 = spec:CountAllocNodes()
local res = { base = pick(base), points = { main = used - w1 - w2, weapon_set_1 = w1, weapon_set_2 = w2,
	spent = used - math.min(w1, w2), weapon_set_max = build.maxWeaponSets } }

-- Spirit: what each persistent skill reserves (PoB lets a build over-reserve; the game does not)
res.spirit = {}
for _, s in ipairs(build.calcsTab.mainEnv.player.activeSkillList) do
	local v = s.skillData and s.skillData.SpiritReservedBase
	if v and v ~= 0 then table.insert(res.spirit, { skill = s.activeEffect.grantedEffect.name, spirit = v }) end
end

if args[2] == "value" then
	res.nodes = {}
	for id, node in pairs(spec.allocNodes) do
		if node.type ~= "ClassStart" and node.type ~= "AscendClassStart" and not node.ascendancyName then
			local ok, out = pcall(calcFunc, { removeNodes = { [node] = true } })
			if ok and out then
				local o = pick(out)
				-- depends = nodes that lose their connection if this one goes (itself included)
				o.id = id; o.name = node.dn; o.type = node.type; o.stats = node.sd
				o.mode = node.allocMode or 0; o.depends = #(node.depends or {})
				table.insert(res.nodes, o)
			end
		end
	end
	res.items = {}
	for slotName, slot in pairs(build.itemsTab.slots) do
		if slot.selItemId and slot.selItemId ~= 0 then
			local item = build.itemsTab.items[slot.selItemId]
			local ok, out = pcall(calcFunc, { repSlotName = slotName, repItem = nil })
			if ok and out then
				local o = pick(out); o.slot = slotName; o.name = item and item.name
				table.insert(res.items, o)
			end
		end
	end
elseif args[2] == "swap" then
	local sf = assert(io.open(args[3], "rb")); local txt = sf:read("*a"):gsub("\r\n", "\n"); sf:close()
	res.swaps = {}
	for block in (txt .. "\n====\n"):gmatch("(.-)\n====\n") do
		local slotName, label, raw = block:match("^%s*SLOT: ([^\n]+)\nLABEL: ([^\n]+)\n(.*)$")
		if slotName then
			local okItem, item = pcall(function() return new("Item"):Item(raw) end)
			local ok, out = false, nil
			if okItem and item then ok, out = pcall(calcFunc, { repSlotName = slotName, repItem = item }) end
			if ok and out then
				local o = pick(out); o.slot = slotName; o.label = label; table.insert(res.swaps, o)
			else
				table.insert(res.swaps, { slot = slotName, label = label, error = tostring(out or item) })
			end
		end
	end
end
io.write("@@", dkjson.encode(res), "\n")
