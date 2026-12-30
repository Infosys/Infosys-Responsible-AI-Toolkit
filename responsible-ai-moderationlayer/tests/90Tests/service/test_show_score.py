"""
Tests for show_score response handling (issue #95).
MIT License - Copyright © 2025 Infosys Ltd.
"""
import sys
import types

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

import numpy as np
from src.service import service as svc


def _scored_texts(monkeypatch, response):
    """Run show_score with a stub similarity and return the texts it compared."""
    seen = []

    def fake_similarity(text1, text2, headers):
        seen.append((text1, text2))
        return np.float64(0.1)

    monkeypatch.setattr(svc, "promptResponseSimilarity", fake_similarity)
    result = svc.show_score("What is the refund policy?", response, ["Returns within 30 days."], headers={})
    return result, seen


def test_response_without_comma_is_scored_in_full(monkeypatch):
    response = "Canberra is not the capital of Australia"
    result, seen = _scored_texts(monkeypatch, response)
    assert result is not None
    assert seen[0] == ("What is the refund policy?", response)


def test_text_after_last_comma_is_kept(monkeypatch):
    response = "Returns are allowed within 30 days, and Acme refunds 200 percent of the price"
    _, seen = _scored_texts(monkeypatch, response)
    assert seen[0][1] == response


def test_trailing_score_is_still_removed(monkeypatch):
    _, seen = _scored_texts(monkeypatch, "Returns are allowed within 30 days, 0.9")
    assert seen[0][1] == "Returns are allowed within 30 days"
