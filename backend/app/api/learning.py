"""Balíčky obsahu, lekcie a opakovanie.

Všetky endpointy vyžadujú prihlásenie, lebo vracajú aj pokrok používateľa.
"""

from datetime import datetime

from fastapi import APIRouter, HTTPException, Query, Request, status
from fsrs import Rating
from pydantic import BaseModel, Field

from app.api.deps import CurrentUser, DbSession
from app.languages import Group, Item, Language, LanguageRegistry
from app.models import ReviewCard, Skill
from app.services import learning, srs

router = APIRouter(tags=["learning"])


def _language(request: Request, code: str) -> Language:
    registry: LanguageRegistry = request.app.state.languages
    language = registry.language(code)
    if language is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Jazyk neexistuje.")
    return language


def _group(language: Language, deck_id: str, group_id: str) -> Group:
    deck = language.decks.get(deck_id)
    group = deck.group(group_id) if deck else None
    if group is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Lekcia neexistuje.")
    return group


# --- Balíčky a lekcie -------------------------------------------------------


class GroupSummary(BaseModel):
    id: str
    title: str
    preview: str = Field(description="Ukážka položiek, napr. 'あ い う え お'.")
    item_count: int
    learned: bool


class DeckSummary(BaseModel):
    id: str
    title: str
    description: str
    level: str | None
    groups: list[GroupSummary]


def _preview(group: Group) -> str:
    """Krátka ukážka obsahu lekcie: gramatický vzor, znaky oddelené medzerou, slová čiarkou."""
    if group.pattern:
        return group.pattern
    if group.listening:
        return "🎧"  # text na počúvanie sa vopred neprezrádza
    if group.items and group.items[0].kind == "texts":
        first = "".join(group.items[0].text.split())
        return first if len(first) <= 16 else first[:16] + "…"
    if all(len(item.text) == 1 for item in group.items):
        return " ".join(item.text for item in group.items[:5])
    return "、".join(item.text for item in group.items[:3]) + "…"


@router.get("/languages/{code}/decks", response_model=list[DeckSummary])
def list_decks(code: str, request: Request, db: DbSession, user: CurrentUser) -> list[DeckSummary]:
    language = _language(request, code)
    learned = learning.learned_keys(db, user, code)
    return [
        DeckSummary(
            id=deck.id,
            title=deck.title,
            description=deck.description,
            level=deck.level,
            groups=[
                GroupSummary(
                    id=group.id,
                    title=group.title,
                    preview=_preview(group),
                    item_count=len(group.items),
                    learned=all(item.key in learned for item in group.items),
                )
                for group in deck.groups
            ],
        )
        for deck in language.decks.values()
    ]


@router.get("/languages/{code}/decks/{deck_id}/groups/{group_id}", response_model=Group)
def get_group(code: str, deck_id: str, group_id: str, request: Request, user: CurrentUser) -> Group:
    return _group(_language(request, code), deck_id, group_id)


class LearnResult(BaseModel):
    created: int


@router.post(
    "/languages/{code}/decks/{deck_id}/groups/{group_id}/learn", response_model=LearnResult
)
def learn_group(
    code: str, deck_id: str, group_id: str, request: Request, db: DbSession, user: CurrentUser
) -> LearnResult:
    """Lekcia dokončená: položky skupiny sa zaradia do opakovania."""
    group = _group(_language(request, code), deck_id, group_id)
    return LearnResult(created=learning.learn_group(db, user, code, group))


@router.get("/languages/{code}/speaking", response_model=list[Item])
def speaking_items(
    code: str,
    request: Request,
    db: DbSession,
    user: CurrentUser,
    count: int = Query(default=10, ge=1, le=50),
) -> list[Item]:
    """Náhodné naučené vety na hovorenie: používateľ ich povie podľa prekladu."""
    language = _language(request, code)
    return learning.speaking_items(language, learning.learned_keys(db, user, code), count)


# --- Opakovanie -------------------------------------------------------------


class ReviewSummary(BaseModel):
    due: int
    total: int
    next_due: datetime | None


class DueCard(BaseModel):
    card_id: int
    skill: Skill
    item: Item
    distractors: list[Item] = Field(description="Nesprávne možnosti pre otázky s výberom.")


class ReviewRequest(BaseModel):
    rating: int = Field(ge=1, le=4, description="1 znovu, 2 ťažké, 3 dobré, 4 ľahké")
    duration_ms: int | None = Field(default=None, ge=0)


class ReviewResult(BaseModel):
    due: datetime


@router.get("/reviews/summary", response_model=ReviewSummary)
def review_summary(
    db: DbSession, user: CurrentUser, language: str = Query(min_length=2)
) -> ReviewSummary:
    return ReviewSummary(**learning.summary(db, user, language))


@router.get("/reviews/due", response_model=list[DueCard])
def due_cards(
    request: Request,
    db: DbSession,
    user: CurrentUser,
    language: str = Query(min_length=2),
    limit: int = Query(default=20, ge=1, le=100),
) -> list[DueCard]:
    lang = _language(request, language)
    result = []
    for card in learning.due_cards(db, user, language, limit):
        ref = lang.items.get(card.item_key)
        if ref is None:
            continue  # položka bola z obsahu odstránená; karta zostáva, len sa neukazuje
        result.append(
            DueCard(
                card_id=card.id,
                skill=card.skill,
                item=ref.item,
                distractors=learning.distractors(lang, ref.item),
            )
        )
    return result


@router.post("/reviews/{card_id}", response_model=ReviewResult)
def review_card(
    card_id: int, body: ReviewRequest, db: DbSession, user: CurrentUser
) -> ReviewResult:
    card = db.get(ReviewCard, card_id)
    if card is None or card.user_id != user.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Karta neexistuje.")
    srs.review(card, Rating(body.rating), duration_ms=body.duration_ms)
    db.commit()
    return ReviewResult(due=card.due)
