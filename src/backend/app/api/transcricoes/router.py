from __future__ import annotations
from fastapi import APIRouter, HTTPException, Query
from typing import Optional

from app.repository.transcricoes import listar, obter

router = APIRouter(prefix="/transcricoes", tags=["transcricoes"])


@router.get("/")
def list_transcricoes(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    q: Optional[str] = Query(None, description="Busca textual no campo texto")
):
    """Lista transcrições / atendimentos com paginação e busca simples.

    Retorna também um resumo (campo 'resumo') que pode ser usado em tabelas.
    """
    return listar(page=page, page_size=page_size, q=q)


@router.get("/{transcricao_id}")
def get_transcricao(transcricao_id: str):
    doc = obter(transcricao_id)
    if not doc:
        raise HTTPException(status_code=404, detail={
            "code": "nao_encontrado",
            "message": f"Transcrição {transcricao_id} não encontrada"
        })
    return doc
