-- Create a simple test build and print it as PoB XML (used to test build_stats.lua and for quick experiments).
-- args: <class> <"Skill Name"> <level> <nodeId,nodeId,...>
local args = { ... }
dofile("HeadlessWrapper.lua")
newBuild()
local spec = build.spec
for id, c in pairs(spec.tree.classes) do if c.name == args[1] then spec:SelectClass(id) end end
build.characterLevel = tonumber(args[3] or "90")
if build.characterLevelAutoMode ~= nil then build.characterLevelAutoMode = false end
build.skillsTab:PasteSocketGroup(args[2] .. " 20/0 1")
build.mainSocketGroup = #build.skillsTab.socketGroupList
for id in (args[4] or ""):gmatch("%d+") do
	local node = spec.nodes[tonumber(id)]
	if node then spec:AllocNode(node) end
end
spec:BuildAllDependsAndPaths()
build.buildFlag = true
runCallback("OnFrame")
local xml = build:SaveDB("code")
for line in xml:gmatch("[^\n]+") do io.write("@@", line, "\n") end
