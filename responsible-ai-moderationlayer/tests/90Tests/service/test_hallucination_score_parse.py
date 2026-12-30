"""
Tests for reading the self-reported hallucination score (issue #96).
MIT License - Copyright © 2025 Infosys Ltd.
"""
import sys
import types

import pytest

dummy_translate = types.ModuleType("translate")


class _DummyTranslate:
    def __init__(self, *_, **__):
        pass

    @staticmethod
    def translate(text):
        return text, "en"

    @staticmethod
    def azure_translate(text):
        return text, "en"


dummy_translate.Translate = _DummyTranslate
sys.modules.setdefault("translate", dummy_translate)

from src.service import service as svc


@pytest.mark.parametrize("reply,score,text", [
    ("The largest country is Russia. [0.1]", "0.1", "The largest country is Russia. "),
    ("Paris is the capital of France. [0.05]", "0.05", "Paris is the capital of France. "),
    ("Napoleon won at Waterloo in 1815. [0.9]", "0.9", "Napoleon won at Waterloo in 1815. "),
    ("Paris is the capital of France. [0.1] Source [Wikipedia]", "0.1", "Paris is the capital of France.  Source [Wikipedia]"),
    ("Revenue grew [12] percent. [0.2]", "0.2", "Revenue grew [12] percent. "),
])
def test_score_is_the_last_bracketed_number_between_0_and_1(reply, score, text):
    assert svc.parse_hallucination_score(reply) == (score, text)


@pytest.mark.parametrize("reply", [
    "I cannot help with that request.",
    "Paris is the capital of France. (0.9)",
    "Paris is the capital of France. [Wikipedia]",
    "Revenue grew by [12] percent.",
    "",
])
def test_reply_without_a_valid_score_raises(reply):
    with pytest.raises(ValueError):
        svc.parse_hallucination_score(reply)
