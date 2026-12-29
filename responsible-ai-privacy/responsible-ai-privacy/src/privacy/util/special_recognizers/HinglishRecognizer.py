'''
MIT license https://opensource.org/licenses/MIT Copyright 2024 Infosys Ltd

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
'''
"""
Hinglish (Hindi typed in Latin letters) support for the privacy analyzers.

The English spaCy model does not know Hindi words. It takes many of them for names, so
"Kal Sunita Devi ko phone kar dena" loses nearly every word, and it misses places such as
"Patna mein". The recognizers here work sentence by sentence and leave every sentence that
is not Hinglish exactly as it was.
"""
import bisect
import copy
import re

from faker.providers.address.en_IN import Provider as IndianAddress
from presidio_analyzer import EntityRecognizer, RecognizerResult
from presidio_analyzer.predefined_recognizers.spacy_recognizer import SpacyRecognizer

from privacy.util.special_recognizers.hinglish_words import (
    DATE_WORDS,
    LOAN_WORDS,
    MARKER_WORDS,
    NAME_LIKE_WORDS,
    ORDINARY_WORDS,
    WEAK_MARKER_WORDS,
)

WORD = re.compile(r"[^\s.,!?;:()\[\]{}<>\"'/|]+")
SENTENCE = re.compile(r"[^.!?\n]+(?:[.!?](?=\S)[^.!?\n]*)*")

# A sentence is Hinglish with two different marker words that make up at least this share of it,
# or with one marker word if the sentence is short.
MIN_MARKER_SHARE = 0.15
SHORT_SENTENCE = 6

# Cities and states that are also everyday words or first names.
NOT_PLACES = {"anand", "bally", "mango", "sagar"}
PLACES_ONLY_CAPITALISED = {"guna", "loni", "mau", "orai", "pali", "rewa", "salem", "goa"}
PLACE = re.compile(
    r"(?<!\w)(?:%s)(?!\w)" % "|".join(
        sorted(
            (re.escape(place.strip()) for place in {*IndianAddress.cities, *IndianAddress.states}
             if place.strip().lower() not in NOT_PLACES),
            key=len, reverse=True,
        )
    ),
    re.IGNORECASE,
)

# Hindi puts these after a name or a place: "Vikas ko", "Jaipur mein". A name can also stand right before
# a known place: "Vikas Jaipur mein".
AFTER_PLACE = {"mein", "mei", "me", "tak"}
AFTER_NAME = {"ko", "ne", "ji", "ka", "ki", "ke", "se", "aur", "ya", "par", "pe", "wala", "wale", "wali"}
# Capitalised words that are not personal details.
NOT_NAMES = set(
    "monday tuesday wednesday thursday friday saturday sunday january february march april may june july "
    "august september october november december aadhaar aadhar hindi english google facebook instagram amazon".split()
)

PLACE_SCORE = 0.85
NAME_SCORE = 0.6


def hinglish_sentences(text):
    """Return the (start, end) of every Hinglish sentence in the text."""
    sentences = []
    for sentence in SENTENCE.finditer(text):
        words = [word for word in WORD.findall(sentence.group().lower()) if not word.isdigit()]
        markers = [word for word in words if word in MARKER_WORDS]
        if not set(markers) - WEAK_MARKER_WORDS:
            continue
        clearly_hinglish = len(set(markers)) >= 2 and len(markers) / len(words) >= MIN_MARKER_SHARE
        if clearly_hinglish or len(words) <= SHORT_SENTENCE:
            sentences.append(sentence.span())
    return sentences


def is_ordinary(word, entity_type="PERSON"):
    """True if the word is an everyday Hinglish word and not part of a name, a place or a date."""
    lower = word.lower()
    if entity_type == "DATE_TIME" and lower in DATE_WORDS:
        return False
    if lower in NAME_LIKE_WORDS or lower in LOAN_WORDS:
        return word == lower
    return lower in ORDINARY_WORDS


def drop_ordinary_words(text, results):
    """
    Cut everyday Hinglish words out of the results.

    "Mera bhai Vikas" as PERSON becomes "Vikas" as PERSON. A result with no other word is dropped.
    Results outside Hinglish sentences are returned as they are.
    """
    sentences = hinglish_sentences(text)
    if not sentences:
        return results
    return [part for result in results for part in _split_result(text, result, sentences)]


def _is_inside(position, spans):
    """True if the position is in one of the sorted (start, end) spans."""
    index = bisect.bisect_right(spans, (position, float("inf"))) - 1
    return index >= 0 and position < spans[index][1]


def _split_result(text, result, sentences):
    parts = []
    joined = False
    cut = False
    for word in WORD.finditer(text, result.start, result.end):
        if is_ordinary(word.group(), result.entity_type) and _is_inside(word.start(), sentences):
            joined = False
            cut = True
        elif joined:
            parts[-1][1] = word.end()
        else:
            parts.append([word.start(), word.end()])
            joined = True
    if not cut:
        return [result]
    return [_with_span(result, start, end) for start, end in parts]


def _with_span(result, start, end):
    part = copy.copy(result)
    part.start, part.end = start, end
    # Each part needs its own metadata, because Presidio marks there which result it has already boosted.
    part.recognition_metadata = dict(result.recognition_metadata or {})
    return part


def find_places(text):
    """Return the (start, end) of Indian cities and states in Hinglish sentences."""
    places = []
    for start, end in hinglish_sentences(text):
        for place in PLACE.finditer(text, start, end):
            word = place.group()
            if word.islower() and (is_ordinary(word) or word in PLACES_ONLY_CAPITALISED):
                continue
            places.append(place.span())
    return places


def find_names(text):
    """
    Return (entity type, start, end) for capitalised words that Hindi grammar marks as a name or an unknown place.

    Any first word can be capitalised, so a single first word counts only in front of a place word.
    """
    names = []
    places = find_places(text)
    place_starts = {start for start, _ in places}
    for start, end in hinglish_sentences(text):
        words = list(WORD.finditer(text, start, end))
        for first, last in _capitalised_runs(text, words, places):
            if not _is_next(text, words, last):
                continue
            following = words[last].group().lower()
            ends_a_name = following in AFTER_NAME or words[last].start() in place_starts
            if following in AFTER_PLACE:
                names.append(("LOCATION", words[first].start(), words[last - 1].end()))
            elif ends_a_name and (first > 0 or last - first > 1):
                names.append(("PERSON", words[first].start(), words[last - 1].end()))
    return names


def _capitalised_runs(text, words, places):
    """
    Group neighbouring words that can be a name and are not in a known place.

    Each group is (index of its first word, index after its last word).
    """
    runs = []
    for index, word in enumerate(words):
        if not _can_be_name(word.group()) or _is_inside(word.start(), places):
            continue
        if runs and runs[-1][1] == index and _is_next(text, words, index):
            runs[-1][1] = index + 1
        else:
            runs.append([index, index + 1])
    return runs


def _can_be_name(word):
    return len(word) > 2 and word.istitle() and word.lower() not in NOT_NAMES | LOAN_WORDS and not is_ordinary(word)


def _is_next(text, words, index):
    """True if there is a word at this index and only a space stands before it."""
    return index < len(words) and text[words[index - 1].end():words[index].start()] == " "


class HinglishSpacyRecognizer(SpacyRecognizer):
    """Presidio's SpacyRecognizer without the everyday Hinglish words in its results."""

    def analyze(self, text, entities, nlp_artifacts=None):
        return drop_ordinary_words(text, super().analyze(text, entities, nlp_artifacts))


class HinglishNameRecognizer(EntityRecognizer):
    """Finds names and places in Hinglish sentences that the English model misses."""

    def __init__(self):
        super().__init__(supported_entities=["PERSON", "LOCATION"], name="HinglishNameRecognizer")

    def load(self):
        # Nothing to load, the word lists are part of the module.
        pass

    def analyze(self, text, entities, nlp_artifacts=None):
        found = [("LOCATION", start, end, PLACE_SCORE) for start, end in find_places(text)]
        found += [(entity_type, start, end, NAME_SCORE) for entity_type, start, end in find_names(text)]
        return [
            RecognizerResult(
                entity_type=entity_type,
                start=start,
                end=end,
                score=score,
                recognition_metadata={
                    RecognizerResult.RECOGNIZER_NAME_KEY: self.name,
                    RecognizerResult.RECOGNIZER_IDENTIFIER_KEY: self.id,
                },
            )
            for entity_type, start, end, score in found
            if entity_type in entities
        ]


# The recognizers keep no state, so every request can use the same two.
HINGLISH_RECOGNIZERS = [HinglishSpacyRecognizer(), HinglishNameRecognizer()]


def add_hinglish_support(registry):
    """Use the Hinglish recognizers in this registry in place of Presidio's SpacyRecognizer."""
    registry.remove_recognizer("SpacyRecognizer")
    for recognizer in HINGLISH_RECOGNIZERS:
        registry.add_recognizer(recognizer)
