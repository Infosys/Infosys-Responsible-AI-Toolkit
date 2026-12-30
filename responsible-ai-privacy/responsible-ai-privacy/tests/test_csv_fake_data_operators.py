"""
CSV anonymize with fakeData=True built the fake-value operators but never passed them to
anonymize_dict. FakeDataCSVGenerate also renames each entity to e.g. "PERSON_JohnSmith", so
without the operators the default replace writes "<PERSON_JohnSmith>" into the output CSV,
which still contains the original value.
"""
import io
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from privacy.service.csv_service import CSVService

FAKE_OPERATORS = {"PERSON_JohnSmith": "replace-with-fake-name"}


def _payload(fake_data):
    upload = SimpleNamespace(file=io.BytesIO(b"name\nJohn Smith\n"))
    return {"file": upload, "keys_to_skip": None, "pii_entities_to_be_redacted": None,
            "portfolio": None, "account": None, "nlp": "basic", "exclusion": None,
            "fakeData": fake_data, "score_threshold": 0.4}


def _run(fake_data):
    analyzer_results = [SimpleNamespace(key="name", value=["John Smith"], recognizer_results=[[]])]
    batch_analyzer = MagicMock()
    batch_analyzer.analyze_dict.return_value = analyzer_results
    batch_anonymizer = MagicMock()
    batch_anonymizer.anonymize_dict.return_value = {"name": ["Priya Rao"]}
    fake_csv = MagicMock()
    fake_csv.fakeDataGeneration.return_value = (FAKE_OPERATORS, analyzer_results)
    with patch.dict(CSVService.csv_anonymize.__globals__, {
        "AnalyzerEngine": MagicMock(),
        "BatchAnalyzerEngine": MagicMock(return_value=batch_analyzer),
        "BatchAnonymizerEngine": MagicMock(return_value=batch_anonymizer),
        "FakeDataCSVGenerate": fake_csv,
    }):
        CSVService.csv_anonymize(_payload(fake_data))
    return batch_anonymizer.anonymize_dict.call_args


def test_fake_data_operators_are_passed_to_the_anonymizer():
    call = _run(fake_data=True)
    assert call.kwargs.get("operators") == FAKE_OPERATORS


def test_without_fake_data_no_fake_operators_are_used():
    call = _run(fake_data=False)
    assert not call.kwargs.get("operators")
