"""H/P phrases and hazard symbols."""

from torba.hazards import pictograms_for, translate_h, translate_h_phrases, translate_p_phrases


def test_combined_p_code_stays_one_phrase() -> None:
    phrases = translate_p_phrases("P301+P310,P280", "Français")
    assert len(phrases) == 2
    assert "INGESTION" in phrases[0]
    assert phrases[1].startswith("Porter")


def test_unknown_code_is_kept() -> None:
    assert translate_h_phrases("H999", "English") == ["H999"]
    assert translate_h(None) == ""
    assert translate_h("nan") == ""


def test_h_codes_map_to_distinct_pictograms() -> None:
    symbols = pictograms_for("H300,H311,H315,H410")
    assert [symbol.code for symbol in symbols] == ["acute", "irritant", "environment"]
    assert symbols[0].label("العربية") == "سمية حادة"


def test_french_hazard_sentence() -> None:
    assert "Toxique en cas d'ingestion" in translate_h("H301", "Français")
