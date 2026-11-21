from kannada_speech_check.expected import expected
from kannada_speech_check.ipa import tokens
from kannada_speech_check.score import Item, edit_distance, load_items, score_item, tag


def test_notation_differences_are_not_errors():
    expected_tokens = ["a", "ʃ", "a", "tʰ", "a", "ɟ", "a", "c", "a", "v", "a", "r", "a"]
    assert tokens("ˈɐɕɐ t̪ʰa d͡ʒa tʃa ʋa ɾa") == expected_tokens


def test_doubled_continuant_is_long_but_doubled_stop_is_two_stops():
    assert tokens("ˈɐmmɐ") == ["a", "mː", "a"]
    assert tokens("ˈɐkkɐ") == ["a", "k", "k", "a"]
    assert tokens("ˈɐkːɐ") == ["a", "kː", "a"]


def test_aspiration_and_length_in_either_order():
    assert tokens("budʰːˈɐ") == tokens("budːʰɐ")


def test_diphthong_does_not_span_a_word_break():
    assert tokens("sˈaːviɾɐdɐ ˌipːɐ") == ["s", "aː", "v", "i", "r", "a", "d", "a", "i", "pː", "a"]


def test_approximant_r_is_an_error():
    assert edit_distance(expected("ಮರ"), tokens("mˈɐɹɐ")) == 1
    assert edit_distance(expected("ಮರ"), tokens("mˈɐɾɐ")) == 0


def test_alternatives_accept_either_reading():
    assert edit_distance(expected("ಫಲ"), tokens("pʰɐlɐ")) == 0
    assert edit_distance(expected("ಫಲ"), tokens("fɐlɐ")) == 0


def test_word_split_counts_as_wrong():
    item = Item("ಕಾರ್‍ಯ", "words", "ಕಾರ್‍ಯ", ["ಕಾರ್‍ಯ"])
    assert not score_item(item, "kˈaːɾ jˈɐ", "").correct
    assert score_item(item, "kˈaːɾjɐ", "").correct


def test_best_of_several_readings():
    item = Item("101", "numbers", "101", ["ನೂರ ಒಂದು", "ನೂರಾ ಒಂದು"])
    assert score_item(item, "nˌuːɾaː ˈondu", "").correct


def test_tags_come_from_patterns():
    assert {"geminate", "cluster", "final_short_vowel"} <= set(tag("ಹತ್ತು", ["ಹತ್ತು"]))
    assert "anusvara_velar" in tag("ಅಂಗಡಿ", ["ಅಂಗಡಿ"])
    assert "zwj" in tag("ಕಾರ್‍ಯ", ["ಕಾರ್‍ಯ"])


def test_test_list_loads_and_has_expected_phonemes():
    items = load_items()
    sets = {s: [i for i in items if i.set == s] for s in ("words", "sentences", "numbers")}
    assert len(sets["words"]) >= 500
    assert len(sets["sentences"]) == 50
    assert len({i.id for i in items}) == len(items)
    for item in items:
        for reading in item.readings:
            assert expected(reading), item.id
