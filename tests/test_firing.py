"""The firing-speed notes and Animation speed boxes name real cards and stat rows of the game."""
import pytest

from krmod.gamedata.firing import FIELD_NOTES, TOWER_ANIM, field_note
from krmod.gameload import load_game
from krmod.model.rows import build_rows


@pytest.fixture(scope="module")
def card_rows(game_paths):
    tree, index = load_game(game_paths)
    return {
        c.id: {r.id for r in build_rows(c, index.paths_of(c.id), tree)}
        for c in index.cards("Towers")
    }


def test_every_note_names_a_row_of_its_card(card_rows):
    missing = [
        (card, row)
        for card, notes in FIELD_NOTES.items()
        for row in notes
        if row not in card_rows.get(card, set())
    ]
    assert missing == []


def test_every_animation_box_is_on_a_tower_card(card_rows):
    assert set(TOWER_ANIM) <= set(card_rows)


def test_info_box_cooldown_noted_on_tower_cards_only():
    assert "No effect" in field_note("towers/archers", "stats.cooldown")
    assert field_note("heroes/hero_gerald", "stats.cooldown") is None
