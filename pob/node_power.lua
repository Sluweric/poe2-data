-- Rank passive nodes by how much they change a skill's damage and the character's defences, using
-- Path of Building PoE2's own calculator. Run through pob/run.sh (sets paths and the LuaJIT build).
-- args: <class> <"Skill Name"> [level=90] [gemLevel=20] [ascendancy] [extraSupportLine ...]
--   or: <build.xml>  (rank the build's unallocated nodes against its main skill, with path cost)
-- Output: JSON lines to stdout, one per node with any effect, plus a header line with the baseline.
local args = { ... }
dofile("HeadlessWrapper.lua")
local dkjson = require "dkjson"
local className, skillName, charLevel, gemLevel, ascName
local fromBuild = args[1] and args[1]:match("%.xml$")
if fromBuild then
	-- Mode 2: an existing build (PoB XML). Ranks unallocated nodes against that build, with path cost.
	local f = assert(io.open(args[1], "rb")); local xml = f:read("*a"); f:close()
	loadBuildFromXML(xml, "import")
	className, ascName = build.spec.curClassName, build.spec.curAscendClassName
	charLevel = build.characterLevel
	local g = build.skillsTab.socketGroupList[build.mainSocketGroup]
	skillName = g and g.displayLabel
else
	className, skillName = args[1], args[2]
	charLevel = tonumber(args[3] or "90")
	gemLevel = tonumber(args[4] or "20")
	ascName = args[5]
	local weapon = args[6]
	newBuild()
	local spec = build.spec
	local classId
	for id, c in pairs(spec.tree.classes) do if c.name == className then classId = id end end
	assert(classId, "unknown class " .. tostring(className))
	spec:SelectClass(classId)
	if ascName and ascName ~= "" then
		for id, a in pairs(spec.tree.classes[classId].classes) do if a.name == ascName then spec:SelectAscendClass(id) end end
	end
	build.characterLevel = charLevel
	if build.characterLevelAutoMode ~= nil then build.characterLevelAutoMode = false end
	local lines = { string.format("%s %d/0 1", skillName, gemLevel) }
	for i = 7, #args do lines[#lines + 1] = args[i] end
	if weapon and weapon ~= "" then
		-- A plain (normal rarity) base so attack skills have weapon damage; no mods.
		local item = new("Item"):Item("Rarity: NORMAL\n" .. weapon .. "\n" .. weapon)
		assert(item.base, "unknown weapon base " .. weapon)
		build.itemsTab:AddItem(item, true)
		build.itemsTab.slots["Weapon 1"]:SetSelItemId(item.id)
		build.itemsTab:PopulateSlots()
	end
	build.skillsTab:PasteSocketGroup(table.concat(lines, "\n"))
	build.mainSocketGroup = #build.skillsTab.socketGroupList
	build.buildFlag = true
	runCallback("OnFrame")
end
local spec = build.spec
local calcFunc, base = build.calcsTab:GetMiscCalculator()
local function mainDps(out)
	local d = out.FullDPS
	if not d or d == 0 then d = out.CombinedDPS end
	if not d or d == 0 then d = out.TotalDPS end
	if (not d or d == 0) and out.Minion then d = out.Minion.CombinedDPS or out.Minion.TotalDPS end
	return d or 0
end
local function pick(out)
	return {
		dps = mainDps(out),
		hit = out.TotalDPS or 0, dot = (out.TotalDot or 0) + (out.IgniteDPS or 0) + (out.PoisonDPS or 0) + (out.BleedDPS or 0),
		life = out.Life or 0, es = out.EnergyShield or 0, ehp = out.TotalEHP or 0,
	}
end
local b = pick(base)
local group = build.skillsTab.socketGroupList[build.mainSocketGroup]
io.write("@@", dkjson.encode({ baseline = b, class = className, ascendancy = ascName, skill = skillName,
	char_level = charLevel, gem_level = gemLevel, tree_version = spec.treeVersion,
	gems_loaded = group and #group.gemList or 0, pob_version = launch and launch.versionNumber }), "\n")
for nodeId, node in pairs(spec.nodes) do
	local kind = node.type
	if node.modKey ~= "" and not node.alloc and kind ~= "ClassStart" and kind ~= "AscendClassStart" and kind ~= "Mastery"
		and (not node.ascendancyName or node.ascendancyName == ascName) then
		local ok, out = pcall(calcFunc, { addNodes = { [node] = true } })
		if ok and out then
			local o = pick(out)
			local d = { dps = o.dps - b.dps, life = o.life - b.life, es = o.es - b.es, ehp = o.ehp - b.ehp }
			if math.abs(d.dps) > 1e-6 or math.abs(d.life) > 1e-6 or math.abs(d.es) > 1e-6 then
				local row = { id = tostring(nodeId), name = node.dn, type = kind, stats = node.sd,
					dps_pct = b.dps > 0 and (100 * d.dps / b.dps) or 0, life = d.life, es = d.es, ehp = d.ehp }
				-- With a loaded build: also the gain of taking the whole path to the node, and its point cost.
				if fromBuild and node.path and #node.path > 0 then
					local add = {}
					for _, pn in ipairs(node.path) do add[pn] = true end
					local ok2, out2 = pcall(calcFunc, { addNodes = add })
					if ok2 and out2 then
						local o2 = pick(out2)
						row.path_cost = #node.path
						row.path_dps_pct = b.dps > 0 and (100 * (o2.dps - b.dps) / b.dps) or 0
						row.path_life, row.path_es = o2.life - b.life, o2.es - b.es
					end
				end
				io.write("@@", dkjson.encode(row), "\n")
			end
		end
	end
end
