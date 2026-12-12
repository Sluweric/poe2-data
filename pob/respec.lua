-- Respec planner: refund some passives, then spend points greedily on the best paths by PoB's own math.
-- Run through scripts/pob.py respec.
--   respec.lua <build.xml> <refund ids, comma separated or ""> <points> <ehp weight> <mode> <out.xml> [ms weight] [move-use weight]
-- score per point = (% DPS change + weight * % EHP change + ms weight * % movement speed change
--   + move-use weight * % movement speed while using the main skill) / path cost. mode: 0 main tree, 1 or 2 weapon set.
-- PoB's DPS ignores movement speed and the penalty for moving while using a skill, so speed nodes score 0 unless
-- the two speed weights are set (for levelling trees: docs/build-planning.md "Campaign trees").
-- Paths follow PoB's rules: main-tree nodes cannot path through weapon set nodes, weapon set nodes cannot path
-- through the other set, keystones and jewel sockets are never weapon set nodes. Paths that would re-mode an
-- allocated node are skipped. The result is written as a PoB build (XML) so it can be loaded and checked.
local args = { ... }
dofile("HeadlessWrapper.lua")
local dkjson = require "dkjson"
local f = assert(io.open(args[1], "rb")); local xml = f:read("*a"); f:close()
loadBuildFromXML(xml, "import")
local spec = build.spec
local function calc()
	build.buildFlag = true; runCallback("OnFrame")
	return build.calcsTab:GetMiscCalculator()
end
local _, start = calc()
local before = {}
for id in pairs(spec.allocNodes) do before[id] = true end
local refunds, skipped = {}, {}
for id in (args[2] or ""):gmatch("%d+") do
	local n = spec.nodes[tonumber(id)]
	if n and n.alloc then
		table.insert(refunds, { id = n.id, name = n.dn, mode = n.allocMode or 0 })
		spec:DeallocSingleNode(n)
	else
		table.insert(skipped, tonumber(id))
	end
end
spec:BuildAllDependsAndPaths()
-- nodes cut off from the tree by the refund (PoB drops them when it rebuilds the tree): report them
local orphans, refunded = {}, {}
for _, r in ipairs(refunds) do refunded[r.id] = true end
for id in pairs(before) do
	local n = spec.nodes[id]
	if not refunded[id] and n and (not n.alloc or n.connectedToStart == false) and n.type ~= "ClassStart"
		and n.type ~= "AscendClassStart" and not n.ascendancyName then
		table.insert(orphans, { id = id, name = n.dn })
	end
end
local budget = tonumber(args[3] or "0"); local w = tonumber(args[4] or "0"); local mode = tonumber(args[5] or "0")
local wms = tonumber(args[7] or "0") or 0; local wmu = tonumber(args[8] or "0") or 0
local function ms(o) return o.EffectiveMovementSpeedMod or 1 end
local function mu(o) return o.MovementSpeedWhileUsingSkill or o.EffectiveMovementSpeedMod or 1 end
spec.allocMode = mode
local calcFunc, base = calc()
local afterRefund = { dps = base.CombinedDPS, ehp = base.TotalEHP }
local picks = {}
while budget > 0 do
	calcFunc, base = calc()
	local bd, be, bm, bu = base.CombinedDPS, base.TotalEHP, ms(base), mu(base)
	local best, bestScore, bestPath
	for _, node in pairs(spec.nodes) do
		if node.modKey ~= "" and not node.alloc and node.type ~= "ClassStart" and node.type ~= "AscendClassStart"
			and node.type ~= "Mastery" and node.type ~= "Keystone" and not node.ascendancyName
			and node.path and #node.path > 0 and #node.path <= budget then
			local path = spec:GetEffectiveAllocationPath(node)
			local ok = path ~= nil and #path <= budget
			local add = {}
			if ok then for _, pn in ipairs(path) do if pn.alloc then ok = false break end add[pn] = true end end
			if ok then
				local good, out = pcall(calcFunc, { addNodes = add })
				if good and out and bd > 0 and be > 0 then
					local s = (100 * (out.CombinedDPS - bd) / bd + w * 100 * (out.TotalEHP - be) / be
						+ wms * 100 * (ms(out) - bm) / bm + wmu * 100 * (mu(out) - bu) / bu) / #path
					if not bestScore or s > bestScore then best, bestScore, bestPath = node, s, path end
				end
			end
		end
	end
	if not best or bestScore <= 0 then break end
	local names = {}
	for _, pn in ipairs(bestPath) do table.insert(names, { id = pn.id, name = pn.dn }) end
	spec:AllocNode(best)
	spec:BuildAllDependsAndPaths()
	budget = budget - #bestPath
	table.insert(picks, { target = best.dn, id = best.id, cost = #bestPath, score_per_point = bestScore, path = names })
end
calcFunc, base = calc()
local used, asc, sasc, sockets, w1, w2 = spec:CountAllocNodes()
if args[6] and args[6] ~= "" then
	local o = assert(io.open(args[6], "w")); o:write(build:SaveDB("respec")); o:close()
end
io.write("@@", dkjson.encode({ refunds = refunds, not_allocated = skipped, orphans = orphans, picks = picks,
	before = { dps = start.CombinedDPS, ehp = start.TotalEHP }, after_refund = afterRefund,
	after = { dps = base.CombinedDPS, ehp = base.TotalEHP, life = base.Life, es = base.EnergyShield, ms = ms(base), move_use = mu(base) },
	points = { main = used - w1 - w2, weapon_set_1 = w1, weapon_set_2 = w2, spent = used - math.min(w1, w2) } }), "\n")
