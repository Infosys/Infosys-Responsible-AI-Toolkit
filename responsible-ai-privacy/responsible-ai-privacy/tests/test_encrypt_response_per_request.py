"""
encrypt and decryption set .text/.items on the PIIEncryptResponse and PIIDecryptResponse classes
themselves and returned the class. Every request shared one object, so a later request overwrote
the result of an earlier one, and concurrent users could receive each other's text.
"""
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from privacy.service.textPrivacy import TextPrivacy


def _encrypt(text):
    item = SimpleNamespace(start=0, end=4, entity_type="PERSON", text="enc-" + text, operator="encrypt")
    anonymizer = MagicMock()
    anonymizer.anonymize.return_value = SimpleNamespace(text="enc-" + text, items=[item])
    payload = SimpleNamespace(input_text=text, exclusion_list=None, portfolio=None, nlp=None,
                              score_threshold=0.4)
    with patch.object(TextPrivacy, "text_analyze", return_value=[SimpleNamespace(entity_type="PERSON")]), \
         patch.dict(TextPrivacy.encrypt.__globals__, {"anonymizer": anonymizer}):
        return TextPrivacy.encrypt(payload)


def _decrypt(text):
    deanonymizer = MagicMock()
    deanonymizer.deanonymize.return_value = SimpleNamespace(text="plain-" + text)
    payload = SimpleNamespace(text=text, items=[])
    with patch.dict(TextPrivacy.decryption.__globals__, {"deanonymizer": deanonymizer}):
        return TextPrivacy.decryption(payload)


def test_each_encrypt_request_gets_its_own_response():
    first = _encrypt("Asha")
    second = _encrypt("Ravi")
    assert first.text == "enc-Asha"
    assert second.text == "enc-Ravi"
    assert first.items[0].entity_type == "PERSON"


def test_each_decrypt_request_gets_its_own_response():
    first = _decrypt("one")
    second = _decrypt("two")
    assert first.decryptedText == "plain-one"
    assert second.decryptedText == "plain-two"
