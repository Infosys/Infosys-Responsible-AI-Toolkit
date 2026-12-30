"""
Admin services set fields on response classes (obj=RecogStatus; obj.status=...) and returned the
class, so every request shared one object and a later request overwrote an earlier result.
"""
from types import SimpleNamespace
from unittest.mock import patch

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from rai_admin.config.logger import request_id_var
from rai_admin.mappers.RecognizerMapper import DataEntitiesResponse, RecogStatus
from rai_admin.service.recognizer_service import DataRecogGrp


@pytest.fixture(autouse=True)
def request_id():
    token = request_id_var.set("responses-per-request")
    yield
    request_id_var.reset(token)


def _update(status):
    payload = SimpleNamespace(RecogName="Emp", supported_entity="EMP", RecogId=1.0)
    with patch("rai_admin.service.recognizer_service.RecogDb") as recog_db:
        recog_db.update.return_value = status
        return DataRecogGrp.DataGrpUpdate(payload)


def _entities(rows):
    with patch("rai_admin.service.recognizer_service.EntityDb") as entity_db:
        entity_db.findall.return_value = rows
        return DataRecogGrp.getEntityDetails(SimpleNamespace(RecogId=1.0))


@pytest.mark.unit
def test_each_status_request_gets_its_own_response():
    first = _update(True)
    second = _update(False)
    assert first.status == "True"
    assert second.status == "False"


@pytest.mark.unit
def test_each_entity_request_gets_its_own_response():
    first = _entities([{"EntityId": 1.0, "EntityName": "Asha", "RecogId": 1.0}])
    second = _entities([{"EntityId": 2.0, "EntityName": "Ravi", "RecogId": 1.0}])
    assert first.DataEntities[0]["EntityName"] == "Asha"
    assert second.DataEntities[0]["EntityName"] == "Ravi"


@pytest.mark.unit
def test_responses_still_serialize_through_fastapi():
    app = FastAPI()

    @app.get("/status", response_model=RecogStatus)
    def status():
        return _update(True)

    @app.get("/entities", response_model=DataEntitiesResponse)
    def entities():
        return _entities([{"EntityId": 1.0, "EntityName": "Asha", "RecogId": 1.0, "_id": "x"}])

    client = TestClient(app)
    assert client.get("/status").json() == {"status": "True"}
    assert client.get("/entities").json() == {
        "DataEntities": [{"EntityId": 1.0, "EntityName": "Asha", "RecogId": 1.0}]}
