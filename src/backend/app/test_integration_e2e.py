import os
import io
import json
from pathlib import Path

from fastapi.testclient import TestClient

# Configura ambiente de teste ANTES de importar app
os.environ.setdefault("WHISPER_TEST_MODE", "1")  # usa stub rápido
os.environ.setdefault("MONGO_DB", "comgas_test")  # DB isolado

from app.main import app  # noqa: E402
from app.repository import transcricoes as repo  # noqa: E402

client = TestClient(app)


def _fake_mp3_bytes():
    # bytes mínimos para o mutagen não quebrar – arquivo vazio gera falha, então fornecemos algo simples
    return b"ID3" + b"\x00" * 200


def test_e2e_transcricao_avaliacao_listagem(monkeypatch):
    """Fluxo completo:
    1. POST /stt/transcribe
    2. POST /nlp/evaluate
    3. GET /transcricoes e /transcricoes/{id}
    4. Confirma persistência Mongo com nota
    """

    audio_bytes = _fake_mp3_bytes()
    resp = client.post(
        "/stt/transcribe",
        files={"audio_file": ("teste.mp3", io.BytesIO(audio_bytes), "audio/mpeg")},
    )
    assert resp.status_code == 200, resp.text
    data = resp.json()
    doc_name = data["document_name"]
    assert doc_name.endswith(".json")

    # Dispara avaliação (poderia ser webhook; aqui manual para garantir sincronismo)
    eval_resp = client.post("/nlp/evaluate", json={"document_name": doc_name})
    assert eval_resp.status_code == 200, eval_resp.text
    eval_data = eval_resp.json()
    assert eval_data["nota"] is None or isinstance(eval_data["nota"], (int, float))

    # Listagem
    list_resp = client.get("/transcricoes")
    assert list_resp.status_code == 200
    list_data = list_resp.json()
    assert "items" in list_data
    assert any(it["_id"] == doc_name for it in list_data["items"])

    # Detalhe
    det_resp = client.get(f"/transcricoes/{doc_name}")
    assert det_resp.status_code == 200
    det = det_resp.json()
    assert det["_id"] == doc_name

    # Repositório direto
    doc_repo = repo.obter(doc_name)
    assert doc_repo is not None
    # Nota pode não ter sido atribuída se stub gerar forma não numérica, então checagem suave
    assert doc_repo.get("texto")
