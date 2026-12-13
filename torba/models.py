"""Records returned by the local pesticide database."""

from __future__ import annotations

from dataclasses import dataclass, field

_RISK_LEVELS = frozenset({"HIGH", "MEDIUM", "LOW"})


@dataclass(frozen=True)
class Pesticide:
    """One active substance from ``data/pesticides.db``.

    Translated columns (``effects_ar``, ``safety_tip_fr``, and so on) live in
    ``translations`` so a newer database can add a language without a code change.
    """

    id: int
    name: str
    brand_names: str | None
    common_names: str | None
    risk: str | None
    effects: str | None
    alternative: str | None
    safety_tip: str | None
    banned_in_ma: str | None
    h_codes: str | None
    p_codes: str | None
    use_cases: str | None
    translations: dict[str, str] = field(default_factory=dict)

    @property
    def risk_level(self) -> str:
        level = (self.risk or "").strip().upper()
        if level in _RISK_LEVELS:
            return level
        return "UNKNOWN"

    @property
    def is_banned(self) -> bool:
        return (self.banned_in_ma or "").strip().upper() == "YES"

    def text(self, field_name: str, suffix: str) -> str | None:
        """Return the translated column, falling back to the English one."""
        if suffix:
            translated = self.translations.get(f"{field_name}{suffix}")
            if translated:
                return translated
        value = getattr(self, field_name, None)
        if isinstance(value, str) and value.strip():
            return value
        return None
