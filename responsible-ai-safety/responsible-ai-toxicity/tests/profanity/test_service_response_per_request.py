"""
ProfanityService.analyze and censor set fields on the response classes and returned the class,
so every request shared one object and a later request overwrote an earlier user's result.
"""
import os
import sys
import types
from unittest.mock import MagicMock, patch

ROOT_SRC = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'src'))
if ROOT_SRC not in sys.path:
    sys.path.insert(0, ROOT_SRC)

if 'toxicModel' not in sys.modules:
    toxic_mod = types.ModuleType('toxicModel')
    toxic_mod.Toxic = MagicMock()
    toxic_mod.toxicityModel = MagicMock()
    sys.modules['toxicModel'] = toxic_mod
if 'detoxify' not in sys.modules:
    detox_mod = types.ModuleType('detoxify')
    detox_mod.Detoxify = MagicMock()
    sys.modules['detoxify'] = detox_mod

from profanity.service import service as svc
from profanity.mappers.mappers import ProfanityAnalyzeRequest, ProfanitycensorRequest

SCORES = {'toxicity': 0.9, 'severe_toxicity': 0.1, 'obscene': 0.2, 'threat': 0.0, 'insult': 0.3,
          'identity_attack': 0.0, 'sexual_explicit': 0.0}


def test_each_censor_request_gets_its_own_response():
    with patch.object(svc.toxicityModel, 'predict', return_value=SCORES), \
         patch.object(svc.profanity, 'censor', side_effect=lambda text: ['censored ' + text, [], []]):
        first = svc.ProfanityService.censor(ProfanitycensorRequest(inputText="first user text"))
        second = svc.ProfanityService.censor(ProfanitycensorRequest(inputText="second user text"))
    assert first.outputText == 'censored first user text'
    assert second.outputText == 'censored second user text'


def test_each_analyze_request_gets_its_own_response():
    def censor(text):
        word = text.split()[-1]
        start = text.index(word)
        return [text, [word], [(start, start + len(word))]]

    with patch.object(svc.toxicityModel, 'predict', return_value=SCORES), \
         patch.object(svc.profanity, 'censor', side_effect=censor):
        first = svc.ProfanityService.analyze(ProfanityAnalyzeRequest(inputText="you are dumb"))
        second = svc.ProfanityService.analyze(ProfanityAnalyzeRequest(inputText="that is crap"))
    assert first.profanity[0].profaneWord == 'dumb'
    assert second.profanity[0].profaneWord == 'crap'
