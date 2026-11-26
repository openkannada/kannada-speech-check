import unicodedata

import pytest

from kannada_speech_check.expected import expected, render


@pytest.mark.parametrize(
    ("word", "ipa"),
    [
        ("ಮನೆ", "mane"),
        ("ಕಮಲ", "kamala"),
        ("ಬಸ್", "bas"),
        ("ಅಕ್ಕ", "akːa"),
        ("ಹತ್ತು", "hatːu"),
        ("ಅಮ್ಮ", "amːa"),
        ("ಬುದ್ಧ", "budːʰa"),
        ("ವಿಚ್ಛೇದನ", "vicːʰeːdana"),
        ("ಅಂಗಡಿ", "aŋɡaɖi"),
        ("ಪಂಚ", "paɲca"),
        ("ಮಂಟಪ", "maɳʈapa"),
        ("ಅಂತ", "anta"),
        ("ಕಂಬ", "kamba"),
        ("ಸಂಸಾರ", "samsaːra"),
        ("ಕಲಾಂ", "kalaːm"),
        ("ದುಃಖ", "duhkʰa"),
        ("ಕೃಷಿ", "kruʂi"),
        ("ಋಷಿ", "ruʂi"),
        ("ಕರ್ನಾಟಕ", "karnaːʈaka"),
        ("ಶಾಲೆ", "ʃaːle"),
        ("ಜ಼ಮೀನ್", "zamiːn"),
        ("ಕೈ", "kai"),
        ("ಔಷಧಿ", "auʂadʰi"),
    ],
)
def test_expected_from_spelling(word, ipa):
    assert render(expected(word)) == ipa


def test_alternatives_are_kept():
    assert render(expected("ಆಫೀಸ್")) == "aː(pʰ|f)iːs"
    assert render(expected("ಬಾೞ್")) == "baː(ɭ|ɻ)"


def test_joiners_do_not_change_the_sound():
    assert expected("ಕಾರ್‍ಯ") == expected("ಕಾರ್ಯ")
    assert expected("ವೆಬ್‌ಸೈಟ್") == expected("ವೆಬ್ಸೈಟ್")


def test_decomposed_vowel_signs_read_like_composed():
    for word in ("ಕೊಡು", "ಹೋಗು", "ಕೈ", "ಕೀಲಿ"):
        assert expected(unicodedata.normalize("NFD", word)) == expected(word)


def test_vowel_sign_with_two_phonemes_is_two_segments():
    assert [str(s) for s in expected("ಕೃ")] == ["k", "r", "u"]


def test_geminates_do_not_join_across_words():
    assert render(expected("ನನ್ ನಮ್ಮ")) == "nannamːa"


def test_punctuation_and_digits_are_skipped():
    assert render(expected("ಮನೆ, 25.")) == "mane"


def test_unknown_kannada_character_is_reported():
    with pytest.raises(ValueError, match="no rule"):
        expected("ೱ")
