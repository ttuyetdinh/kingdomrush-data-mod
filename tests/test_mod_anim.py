import pytest

from krmod.gamedata.firing import TOWER_ANIM

# Towers like the game's: a Sentry Watchtower (shooter sprites 3 and 5) and a classic Tesla
# (sprite 2), templates and towers in play. The sprites have no fps of their own (the game's 30).
TOWERS = """
local function tower(template, fps)
  local sprites = {}
  for i = 1, 6 do sprites[i] = { name = "idle", fps = fps } end
  return { template_name = template, render = { sprites = sprites } }
end
function deepcopy(t)
  if type(t) ~= "table" then return t end
  local c = {}
  for k, v in pairs(t) do c[k] = deepcopy(v) end
  return c
end
local E = require("entity_db")
E.entities.tower_sniper_lvl1 = tower("tower_sniper_lvl1")
E.entities.tower_tesla_kr1 = tower("tower_tesla_kr1")
E.entities.tower_wizard_lvl1 = tower("tower_wizard_lvl1")
game.store.entities[7] = tower("tower_sniper_lvl4")
game.store.entities[8] = tower("tower_sniper_lvl2", 20)
game.store.entities[9] = { hp = 1 }
"""


def fps(h, expr):
    return h.lua(f"return tostring({expr}.fps)")


@pytest.fixture
def anim_h(harness):
    harness.lua("BAL = {}")
    harness.write_data([])
    harness.run_level()
    harness.lua(TOWERS)
    yield harness


def test_each_tower_follows_its_own_speed(anim_h):
    anim_h.lua("KRMOD.live.tower_anim = { sniper = 200, kr1_tesla = 300 }; KRMOD.pollers.anim(KRMOD)")
    sniper = "require('entity_db').entities.tower_sniper_lvl1.render.sprites"
    assert fps(anim_h, sniper + "[3]") == "60" and fps(anim_h, sniper + "[5]") == "60"
    assert fps(anim_h, "game.store.entities[7].render.sprites[3]") == "60"
    assert fps(anim_h, "game.store.entities[8].render.sprites[5]") == "40"  # 200% of its own 20
    assert fps(anim_h, "require('entity_db').entities.tower_tesla_kr1.render.sprites[2]") == "90"
    # other sprites, and towers whose shots come on a timer, keep the game's speed
    assert fps(anim_h, sniper + "[1]") == "nil"
    assert fps(anim_h, "require('entity_db').entities.tower_wizard_lvl1.render.sprites[3]") == "nil"
    log = anim_h.log()
    assert "animations sniper 200%: 2 towers" in log and "animations kr1_tesla 300%: 0 towers" in log
    assert "animations archers" not in log  # unchanged towers are not logged


def test_back_to_100_restores_the_games_speed(anim_h):
    anim_h.lua("KRMOD.live.tower_anim = { sniper = 300 }; KRMOD.pollers.anim(KRMOD)")
    anim_h.lua("KRMOD.live.tower_anim = {}; KRMOD.pollers.anim(KRMOD)")
    assert fps(anim_h, "game.store.entities[7].render.sprites[3]") == "nil"
    assert fps(anim_h, "game.store.entities[8].render.sprites[3]") == "20"
    assert "animations sniper 100%: 2 towers" in anim_h.log()


def test_tower_built_from_a_sped_up_template_does_not_compound(anim_h):
    # towers in play are copies of their template, with the template's applied speed
    anim_h.lua(
        """KRMOD.live.tower_anim = { sniper = 200 }; KRMOD.pollers.anim(KRMOD)
      game.store.entities[10] = deepcopy(require('entity_db').entities.tower_sniper_lvl1)
      KRMOD.live.tower_anim = { sniper = 300 }; KRMOD.pollers.anim(KRMOD)"""
    )
    assert fps(anim_h, "game.store.entities[10].render.sprites[3]") == "90"


def test_live_file_change_reaches_towers_in_play(anim_h):
    anim_h.write_raw(
        "kr_mod_live.lua",
        "return { speed = 1, enemy_mult = 1, troop_delta = 0, tower_anim = { sniper = 150 } }",
    )
    anim_h.lua("NOW = 1; game:update(0.03)")
    assert fps(anim_h, "game.store.entities[7].render.sprites[5]") == "45"


def test_app_boxes_and_mod_towers_match(anim_h):
    keys = anim_h.lua(
        """local t = {}
      for key in pairs(dofile(KRMOD.base .. "/mods/kr_mod/anim.lua").TOWERS) do t[#t + 1] = key end
      table.sort(t); return table.concat(t, ",")"""
    )
    assert keys.split(",") == sorted(a.key for a in TOWER_ANIM.values())
