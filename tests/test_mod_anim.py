import pytest

# A Sentry Watchtower like the game's: the shooter is sprites 3 (bottom) and 5 (top), and the
# sprites have no fps of their own (the game's 30). Sprite 1 is the terrain.
SNIPER = """
local function sniper(fps)
  local sprites = {}
  for i = 1, 6 do sprites[i] = { name = "idle" } end
  sprites[3].fps = fps
  sprites[5].fps = fps
  return { tower = { type = "sniper" }, render = { sprites = sprites, bottom_sid = 3, top_sid = 5 } }
end
function deepcopy(t)
  if type(t) ~= "table" then return t end
  local c = {}
  for k, v in pairs(t) do c[k] = deepcopy(v) end
  return c
end
local E = require("entity_db")
E.entities.tower_sniper_lvl1 = sniper(nil)
E.entities.tower_archers_lvl1 = deepcopy(E.entities.tower_sniper_lvl1)
E.entities.tower_archers_lvl1.tower.type = "archers"
game.store.entities[7] = sniper(nil)
game.store.entities[8] = sniper(20)
game.store.entities[9] = { hp = 1 }
"""


def fps(h, expr):
    return h.lua(f"return tostring({expr}.fps)")


@pytest.fixture
def anim_h(harness):
    harness.lua("BAL = {}")
    harness.write_data([])
    harness.run_level()
    harness.lua(SNIPER)
    yield harness


def test_shooter_sprites_of_watchtowers_follow_the_setting(anim_h):
    anim_h.lua("KRMOD.live.sniper_anim = 200; KRMOD.pollers.anim(KRMOD)")
    template = "require('entity_db').entities.tower_sniper_lvl1.render.sprites"
    assert fps(anim_h, template + "[3]") == "60" and fps(anim_h, template + "[5]") == "60"
    assert fps(anim_h, "game.store.entities[7].render.sprites[3]") == "60"
    assert fps(anim_h, "game.store.entities[8].render.sprites[5]") == "40"  # 200% of its own 20
    # the terrain sprite and other towers keep the game's speed
    assert fps(anim_h, template + "[1]") == "nil"
    assert fps(anim_h, "require('entity_db').entities.tower_archers_lvl1.render.sprites[3]") == "nil"
    assert "watchtower animations 200%: 2 towers" in anim_h.log()


def test_back_to_100_restores_the_games_speed(anim_h):
    anim_h.lua("KRMOD.live.sniper_anim = 300; KRMOD.pollers.anim(KRMOD)")
    anim_h.lua("KRMOD.live.sniper_anim = 100; KRMOD.pollers.anim(KRMOD)")
    assert fps(anim_h, "game.store.entities[7].render.sprites[3]") == "nil"
    assert fps(anim_h, "game.store.entities[8].render.sprites[3]") == "20"


def test_tower_built_from_a_sped_up_template_does_not_compound(anim_h):
    # towers in play are copies of their template, with the template's applied speed
    anim_h.lua(
        """KRMOD.live.sniper_anim = 200; KRMOD.pollers.anim(KRMOD)
      game.store.entities[10] = deepcopy(require('entity_db').entities.tower_sniper_lvl1)
      KRMOD.live.sniper_anim = 300; KRMOD.pollers.anim(KRMOD)"""
    )
    assert fps(anim_h, "game.store.entities[10].render.sprites[3]") == "90"


def test_live_file_change_reaches_towers_in_play(anim_h):
    anim_h.write_raw(
        "kr_mod_live.lua", "return { speed = 1, enemy_mult = 1, troop_delta = 0, sniper_anim = 150 }"
    )
    anim_h.lua("NOW = 1; game:update(0.03)")
    assert fps(anim_h, "game.store.entities[7].render.sprites[5]") == "45"
