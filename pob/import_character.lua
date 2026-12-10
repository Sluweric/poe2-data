-- Import a character from the official PoE2 character API response (the JSON PoB itself downloads:
-- GET https://api.pathofexile.com/character/poe2/<name>, body {"character": {...}}) and print the build as PoB XML.
-- Uses PoB's own ImportTab code, so tree, jewels, items and skills come out as PoB would import them.
-- args: <character.json>
local args = { ... }
dofile("HeadlessWrapper.lua")
local dkjson = require "dkjson"
local f = assert(io.open(args[1], "rb")); local body = f:read("*a"); f:close()
local data = assert(dkjson.decode(body), "not JSON")
local char = data.character or data
newBuild()
local tab = build.importTab
char.passives = char.passives or { hashes = {}, specialisations = {}, skill_overrides = {} }
char.passives.specialisations = char.passives.specialisations or {}
char.passives.skill_overrides = char.passives.skill_overrides or {}
char.passives.quest_stats = char.passives.quest_stats or {}
char.jewels = char.jewels or {}
char.equipment = char.equipment or {}
tab:ImportPassiveTreeAndJewels(char)
tab:ImportItemsAndSkills(char)
build.buildFlag = true
runCallback("OnFrame")
local xml = build:SaveDB("code")
for line in xml:gmatch("[^\n]+") do io.write("@@", line, "\n") end
