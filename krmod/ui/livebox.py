"""Live number boxes for the Enemies multiplier, the Troops soldier count, the Gaps between
groups of a wave and the Sentry Watchtower's animation speed."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from nicegui import ui

from krmod.model.stepping import (
    clamp_anim,
    clamp_gap,
    clamp_troop,
    parse_number,
    snap_enemy,
    step_anim,
    step_enemy,
    step_gap,
    step_troop,
)
from krmod.profiles import ProfileError
from krmod.state import AppState
from krmod.ui.spinbox import SpinBox


@dataclass(frozen=True)
class _Field:
    label: str
    show: Callable[[float], str]  # box text for a value
    snap: Callable[[float], float]  # typed number -> allowed value
    step: Callable[[float, int, bool], float]  # (current, direction, shift) -> next value
    percent: bool = False  # typed text may end in "%"
    # A per-tower map (tower key -> value); a missing key means `default`.
    keyed: bool = False
    default: float = 0


_FIELDS = {
    "enemy_mult": _Field("Enemies x", lambda v: f"{v:g}", snap_enemy, step_enemy),
    "troop_delta": _Field(
        "Troops", lambda v: f"{int(v):+d}" if v else "0", clamp_troop, step_troop
    ),
    "group_gap": _Field("Gaps", lambda v: f"{int(v)}%", clamp_gap, step_gap, percent=True),
    "tower_anim": _Field(
        "Animation speed", lambda v: f"{int(v)}%", clamp_anim, step_anim, percent=True,
        keyed=True, default=100,
    ),
}


def format_live(field: str, value: float) -> str:
    """Box text: "0.25", "1", "100" for Enemies; "0", "+2", "-1" for Troops; "100%" for Gaps
    and Animation speed."""
    return _FIELDS[field].show(value)


class LiveBox:
    """A label and a SpinBox bound to one live setting of the active profile (for a per-tower
    field, the entry of `key`).

    The state is the source of truth: every accepted value goes through state.set_live (which
    validates and saves), then on_refresh runs. Rejected text is reported and reverted.
    """

    def __init__(
        self,
        state: AppState,
        field: str,
        marker: str,
        on_refresh: Callable[[], None],
        *,
        dark: bool = False,
        key: str | None = None,
    ) -> None:
        if field not in _FIELDS:
            raise ValueError(f"unknown live field {field!r}")
        self.state = state
        self.field = field
        self._spec = _FIELDS[field]
        if self._spec.keyed != (key is not None):
            raise ValueError(f"live field {field!r} {'needs' if self._spec.keyed else 'takes no'} key")
        self.key = key
        self.on_refresh = on_refresh
        label_classes = "text-xs font-mono whitespace-nowrap " + (
            "text-slate-300" if dark else "font-semibold text-slate-700"
        )
        with ui.row().classes("items-center gap-1 flex-nowrap"):
            self.label = ui.label(self._spec.label).classes(label_classes)
            self.box = SpinBox(
                self._shown(),
                on_commit=self._on_commit,
                on_step=self._on_step,
                marker=marker,
                classes="w-20",
                dark=dark,
            )

    def _current(self) -> float:
        value = getattr(self.state.profile.live, self.field)
        if self.key is not None:
            return value.get(self.key, self._spec.default)
        return value

    def _shown(self) -> str:
        return format_live(self.field, self._current())

    def refresh(self) -> None:
        """Re-read the value from the state (profile switch, other control, undo)."""
        self.box.set_text(self._shown())

    def _on_commit(self, text: str) -> None:
        if self._spec.percent and isinstance(text, str) and text.strip().endswith("%"):
            text = text.strip()[:-1]
        try:
            typed = parse_number(text)
        except ValueError as exc:
            ui.notify(str(exc), color="negative")
            self.refresh()
            return
        self._save(self._spec.snap(typed))

    def _on_step(self, direction: int, shift: bool) -> None:
        self._save(self._spec.step(self._current(), direction, shift))

    def _save(self, value: float) -> None:
        if value == self._current():
            self.refresh()
            return
        try:
            if self.key is not None:
                entries = dict(getattr(self.state.profile.live, self.field))
                entries.pop(self.key, None)
                if value != self._spec.default:
                    entries[self.key] = value
                self.state.set_live(**{self.field: entries})
            else:
                self.state.set_live(**{self.field: value})
        except ProfileError as exc:
            ui.notify(str(exc), color="negative")
            self.refresh()
            return
        self.refresh()
        self.on_refresh()
