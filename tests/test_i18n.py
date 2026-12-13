"""Every language exposes the same labels."""

from torba.i18n import LANG_TEXT, soil_advice, soil_label


def test_languages_share_keys() -> None:
    key_sets = [set(copy) for copy in LANG_TEXT.values()]
    assert key_sets[0] == key_sets[1] == key_sets[2]


def test_samples_exist_in_each_language() -> None:
    for copy in LANG_TEXT.values():
        samples = copy["samples"]
        assert isinstance(samples, list)
        assert "chlorpyrifos" in samples


def test_soil_labels_fall_back_to_the_csv_name() -> None:
    assert soil_label("Français", "Dark brown") == "Brun foncé"
    assert soil_label("English", "Unknown") == "Unknown"
    assert "compost" in soil_advice("Français", "Brown", "fallback").lower()
    assert soil_advice("English", "Brown", "from the file") == "from the file"
