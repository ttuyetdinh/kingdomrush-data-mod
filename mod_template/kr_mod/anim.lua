-- KrGenesis tower animation speed: plays a tower's attack animations at K.live.tower_anim[key]
-- percent of the game's speed (no entry: 100).
-- The render system reads a sprite's fps on every frame. These towers' scripts wait for their
-- attack animations to finish before they can shoot again (aim, shoot, reload), so faster
-- animations mean faster shots wherever an animation, not the cooldown, sets the pace. Spawn
-- times (shoot_time) stay the game's, so a sped-up shot can look a little late.
-- A poller applies it to the templates (towers built later) and to the towers in play.
local M = {}

-- animation_db's speed (FPS) for a sprite without an fps of its own.
local GAME_FPS = 30

-- Tower key (the app's tower_anim key) -> template name -> sprite indices: the sprites whose
-- animations the script waits for, plus the sprites animated with them so they stay in step.
M.TOWERS = {
  sniper = {
    tower_sniper_lvl1 = { 3, 5 }, tower_sniper_lvl2 = { 3, 5 },
    tower_sniper_lvl3 = { 3, 5 }, tower_sniper_lvl4 = { 3, 5 },
  },
  -- shooters (waited by each shooter's controller) and their bows
  archers = {
    tower_archers_lvl1 = { 3, 5 }, tower_archers_lvl2 = { 3, 6, 5, 7 },
    tower_archers_lvl3 = { 3, 6, 8, 5, 7 }, tower_archers_lvl4 = { 3, 6, 8, 9, 5, 7 },
  },
  ranger = {
    tower_ranger_lvl1 = { 3 }, tower_ranger_lvl2 = { 3 }, tower_ranger_lvl3 = { 3 }, tower_ranger_lvl4 = { 3 },
  },
  -- two crossbowmen and their crossbow overlays
  crossbows = {
    tower_crossbows_lvl1 = { 3, 4, 6, 7 }, tower_crossbows_lvl2 = { 3, 4, 6, 7 },
    tower_crossbows_lvl3 = { 3, 4, 6, 7 }, tower_crossbows_lvl4 = { 3, 4, 6, 7 },
  },
  -- the catapult (waited), its loader and, at level 4, the balls
  catapult = {
    tower_catapult_lvl1 = { 2, 3 }, tower_catapult_lvl2 = { 2, 3 },
    tower_catapult_lvl3 = { 2, 3 }, tower_catapult_lvl4 = { 2, 3, 4 },
  },
  -- body (waited), turret, back and bullets
  culverine = {
    tower_culverine_lvl1 = { 2, 3, 4, 5 }, tower_culverine_lvl2 = { 2, 3, 4, 5 },
    tower_culverine_lvl3 = { 2, 3, 4, 5 }, tower_culverine_lvl4 = { 2, 3, 4, 5 },
  },
  -- the mage (render.sid_mage): sprite 3, at level 4 sprite 5 (3 is a still part of the tower)
  forger = {
    tower_forger_lvl1 = { 3 }, tower_forger_lvl2 = { 3 }, tower_forger_lvl3 = { 3 }, tower_forger_lvl4 = { 5 },
  },
  -- the alchemist (waited) and splash; level 4: alchemist 6 with its render_sids and splashes
  alchemist = {
    tower_alchemist_lvl1 = { 3, 6 }, tower_alchemist_lvl2 = { 3, 6 }, tower_alchemist_lvl3 = { 3, 6 },
    tower_alchemist_lvl4 = { 6, 4, 5, 8, 9, 10, 13, 14 },
  },
  tree = {
    tower_tree_lvl1 = { 2 }, tower_tree_lvl2 = { 2 }, tower_tree_lvl3 = { 2 }, tower_tree_lvl4 = { 2 },
  },
  -- mage (waited), gem (waited in beam mode) and glow
  sunray_master = {
    tower_sunray_master_lvl1 = { 3, 4, 5 }, tower_sunray_master_lvl2 = { 3, 4, 5 },
    tower_sunray_master_lvl3 = { 3, 4, 5 }, tower_sunray_master_lvl4 = { 3, 4, 5 },
  },
  kr1_archers = {
    tower_archer_kr1_lvl1 = { 3, 4 }, tower_archer_kr1_lvl2 = { 3, 4 }, tower_archer_kr1_lvl3 = { 3, 4 },
  },
  kr1_ranger = { tower_ranger_kr1 = { 3, 4 } },
  kr1_musketeers = { tower_musketeer_kr1 = { 3, 4 } },
  kr1_engineers = {
    tower_engineer_kr1_lvl1 = { 2 }, tower_engineer_kr1_lvl2 = { 2 }, tower_engineer_kr1_lvl3 = { 2 },
  },
  kr1_bfg = { tower_bfg_kr1 = { 2 } },
  kr1_tesla = { tower_tesla_kr1 = { 2 } },
  -- tower (waited) and shooter
  kr1_mages = {
    tower_mage_kr1_lvl1 = { 2, 3 }, tower_mage_kr1_lvl2 = { 2, 3 }, tower_mage_kr1_lvl3 = { 2, 3 },
  },
  kr1_arcane = { tower_arcane_wizard_kr1 = { 2, 3 } },
  -- shooter (waited) and tower
  kr1_sorcerer = { tower_sorcerer_kr1 = { 3, 2 } },
}

-- Template name -> { key = tower key, sids = sprite indices }.
local BY_TEMPLATE = {}
for key, templates in pairs(M.TOWERS) do
  for name, sids in pairs(templates) do
    BY_TEMPLATE[name] = { key = key, sids = sids }
  end
end

local current_ctx = nil

local function write_log(line)
  if current_ctx and type(current_ctx.log) == "function" then
    pcall(current_ctx.log, line)
  end
end

-- Set a sprite's fps to pct percent of its base. The base is the game's own fps (false when the
-- sprite has none, i.e. GAME_FPS); an fps the game wrote since this module's last write becomes
-- the new base. Returns changed: boolean.
function M.apply_sprite(s, pct)
  if type(s) ~= "table" or type(pct) ~= "number" then return false end
  if s._kr_fps_applied == nil or s.fps ~= s._kr_fps_applied then
    s._kr_fps_base = s.fps or false
  end
  local base = s._kr_fps_base or nil
  local want = base
  if pct ~= 100 then
    want = (base or GAME_FPS) * pct / 100
  end
  local changed = s.fps ~= want
  s.fps = want
  s._kr_fps_applied = want
  return changed
end

-- Apply the speed of its tower key to an entity or template made from template `name`.
-- Returns the tower key for a listed template, else nil.
function M.apply_entity(e, name, speeds)
  local rule = BY_TEMPLATE[name]
  if not rule or type(e) ~= "table" or type(e.render) ~= "table" or type(e.render.sprites) ~= "table" then
    return nil
  end
  local pct = type(speeds) == "table" and speeds[rule.key] or 100
  if type(pct) ~= "number" then pct = 100 end
  for _, sid in ipairs(rule.sids) do
    M.apply_sprite(e.render.sprites[sid], pct)
  end
  return rule.key
end

-- Poller: apply K.live.tower_anim to the listed templates and the towers in play. Logs
-- "animations <key> 200%: <n> towers" for each tower key whose speed changed. Returns the
-- number of towers in play per key.
function M.apply_all(K)
  local speeds = type(K) == "table" and type(K.live) == "table" and K.live.tower_anim or nil
  if type(speeds) ~= "table" then speeds = {} end

  local ok_edb, edb = pcall(require, "entity_db")
  if ok_edb and type(edb) == "table" and type(edb.entities) == "table" then
    for name in pairs(BY_TEMPLATE) do
      local ok, err = pcall(M.apply_entity, edb.entities[name], name, speeds)
      if not ok then write_log("error anim: " .. tostring(err)) end
    end
  elseif not ok_edb then
    write_log("error anim: " .. tostring(edb))
  end

  local counts = {}
  if type(game) == "table" and type(game.store) == "table" and type(game.store.entities) == "table" then
    for _, e in pairs(game.store.entities) do
      if type(e) == "table" and BY_TEMPLATE[e.template_name] then
        local ok, key = pcall(M.apply_entity, e, e.template_name, speeds)
        if not ok then
          write_log("error anim: " .. tostring(key))
        elseif key then
          counts[key] = (counts[key] or 0) + 1
        end
      end
    end
  end

  if type(K) == "table" then
    local last = type(K._anim_last) == "table" and K._anim_last or {}
    local changed = {}
    for key in pairs(M.TOWERS) do
      local pct = type(speeds[key]) == "number" and speeds[key] or 100
      if last[key] ~= pct then changed[#changed + 1] = key end
      last[key] = pct
    end
    K._anim_last = last
    table.sort(changed)
    for _, key in ipairs(changed) do
      if last[key] ~= 100 or K._anim_logged then
        write_log("animations " .. key .. " " .. tostring(last[key]) .. "%: " .. tostring(counts[key] or 0) .. " towers")
      end
    end
    K._anim_logged = true
  end
  return counts
end

function M.install(K, ctx)
  current_ctx = ctx
  if type(K) ~= "table" then return end
  K.installed = K.installed or {}
  K.installed.anim = true
  K._anim_last = nil
  K._anim_logged = nil
  K.pollers = K.pollers or {}
  K.pollers.anim = M.apply_all
end

return M
