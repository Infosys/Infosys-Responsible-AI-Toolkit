"""
Strings outside "a list of records" must be masked too.

The two engines are small fakes with the same input and output as Presidio's
BatchAnalyzerEngine.analyze_dict and BatchAnonymizerEngine.anonymize_dict.
They mask email addresses only.
"""
import io
import json
import re
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest

from privacy.service.json_service import JSONService

EMAIL = re.compile(r"[\w.]+@[\w.]+")


class FakeAnalyzer:
    def __init__(self):
        self.calls = []

    def analyze_dict(self, fields, language, keys_to_skip=None, **options):
        self.calls.append(dict(fields))
        for key, value in fields.items():
            skipped = not value or key in (keys_to_skip or [])
            yield SimpleNamespace(key=key, value=value, mask=not skipped)


class FakeAnonymizer:
    def anonymize_dict(self, results):
        return {
            r.key: EMAIL.sub("<EMAIL>", r.value) if r.mask and isinstance(r.value, str) else r.value
            for r in results
        }


def run(process, data, keys_to_skip=None, acc_name=None):
    analyzer = FakeAnalyzer()
    result = process(data, analyzer, FakeAnonymizer(), "en", keys_to_skip, acc_name, [], [], 0.4, None)
    return result, analyzer


@pytest.mark.parametrize("data, expected", [
    ({"email": "asha@example.com"}, {"email": "<EMAIL>"}),
    ({"user": {"contact": {"email": "asha@example.com"}}}, {"user": {"contact": {"email": "<EMAIL>"}}}),
    ({"cc": ["asha@example.com", "ravi@example.com"]}, {"cc": ["<EMAIL>", "<EMAIL>"]}),
    ({"rows": [["asha@example.com", 7]]}, {"rows": [["<EMAIL>", 7]]}),
    ({"team": {"members": [{"email": "asha@example.com"}]}}, {"team": {"members": [{"email": "<EMAIL>"}]}}),
    ({"a_b": "asha@example.com", "a": {"b": "hello"}}, {"a_b": "<EMAIL>", "a": {"b": "hello"}}),
])
def test_process_dict_masks_strings_at_any_depth(data, expected):
    result, _ = run(JSONService.process_dict, data)
    assert result == expected


def test_process_list_masks_plain_strings():
    result, _ = run(JSONService.process_list, ["asha@example.com", 5, None, {"email": "ravi@example.com"}])
    assert result == ["<EMAIL>", 5, None, {"email": "<EMAIL>"}]


def test_records_and_other_strings_in_one_file():
    data = {"owner": "asha@example.com", "users": [{"id": 1, "home": {"email": "ravi@example.com"}}]}
    result, _ = run(JSONService.process_dict, data)
    # Records inside a list keep today's flattened shape
    assert result == {"owner": "<EMAIL>", "users": [{"id": 1, "home_email": "<EMAIL>"}]}


def test_values_that_are_not_strings_do_not_change():
    data = {"count": 3, "ok": True, "none": None, "price": 1.5, "empty": "", "list": [], "dict": {}}
    result, _ = run(JSONService.process_dict, data)
    assert result == data


def test_keys_to_skip_are_left_alone():
    data = {"email": "asha@example.com", "user": {"email": "ravi@example.com"}}
    result, _ = run(JSONService.process_dict, data, keys_to_skip=["email"])
    assert result == {"email": "asha@example.com", "user": {"email": "<EMAIL>"}}


def test_strings_are_analyzed_in_one_pass():
    _, analyzer = run(JSONService.process_dict, {"a": "x", "b": {"c": "y"}, "d": ["z"]})
    assert analyzer.calls == [{"a": "x", "b_c": "y", "d_0": "z"}]


@pytest.mark.parametrize("lookup", [None, 404])
@pytest.mark.parametrize("process, data", [
    (JSONService.process_dict, {"email": "asha@example.com"}),
    (JSONService.process_list, ["asha@example.com"]),
])
def test_failed_portfolio_lookup_never_returns_the_raw_text(process, data, lookup):
    with patch("privacy.service.json_service.ApiCall.request", return_value=lookup):
        result, _ = run(process, data, acc_name={"portfolio": "p", "account": "a"})
    assert result == lookup


def test_anonymize_json_end_to_end():
    payload = {
        "file": MagicMock(), "keys_to_skip": None, "pii_entities_to_be_redacted": None, "score_threshold": None,
        "portfolio": None, "account": None, "nlp": None, "exclusion": None,
    }
    payload["file"].file = io.BytesIO(json.dumps({"email": "asha@example.com"}).encode())
    with patch("privacy.service.json_service.AnalyzerEngine"), \
         patch("privacy.service.json_service.BatchAnalyzerEngine", return_value=FakeAnalyzer()), \
         patch("privacy.service.json_service.BatchAnonymizerEngine", return_value=FakeAnonymizer()):
        assert json.loads(JSONService.anonymize_json(payload)) == {"email": "<EMAIL>"}
