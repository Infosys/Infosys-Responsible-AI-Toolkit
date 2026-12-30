"""
Anonymize with fakeData=True called FakeDataGenerate.fake_data_generation(results, text) on the
class, but the method also took self, so it raised TypeError. Anonymize caught the error and
returned the original text, so the names and emails were sent back unmasked.
"""
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest

from privacy.config.logger import request_id_var
from privacy.mappers.mappers import PIIAnonymizeRequest
from privacy.service import admin_par, error_dict
from privacy.service.textPrivacy import TextPrivacy
from privacy.util.special_recognizers.fakeData import FakeDataGenerate

TEXT = "Contact Jane at jane@test.com"


@pytest.fixture
def request_id():
    token = request_id_var.set("fake-data-test")
    admin_par["fake-data-test"] = {"scoreTreshold": 0.5, "encryption_list": [], "records": []}
    error_dict["fake-data-test"] = []
    yield "fake-data-test"
    request_id_var.reset(token)
    admin_par.pop("fake-data-test", None)
    error_dict.pop("fake-data-test", None)


def test_fake_data_generation_can_be_called_on_the_class():
    result = SimpleNamespace(entity_type="PERSON", start=8, end=12, analysis_explanation=None)
    fake_person = MagicMock(return_value="Priya")
    with patch.dict(FakeDataGenerate.fake_data_generation.__globals__,
                    {"FakeData": SimpleNamespace(PERSON=fake_person)}):
        operators = FakeDataGenerate.fake_data_generation([result], TEXT)
    assert list(operators) == ["PERSON"]


def test_anonymize_with_fake_data_does_not_return_the_original_text(request_id):
    person = SimpleNamespace(entity_type="PERSON", start=8, end=12, score=0.9, analysis_explanation=None)
    anonymizer = MagicMock()
    anonymizer.anonymize.return_value = SimpleNamespace(text="Contact Priya at <EMAIL_ADDRESS>")
    payload = PIIAnonymizeRequest(input_text=TEXT, pii_entities_to_be_redacted=["PERSON"], exclusion_list=None,
                                  portfolio=None, nlp="basic", score_threshold=0.5, fakeData=True)

    with patch.object(TextPrivacy, "text_analyze", return_value=[person]), \
         patch.dict(TextPrivacy.anonymize.__globals__, {"anonymizer": anonymizer}), \
         patch.dict(FakeDataGenerate.fake_data_generation.__globals__,
                    {"FakeData": SimpleNamespace(PERSON=MagicMock(return_value="Priya"))}):
        response = TextPrivacy.anonymize(payload)

    assert response.anonymizedText == "Contact Priya at <EMAIL_ADDRESS>"
