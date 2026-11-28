"""What sets each tower's firing speed, read from the game's tower scripts (v1.01.008): the
towers whose shots wait for their attack animations (the Animation speed box, see
mod_template/kr_mod/anim.lua) and short notes under the stat rows that change, or look like they
change, how often a tower fires. Times are at the game's default values."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class TowerAnim:
    key: str  # tower_anim key; anim.lua's M.TOWERS key
    hint: str


# Card id -> its Animation speed box. Only towers whose script waits for an attack animation
# before the next shot; on the others the shot comes on a timer and faster animations would
# only change the look (Scholar Mage, Light Priestess, Barbarian Hall, Holy Order).
TOWER_ANIM: dict[str, TowerAnim] = {
    "towers/sniper": TowerAnim(
        "sniper",
        "Plays the shooter's animations faster: raising the gun, aiming, firing and reloading, "
        "about 3 seconds of every shot that no value below changes. With Cooldown and Crosshair "
        "time at their lowest, a shot takes about 3.1 seconds at 100%, 1.6 at 200% and 1.1 at 300%.",
    ),
    "towers/archers": TowerAnim(
        "archers",
        "Each archer needs its 0.93 second shooting animation before it can shoot again, and the "
        "archers take turns. That limits the tower once Cooldown is low (below 0.93 s at level 1, "
        "0.23 s at level 4). 200% halves it.",
    ),
    "towers/ranger": TowerAnim(
        "ranger",
        "The 0.73 second shooting animation limits the tower once Cooldown is below it. At 200% "
        "it takes 0.37 seconds.",
    ),
    "towers/crossbows": TowerAnim(
        "crossbows",
        "Each volley waits for its 1.4 second shooting animation, and Cooldown only starts after "
        "it. At 200% a volley cycle drops from about 2 to 1.5 seconds; above about 160% the 3 bolts "
        "themselves (0.9 s) set the pace.",
    ),
    "towers/catapult": TowerAnim(
        "catapult",
        "Turning, throwing and reloading take about 5 seconds per shot, more than Cooldown. At "
        "200% they take about 2.6 to 3.5 seconds.",
    ),
    "towers/culverine": TowerAnim(
        "culverine",
        "The 3 second firing animation sets the pace, not Cooldown. At 200% a shot takes about "
        "1.5 seconds.",
    ),
    "towers/forger": TowerAnim(
        "forger",
        "Reloading and attacking take about 2.3 seconds per orb. At 200% about 1.3; gains stop "
        "around 170%.",
    ),
    "towers/alchemist": TowerAnim(
        "alchemist",
        "Throwing and reloading take about 2.8 seconds before each Cooldown. Above about 150% "
        "little changes (about 1.9 seconds), as a fixed reload time takes over.",
    ),
    "towers/tree": TowerAnim(
        "tree",
        "Only matters once Cooldown is below about 1.2 seconds: the 2.2 second attack animation "
        "then sets the pace (about 1.1 seconds at 200%).",
    ),
    "towers/sunray_master": TowerAnim(
        "sunray_master",
        "Rapid fire: a shot every 0.27 seconds, set by the animation; at 200% every 0.2 seconds "
        "(then Cooldown limits it). Beam: about 4.4 seconds per beam, about 3 at 200%.",
    ),
    "towers/kr1/archers": TowerAnim(
        "kr1_archers",
        "The shooting animation (0.73 s at level 1, 0.5 s at level 3) is the fastest pace; it "
        "already equals Cooldown at levels 2 and 3. Lower Cooldown too to gain from this.",
    ),
    "towers/kr1/ranger": TowerAnim(
        "kr1_ranger",
        "The 0.4 second shooting animation equals Cooldown. Lower Cooldown too: at 200% the "
        "fastest pace is about 0.27 seconds.",
    ),
    "towers/kr1/musketeers": TowerAnim(
        "kr1_musketeers",
        "The 1 second shooting animation limits the tower once Cooldown is below 1 second; at "
        "200% the fastest pace is about 0.53 seconds.",
    ),
    "towers/kr1/engineers": TowerAnim(
        "kr1_engineers",
        "Only matters once Cooldown is below about 1.2 seconds, the length of the shooting "
        "animation.",
    ),
    "towers/kr1/bfg": TowerAnim(
        "kr1_bfg",
        "Only matters once Cooldown is below about 1 second, the length of the shooting animation.",
    ),
    "towers/kr1/tesla": TowerAnim(
        "kr1_tesla",
        "Only matters once Cooldown is below about 2.1 seconds. The bolt itself always takes 1.6 "
        "seconds to charge, so the gain is small.",
    ),
    "towers/kr1/mages": TowerAnim(
        "kr1_mages",
        "Only matters once Cooldown is below about 0.67 seconds, the length of the shooting "
        "animation.",
    ),
    "towers/kr1/arcane": TowerAnim(
        "kr1_arcane",
        "Only matters once Cooldown is below about 1.4 seconds, the length of the shooting "
        "animation.",
    ),
    "towers/kr1/sorcerer": TowerAnim(
        "kr1_sorcerer",
        "Only matters once Cooldown is below about 1.1 seconds, the length of the shooting "
        "animation.",
    ),
}

_NO_EFFECT = "No effect on firing speed."

# Card id -> stat row id -> note shown under the row's name.
FIELD_NOTES: dict[str, dict[str, str]] = {
    "towers/sniper": {
        "basic_attack.cooldown": "Time from one aim to the next. The rest between shots is this "
        "minus Crosshair time, so lower both.",
        "basic_attack.crosshair_time": "How long the shooter holds his aim before he fires.",
        "basic_attack.crosshair_duration": "No effect: the game replaces this value.",
        "skill_a.cd_red_factor": "After a kill, the next shot comes sooner by this share of "
        "Cooldown.",
        "ultimate.time_between_shots": "Gap between the ultimate's 3 quick shots.",
    },
    "towers/archers": {
        "basic_attack.cooldown": "Time between shots of the whole tower; the archers take turns. "
        "Each archer still needs 0.93 s per shot.",
        "ultimate.attack_cd": "Time between shots while Arrow Frenzy is active.",
        "ultimate.duration": "How long Arrow Frenzy's fast shooting lasts.",
    },
    "towers/ranger": {
        "basic_attack.cooldown": "Time between shots. The 0.73 s shooting animation is the "
        "fastest pace.",
    },
    "towers/crossbows": {
        "basic_attack.cooldown": "Pause between volleys of 3 bolts, counted after the 1.4 s "
        "shooting animation ends.",
        "skill_a.attack_cooldown": "Pause between shots while Corrupt Frenzy is active.",
        "skill_a.time_between_shots": "Gap between the bolts of one shot during Corrupt Frenzy.",
    },
    "towers/catapult": {
        "basic_attack.cooldown": "Shortest time between shots. The throw itself takes about 5 s, "
        "so lower values change nothing without faster animations.",
        "shared_min_cooldown": "No effect: this tower never uses it.",
    },
    "towers/culverine": {
        "basic_attack.cooldown": "Time between shots, but the firing animation already takes 3 s: "
        "only values above 3 change anything.",
        "shared_min_cooldown": "No effect: this tower never uses it.",
    },
    "towers/forger": {
        "basic_attack.cooldown": "Pause after each volley before the next reload. Reloading and "
        "attacking add about 2.3 s.",
        "shared_min_cooldown": "No effect: this tower never uses it.",
    },
    "towers/wizard": {
        "basic_attack.cooldown": "Time between volleys of 2 bolts. Lower Shared min cooldown too, "
        "or it keeps the old pace.",
        "shared_min_cooldown": "Shortest gap between any two attacks of this tower, skills too. "
        "Works as a floor under Cooldown.",
    },
    "towers/light_priestess": {
        "basic_attack.cooldown": "Pause after each bolt before the next cast. Each cast adds 0.33 s.",
        "passive.duration": _NO_EFFECT,
    },
    "towers/sunray_master": {
        "rapid_fire_attack.cooldown": "Pause after each rapid shot. The 0.27 s shot animation is "
        "the fastest pace.",
        "rapid_fire_attack.number_of_attacks": "No effect: the game never reads it.",
        "beam_attack.cooldown": "Pause between beams, after the beam and the gem rebuild (about "
        "3.9 s).",
        "beam_attack.duration": "How long the beam stays on; added to every beam.",
        "beam_attack.cycle_time": "How often the beam hurts enemies. " + _NO_EFFECT,
    },
    "towers/alchemist": {
        "basic_attack.cooldown": "Pause after throwing and reloading before the next flask. Those "
        "take about 2.8 s.",
        "basic_attack.cycle_time": "How often the puddle hurts enemies. " + _NO_EFFECT,
        "basic_attack.duration": "How long the puddle stays. " + _NO_EFFECT,
    },
    "towers/tree": {
        "basic_attack.cooldown": "Time from one root hit to the next attack. The 1 s wind-up "
        "comes on top.",
    },
    "towers/upgrades": {
        "archers.l3b.attack_speed_factor": "Multiplies Cooldown of Archer Garrison, Elven Elite "
        "Ranger, Cursed Crossbows and Sentry Watchtower. 0.9 = 10% faster.",
        "archers.l3b.s_attack_speed_factor": "Only the number in the upgrade's text. " + _NO_EFFECT,
        "artillery.l3a.attack_speed_factor": "Multiplies Cooldown of Royal Catapult, Ironbark "
        "Treant and Alchemist Shack (not Dwarven Culverin). 0.9 = 10% faster.",
        "artillery.l3a.s_attack_speed_factor": "Only the number in the upgrade's text. " + _NO_EFFECT,
    },
    "towers/kr1/archers": {
        "basic_attack.cooldown": "Time between shots, but never faster than the shooting animation "
        "(0.5 to 0.73 s).",
    },
    "towers/kr1/ranger": {
        "basic_attack.cooldown": "Time between shots, but never faster than the 0.4 s shooting "
        "animation.",
        "thorn.aura.cooldown": "Time between thorn casts; separate from the arrows.",
    },
    "towers/kr1/musketeers": {
        "basic_attack.cooldown": "Time between shots, but never faster than the 1 s shooting "
        "animation.",
        "sniper.shoot_time": "How long the Sniper shot aims. No effect on normal shots.",
    },
    "towers/kr1/engineers": {
        "basic_attack.cooldown": "Time between shots. Below about 1.2 s the shooting animation "
        "sets the pace.",
    },
    "towers/kr1/bfg": {
        "basic_attack.cooldown": "Time between shots, also the shortest gap before a cluster bomb. "
        "Below about 1 s the animation sets the pace.",
        "missile.cooldown_flying": "How often the missile fires; separate from the normal shots.",
        "missile.cooldown_mixed": "How often the missile fires; separate from the normal shots.",
    },
    "towers/kr1/tesla": {
        "basic_attack.cooldown": "Time between bolts. Below about 2.1 s the shooting animation "
        "sets the pace.",
    },
    "towers/kr1/mages": {
        "basic_attack.cooldown": "Time between shots. Below about 0.67 s the shooting animation "
        "sets the pace.",
    },
    "towers/kr1/arcane": {
        "basic_attack.cooldown": "Time between rays, and the shortest gap between any two attacks. "
        "Below 1.4 s the animation sets the pace.",
        "disintegrate.s1_cooldown_base": "No effect: the game never reads it.",
        "disintegrate.s2_cooldown_base": "No effect: the game never reads it.",
    },
    "towers/kr1/sorcerer": {
        "basic_attack.cooldown": "Time between bolts, and the shortest gap between any two attacks. "
        "Below about 1.1 s the animation sets the pace.",
        "polymorph.s1_cooldown_base": "No effect: the game never reads it.",
        "polymorph.s2_cooldown_base": "No effect: the game never reads it.",
    },
    "towers/kr1/barbarians": {
        "throwing.cooldown": "Wait between axe throws of each barbarian; the game adds 0.2 s.",
    },
    "towers/kr1/paladins": {
        "healing.cooldown": "Wait between self-heals of each paladin.",
        "healing.min_health_factor": "A paladin heals only below this share of its health.",
    },
}

# Rows with the same meaning on every tower card.
_TOWER_NOTES = {
    "stats.cooldown": "Only a number for the tower's info box. " + _NO_EFFECT,
}


def field_note(card_id: str, row_id: str) -> str | None:
    """The firing-speed note under a stat row, or None."""
    note = FIELD_NOTES.get(card_id, {}).get(row_id)
    if note is None and card_id.startswith("towers/"):
        note = _TOWER_NOTES.get(row_id)
    return note
