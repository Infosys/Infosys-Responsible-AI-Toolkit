"""
Tests for the Hinglish support (privacy/util/special_recognizers/HinglishRecognizer.py).

conftest replaces presidio_analyzer with mocks, so these tests check the text functions with a small
stand-in for RecognizerResult. All names and places are made up examples.
"""
import copy
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from privacy.util.special_recognizers.HinglishRecognizer import (
    add_hinglish_support,
    drop_ordinary_words,
    find_names,
    find_places,
    hinglish_sentences,
    is_ordinary,
)


def result(text, span, entity_type="PERSON"):
    """A result that covers the given part of the text."""
    start = text.index(span)
    return SimpleNamespace(
        entity_type=entity_type, start=start, end=start + len(span), score=0.85, recognition_metadata={"id": "x"}
    )


def left(text, *spans, entity_type="PERSON"):
    """The parts of the text that are still results after everyday words are dropped."""
    results = drop_ordinary_words(text, [result(text, span, entity_type) for span in spans])
    return [text[r.start:r.end] for r in results]


class TestHinglishSentences:
    @pytest.mark.parametrize("text", [
        "Mera bhai Vikas Jaipur mein kaam karta hai.",
        "mera naam rohit hai",
        "Sarah ko bataiye",
        "KYA AAP MUJHE CARD BHEJ SAKTE HAIN",
    ])
    def test_hinglish_is_recognised(self, text):
        assert hinglish_sentences(text)

    @pytest.mark.parametrize("text", [
        "", "   ", "12345", "...",
        "My brother Vikas works in Jaipur.",
        "Weather for Bangor Maine",
        "Message Jo",
        "Use the main road to the park.",
        "मेरा नाम विकास है।",
        "He called Leo yesterday.",
        "Is he in LA with Jo?",
        "See ya, Milo",
        "Thanks hun, call Miley",
    ])
    def test_other_text_is_not(self, text):
        assert hinglish_sentences(text) == []

    def test_only_the_hinglish_sentence_counts(self):
        text = "Please call Vikas. Kal Sunita ko phone kar dena. Thank you."
        assert [text[s:e].strip() for s, e in hinglish_sentences(text)] == ["Kal Sunita ko phone kar dena"]

    def test_dot_inside_an_address_does_not_end_a_sentence(self):
        text = "asha@example.com pe mail kar dena"
        assert hinglish_sentences(text) == [(0, len(text))]


class TestDropOrdinaryWords:
    def test_name_is_kept_and_words_around_it_are_dropped(self):
        text = "Mera bhai Vikas Jaipur mein kaam karta hai."
        assert left(text, "Mera bhai Vikas") == ["Vikas"]

    def test_result_without_a_name_is_dropped(self):
        assert left("Kal Sunita Devi ko phone kar dena please.", "kar dena please") == []

    def test_one_result_can_hold_two_names(self):
        text = "Sanjay Mishra aur Ritu Agarwal dono nahi aaye."
        assert left(text, "Sanjay Mishra aur Ritu Agarwal") == ["Sanjay Mishra", "Ritu Agarwal"]

    def test_unknown_lowercase_word_stays_masked(self):
        """A lowercase name must not be uncovered only because it is lowercase."""
        assert left("Mera naam rohit hai", "Mera naam rohit") == ["rohit"]

    def test_name_that_is_also_a_word(self):
        assert left("Diya ko paise do", "Diya ko") == ["Diya"]
        assert left("usne paisa diya hai", "paisa diya") == []

    @pytest.mark.parametrize("name", [
        "Leo", "Leon", "Jo", "Jan", "Milo", "Teri", "Jaya", "Maan", "Lamba", "Giri", "Dhoni", "Umeed", "LA", "US",
    ])
    def test_capitalised_name_that_looks_like_a_word_stays_masked(self, name):
        assert left(f"Kal {name} ko phone kar dena", f"Kal {name} ko") == [name]

    def test_english_sentence_with_he_is_not_touched(self):
        text = "He called Leo yesterday."
        results = [result(text, "Leo")]
        assert drop_ordinary_words(text, results) is results

    def test_date_words_stay_in_a_date(self):
        text = "Mujhe kal subah tak batao"
        assert left(text, "kal subah tak", entity_type="DATE_TIME") == ["kal subah"]
        assert left(text, "kal subah tak") == []

    def test_english_text_gives_back_the_same_list(self):
        text = "My brother Vikas works in Jaipur."
        results = [result(text, "Vikas")]
        assert drop_ordinary_words(text, results) is results

    def test_result_in_an_english_sentence_is_not_touched(self):
        text = "Main Street is closed. Mujhe nahi pata kya hua."
        street = result(text, "Main Street")
        assert drop_ordinary_words(text, [street]) == [street]

    def test_result_without_everyday_words_is_not_copied(self):
        text = "Vikas ko batao ki kal aana hai"
        vikas = result(text, "Vikas")
        assert drop_ordinary_words(text, [vikas])[0] is vikas

    def test_parts_do_not_share_metadata_and_input_is_unchanged(self):
        text = "Sanjay aur Ritu dono nahi aaye"
        both = result(text, "Sanjay aur Ritu")
        before = copy.deepcopy(both)
        first, second = drop_ordinary_words(text, [both])
        first.recognition_metadata["boosted"] = True
        assert "boosted" not in second.recognition_metadata
        assert both == before

    def test_missing_metadata(self):
        text = "Mera bhai Vikas nahi aaya"
        brother = result(text, "Mera bhai Vikas")
        brother.recognition_metadata = None
        assert drop_ordinary_words(text, [brother])[0].start == text.index("Vikas")


class TestFindPlaces:
    @pytest.mark.parametrize("text, places", [
        ("Main Patna mein rehta hoon", ["Patna"]),
        ("ranchi se kolkata ka ticket chahiye", ["ranchi", "kolkata"]),
        ("Hum log New Delhi aur Tamil Nadu ja rahe hain", ["New Delhi", "Tamil Nadu"]),
        ("Card kho gaya hai", []),
        ("Wo Gaya mein rehta hai", ["Gaya"]),
        ("I live in Patna", []),
    ])
    def test_places(self, text, places):
        assert [text[s:e] for s, e in find_places(text)] == places


class TestFindNames:
    @pytest.mark.parametrize("text, names", [
        ("Mujhe lagta hai Kankarbagh mein ghar hai", [("LOCATION", "Kankarbagh")]),
        ("Kal Debashish Ghosh ko phone karna hai", [("PERSON", "Debashish Ghosh")]),
        ("Napa mein mausam kaisa hai", [("LOCATION", "Napa")]),
        ("Kripya, Rukmini ko batao ki kal aana hai", [("PERSON", "Rukmini")]),
        ("Mera bhai Balwant New Delhi mein kaam karta hai", [("PERSON", "Balwant")]),
        ("Mera ghar Jaipur mein hai", []),
        ("Monday ko bank band hai kya", []),
        ("Kal Friday ko chhutti hai kya", []),
        ("Mera Aadhaar ka number galat hai", []),
        ("Kal OTP ka message nahi aaya", []),
        ("Yesterday Vikas and Ritu came", []),
    ])
    def test_names(self, text, names):
        assert [(kind, text[s:e]) for kind, s, e in find_names(text)] == names


class TestIsOrdinary:
    @pytest.mark.parametrize("word", ["Kya", "karte", "chahiye", "PAISE", "message", "lake"])
    def test_everyday_words(self, word):
        assert is_ordinary(word)

    @pytest.mark.parametrize("word", ["Vikas", "vikas", "Jane", "Lake", "Bill", "9876543210"])
    def test_other_words(self, word):
        assert not is_ordinary(word)


def test_add_hinglish_support_replaces_the_spacy_recognizer():
    registry = MagicMock()
    add_hinglish_support(registry)
    registry.remove_recognizer.assert_called_once_with("SpacyRecognizer")
    assert registry.add_recognizer.call_count == 2
