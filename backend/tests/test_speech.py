import base64
import json

import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app
from app.services import pronunciation

WAV = b"RIFF" + b"\0" * 100

AZURE_RESULT = {
    "RecognitionStatus": "Success",
    "DisplayText": "おはようございます。",
    "NBest": [
        {
            "Display": "おはようございます。",
            "AccuracyScore": 92.0,
            "FluencyScore": 88.0,
            "CompletenessScore": 100.0,
            "PronScore": 90.44,
            "Words": [
                {"Word": "おはよう", "AccuracyScore": 95.0, "ErrorType": "None"},
                {"Word": "ございます", "AccuracyScore": 60.0, "ErrorType": "Mispronunciation"},
            ],
        }
    ],
}


@pytest.fixture
def azure_client(engine, user, monkeypatch):
    calls = []

    def fake_call(url, params, headers, audio):
        calls.append({"url": url, "params": params, "headers": headers, "audio": audio})
        return AZURE_RESULT

    monkeypatch.setattr(pronunciation, "_call_azure", fake_call)
    settings = Settings(azure_speech_key="tajny-kluc", azure_speech_region="westeurope")
    client = TestClient(create_app(settings, engine=engine))
    client.post("/api/auth/login", json={"username": "lukas", "password": "tajne-heslo"})
    client.calls = calls
    return client


def test_disabled_without_key(logged_in):
    assert logged_in.get("/api/speech/status").json() == {"pronunciation": False}
    response = logged_in.post("/api/speech/assess?language=ja&key=hiragana:a", content=WAV)
    assert response.status_code == 503


def test_requires_login(client):
    assert client.get("/api/speech/status").status_code == 401


def test_assess_sends_reference_text_and_parses_scores(azure_client):
    assert azure_client.get("/api/speech/status").json() == {"pronunciation": True}
    response = azure_client.post(
        "/api/speech/assess?language=ja&key=vocab:ohayo-gozaimasu", content=WAV
    )
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["recognized"] is True
    assert body["score"] == 90.4
    assert body["words"][1] == {"word": "ございます", "accuracy": 60.0, "error": "Mispronunciation"}

    call = azure_client.calls[0]
    assert call["url"].startswith("https://westeurope.stt.speech.microsoft.com/")
    assert call["params"] == {"language": "ja-JP", "format": "detailed"}
    assert call["headers"]["Ocp-Apim-Subscription-Key"] == "tajny-kluc"
    params = json.loads(base64.b64decode(call["headers"]["Pronunciation-Assessment"]))
    assert params["ReferenceText"] == "おはよう ございます"
    assert call["audio"] == WAV


def test_sentence_reference_has_no_spaces(azure_client):
    azure_client.post("/api/speech/assess?language=ja&key=grammar:wo-1", content=WAV)
    params = json.loads(
        base64.b64decode(azure_client.calls[0]["headers"]["Pronunciation-Assessment"])
    )
    assert params["ReferenceText"] == "みずをのみます"


def test_rejects_non_wav_and_unknown_item(azure_client):
    url = "/api/speech/assess?language=ja&key=hiragana:a"
    assert azure_client.post(url, content=b"not audio").status_code == 422
    missing = "/api/speech/assess?language=ja&key=nic"
    assert azure_client.post(missing, content=WAV).status_code == 404


def test_parse_not_recognized_and_nested_scores():
    assert pronunciation.parse({"RecognitionStatus": "NoMatch"}).recognized is False
    nested = {
        "RecognitionStatus": "Success",
        "NBest": [
            {
                "Display": "あ",
                "PronunciationAssessment": {"PronScore": 70, "AccuracyScore": 75},
                "Words": [{"Word": "あ", "PronunciationAssessment": {"AccuracyScore": 75}}],
            }
        ],
    }
    result = pronunciation.parse(nested)
    assert result.score == 70 and result.words[0].accuracy == 75
    assert result.words[0].error == "None"
