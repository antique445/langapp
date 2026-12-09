import pytest

from app.languages import LanguageRegistry


def test_japanese_is_available(client):
    response = client.get("/api/languages")
    assert response.status_code == 200
    codes = [lang["code"] for lang in response.json()]
    assert "ja" in codes


def test_japanese_metadata(client):
    data = client.get("/api/languages/ja").json()
    assert data["level_system"] == "JLPT"
    assert [lvl["id"] for lvl in data["levels"]] == ["N5", "N4", "N3", "N2", "N1"]
    assert data["speech_locale"] == "ja-JP"


def test_unknown_language_returns_404(client):
    assert client.get("/api/languages/xx").status_code == 404


def test_code_must_match_folder(tmp_path):
    folder = tmp_path / "de"
    folder.mkdir()
    (folder / "language.yaml").write_text(
        "code: fr\nname: Francúzština\nnative_name: Français\nlevel_system: CEFR\nlevels: []\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError):
        LanguageRegistry(tmp_path)
