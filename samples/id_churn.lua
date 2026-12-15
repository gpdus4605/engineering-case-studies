-- How many create/delete pairs until a new object id no longer fits in 16 bits?
-- Keeps a pool of 200 live items and replaces a random one. Runs inside the game, 250 pairs per call
-- so one call doesn't freeze it; call it again until "hit" is set. Use a throwaway save.

-- Create the items on another level, so they stay offline and cost nothing to simulate.
local my_level, smart = alife():level_id(), nil
for _, entry in pairs(SIMBOARD.smarts) do
  local s = entry.smrt
  if s and game_graph():vertex(s.m_game_vertex_id):level_id() ~= my_level then smart = s break end
end

_G.ID_CHURN = _G.ID_CHURN or { pool = {}, pairs = 0, max = 0 } -- kept between calls
local T, sim = _G.ID_CHURN, alife()

local function create()
  local id = sim:create("bandage", smart.position, smart.m_level_vertex_id, smart.m_game_vertex_id).id
  if id > T.max then T.max = id end
  return id
end

while #T.pool < 200 do T.pool[#T.pool + 1] = create() end

for _ = 1, 250 do
  if T.hit then break end
  local k = math.random(#T.pool)
  sim:release(sim:object(T.pool[k]), true)
  T.pool[k] = create()
  T.pairs = T.pairs + 1
  if T.pool[k] > 65535 then T.hit = T.pool[k] end
end

printf("id churn: pairs %s, max id %s, hit %s, live objects %s", T.pairs, T.max, tostring(T.hit), sim:object_count())
