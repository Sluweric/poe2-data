-- Print the uniques Path of Building builds at runtime (Data/Uniques/Special/Generated.lua): jewels like
-- Megalomaniac, Prism of Belief, From Nothing, and Grip of Kulemak, Loreweave. The repoe-fork PoB export has an
-- empty Generated.json, so scripts/update.sh saves this output to raw/<label>/pob/Uniques/Special/Generated.json.
dofile("HeadlessWrapper.lua")
local dkjson = require "dkjson"
io.write("@@", dkjson.encode(data.uniques.generated or {}), "\n")
