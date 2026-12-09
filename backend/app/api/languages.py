"""Endpointy so zoznamom jazykov a ich metadátami."""

from fastapi import APIRouter, HTTPException, Request

from app.languages import LanguageInfo, LanguageRegistry

router = APIRouter(prefix="/languages", tags=["languages"])


def _registry(request: Request) -> LanguageRegistry:
    return request.app.state.languages


@router.get("", response_model=list[LanguageInfo])
def list_languages(request: Request) -> list[LanguageInfo]:
    return _registry(request).all()


@router.get("/{code}", response_model=LanguageInfo)
def get_language(code: str, request: Request) -> LanguageInfo:
    language = _registry(request).get(code)
    if language is None:
        raise HTTPException(status_code=404, detail="Jazyk neexistuje.")
    return language
