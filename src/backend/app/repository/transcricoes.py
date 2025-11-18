"""Camada de acesso a dados (Mongo) para transcrições/atendimentos.

Responsabilidades:
 - Inserir documento inicial (após transcrição STT ou consumer)
 - Atualizar avaliação (nota NLP)
 - Recuperar individual / listar paginado
 - Abstrair detalhes do PyMongo do restante da aplicação

Campos principais (schema flexível / schemaless):
  _id: str (usar nome do arquivo JSON gerado ex: transcricao_003.json ou <messageId>.json)
  status: transcribed|evaluated|error
  criadoEm / atualizadoEm: datetime UTC
  texto, nota, segmentos, confianca_media, modelo, tipo, duracao_segundos
  origem: "direct" | "queue"
  correlationId: str (opcional para rastreio E2E)

Observações:
 - Índices criados idempotentes no import do módulo
 - Funções retornam dicts simples (já prontos para serialização pelo FastAPI)
 - Truncagem opcional de texto grande na listagem
"""

from __future__ import annotations
from datetime import datetime
from typing import Any, Dict, Optional
import os

from pymongo import MongoClient, ASCENDING, ReturnDocument
from pymongo.errors import DuplicateKeyError

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
MONGO_DB = os.getenv("MONGO_DB", "comgas")
MONGO_COLLECTION = os.getenv("MONGO_COLLECTION", "avaliacoes")

_client = MongoClient(MONGO_URI)
_col = _client[MONGO_DB][MONGO_COLLECTION]

# Índices mínimos (idempotentes)
try:  # pragma: no cover - criação de índice não testada diretamente
    _col.create_index([("status", ASCENDING)])
    _col.create_index([("criadoEm", ASCENDING)])
    _col.create_index([("texto", "text")], name="texto_fulltext")
except Exception:  # silencioso – não quebra serviço se não conseguir
    pass


def inserir_transcricao(doc: Dict[str, Any]) -> Dict[str, Any]:
    now = datetime.utcnow()
    doc.setdefault("_id", doc.get("id"))
    if not doc.get("_id"):
        raise ValueError("Documento sem _id definido para inserção")
    doc.setdefault("status", "transcribed")
    doc.setdefault("criadoEm", now)
    doc.setdefault("atualizadoEm", now)
    try:
        _col.insert_one(doc)
    except DuplicateKeyError:
        # Idempotência: retorna já existente
        existing = _col.find_one({"_id": doc["_id"]})
        return existing or doc
    return doc


def atualizar_avaliacao(_id: str, nota: float, extra: Optional[Dict[str, Any]] = None) -> Optional[Dict[str, Any]]:
    if not _id:
        return None
    update_set = {
        "nota": float(nota),
        "status": "evaluated",
        "atualizadoEm": datetime.utcnow(),
    }
    if extra:
        update_set.update(extra)
    return _col.find_one_and_update(
        {"_id": _id},
        {"$set": update_set},
        return_document=ReturnDocument.AFTER,
    )


def obter(_id: str) -> Optional[Dict[str, Any]]:
    return _col.find_one({"_id": _id})


def listar(page: int = 1, page_size: int = 10, q: Optional[str] = None):
    if page < 1:
        page = 1
    if page_size > 100:
        page_size = 100
    filtro = {}
    if q:
        # Usa regex para simplicidade; alternativa: $text se índice criado
        filtro["texto"] = {"$regex": q, "$options": "i"}
    cursor = (
        _col.find(filtro)
        .sort("criadoEm", -1)
        .skip((page - 1) * page_size)
        .limit(page_size)
    )
    items = []
    for d in cursor:
        # Evita payloads enormes na listagem
        txt = d.get("texto") or ""
        if txt and len(txt) > 240:
            d["resumo"] = txt[:240].rstrip() + "…"
        else:
            d["resumo"] = txt
        # Por segurança não expõe texto completo se quiser futuramente – aqui mantemos
        items.append(d)
    total = _col.count_documents(filtro)
    return {"items": items, "total": total, "page": page, "pageSize": page_size}


__all__ = [
    "inserir_transcricao",
    "atualizar_avaliacao",
    "obter",
    "listar",
]
