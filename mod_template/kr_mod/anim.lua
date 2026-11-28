-- KrGenesis tower animation speed: plays the Sentry Watchtower's shooter animations at
-- K.live.sniper_anim percent of the game's speed.
-- The shooter is two sprites of the tower (render.bottom_sid and render.top_sid). The render
-- system reads a sprite's fps on every frame, and the tower's script waits for these
-- animations to finish before its next step (raise the gun, aim, fire, reload), so faster
-- animations mean faster shots. Cooldown and crosshair time stay the game's.
-- A poller applies it to the templates (towers built later) and to the towers in play.
local M = {}

-- animation_db's speed (FPS) for a sprite without an fps of its own.
local GAME_FPS = 30

-- Tower types (tower.type) whose shooter animations follow the setting.
M.TOWER_TYPES = { sniper = true }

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

-- Apply pct to a tower's shooter sprites. Returns true for a tower of M.TOWER_TYPES.
function M.apply_tower(t, pct)
  if type(t) ~= "table" or type(t.tower) ~= "table" or not M.TOWER_TYPES[t.tower.type] then
    return false
  end
  local render = t.render
  if type(render) ~= "table" or type(render.sprites) ~= "table" then return false end
  for _, sid in ipairs({ render.bottom_sid or false, render.top_sid or false }) do
    if sid then M.apply_sprite(render.sprites[sid], pct) end
  end
  return true
end

local function apply_each(entities, pct)
  local count = 0
  if type(entities) ~= "table" then return count end
  for _, t in pairs(entities) do
    local ok, res = pcall(M.apply_tower, t, pct)
    if not ok then
      write_log("error anim: " .. tostring(res))
    elseif res then
      count = count + 1
    end
  end
  return count
end

-- Poller: apply K.live.sniper_anim to the templates and the towers in play. Logs
-- "watchtower animations 200%: <n> towers" when the setting changes. Returns the towers in play.
function M.apply_all(K)
  local pct = 100
  if type(K) == "table" and type(K.live) == "table" and type(K.live.sniper_anim) == "number" then
    pct = K.live.sniper_anim
  end

  local ok_edb, edb = pcall(require, "entity_db")
  if ok_edb and type(edb) == "table" then
    apply_each(edb.entities, pct)
  elseif not ok_edb then
    write_log("error anim: " .. tostring(edb))
  end

  local count = 0
  if type(game) == "table" and type(game.store) == "table" then
    count = apply_each(game.store.entities, pct)
  end

  if type(K) == "table" and K._anim_last_pct ~= pct then
    K._anim_last_pct = pct
    write_log("watchtower animations " .. tostring(pct) .. "%: " .. tostring(count) .. " towers")
  end
  return count
end

function M.install(K, ctx)
  current_ctx = ctx
  if type(K) ~= "table" then return end
  K.installed = K.installed or {}
  K.installed.anim = true
  K._anim_last_pct = nil
  K.pollers = K.pollers or {}
  K.pollers.anim = M.apply_all
end

return M
