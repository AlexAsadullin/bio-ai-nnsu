import os
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session, joinedload

from app.config import settings
from app.database import get_db
from app.models import Discipline, Textbook, Topic, User
from app.routers.auth import get_current_user
from app.schemas import (
    DisciplineCardOut,
    DisciplineDetailOut,
    SearchResponse,
    SearchResultItem,
    SubtopicOut,
    TextbookOut,
    TopicDetailOut,
    TopicSummaryOut,
)
from app.search import search_paragraphs

router = APIRouter(prefix="/api", tags=["curriculum"])

UNN_TEXTBOOK_URLS = {
    "human-anatomy": "https://e-lib.unn.ru/MegaPro/Download/MObject/358",
    "plant-anatomy": "https://opop.unn.ru/files/file.php?hash=aff4a3a858a8874e",
    "general-chemistry": "https://opop.unn.ru/files/file.php?hash=0c37021144ec753f",
    "invertebrate-zoology": "https://e-lib.unn.ru/",
    "english": "https://opop.unn.ru/files/file.php?hash=f33f628ffa3ee795",
}


@router.get("/disciplines", response_model=List[DisciplineCardOut])
def list_disciplines(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    disciplines = (
        db.query(Discipline)
        .options(
            joinedload(Discipline.topics).joinedload(Topic.paragraphs),
            joinedload(Discipline.topics).joinedload(Topic.exam_questions),
        )
        .order_by(Discipline.order_index)
        .all()
    )
    result = []
    for d in disciplines:
        p_count = sum(len(t.paragraphs) for t in d.topics)
        q_count = sum(len(t.exam_questions) for t in d.topics)
        result.append(
            DisciplineCardOut(
                id=d.id,
                slug=d.slug,
                title=d.title,
                short_title=d.short_title,
                semester=d.semester,
                credits=d.credits,
                exam_type=d.exam_type,
                department=d.department,
                description=d.description,
                image_asset=d.image_asset,
                topics_count=len(d.topics),
                paragraphs_count=p_count,
                questions_count=q_count,
                unn_textbook_url=UNN_TEXTBOOK_URLS.get(d.slug, "https://e-lib.unn.ru/"),
            )
        )
    return result


@router.get("/disciplines/{slug}", response_model=DisciplineDetailOut)
def get_discipline(
    slug: str,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    d = (
        db.query(Discipline)
        .options(
            joinedload(Discipline.topics).joinedload(Topic.paragraphs),
            joinedload(Discipline.topics).joinedload(Topic.exam_questions),
            joinedload(Discipline.textbooks),
        )
        .filter(Discipline.slug == slug)
        .first()
    )
    if not d:
        raise HTTPException(status_code=404, detail="Дисциплина не найдена")

    topics_out = [
        TopicSummaryOut(
            id=t.id,
            discipline_id=t.discipline_id,
            code=t.code,
            title=t.title,
            summary=t.summary,
            hours=t.hours,
            order_index=t.order_index,
            paragraphs_count=len(t.paragraphs),
            questions_count=len(t.exam_questions),
            subtopics=[
                SubtopicOut(id=p.id, heading=p.heading, source_ref=p.source_ref)
                for p in t.paragraphs
            ],
        )
        for t in d.topics
    ]

    textbooks_out = [
        TextbookOut(
            id=b.id,
            discipline_id=b.discipline_id,
            discipline_slug=d.slug,
            discipline_title=d.title,
            title=b.title,
            authors=b.authors,
            year=b.year,
            category=b.category,
            file_name=b.file_name,
            download_url=f"/api/materials/{b.file_name}" if b.file_name else None,
            external_url=b.external_url,
            description=b.description,
        )
        for b in d.textbooks
    ]

    return DisciplineDetailOut(
        id=d.id,
        slug=d.slug,
        title=d.title,
        short_title=d.short_title,
        semester=d.semester,
        credits=d.credits,
        exam_type=d.exam_type,
        department=d.department,
        description=d.description,
        image_asset=d.image_asset,
        topics_count=len(d.topics),
        paragraphs_count=sum(len(t.paragraphs) for t in d.topics),
        questions_count=sum(len(t.exam_questions) for t in d.topics),
        unn_textbook_url=UNN_TEXTBOOK_URLS.get(d.slug, "https://e-lib.unn.ru/"),
        topics=topics_out,
        textbooks=textbooks_out,
    )


@router.get("/topics/{topic_id}", response_model=TopicDetailOut)
def get_topic(
    topic_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    t = (
        db.query(Topic)
        .options(
            joinedload(Topic.discipline),
            joinedload(Topic.paragraphs),
            joinedload(Topic.exam_questions),
        )
        .filter(Topic.id == topic_id)
        .first()
    )
    if not t:
        raise HTTPException(status_code=404, detail="Тема не найдена")

    return TopicDetailOut(
        id=t.id,
        discipline_id=t.discipline_id,
        discipline_slug=t.discipline.slug,
        discipline_title=t.discipline.title,
        code=t.code,
        title=t.title,
        summary=t.summary,
        hours=t.hours,
        order_index=t.order_index,
        paragraphs=t.paragraphs,
        exam_questions=t.exam_questions,
    )


@router.get("/textbooks", response_model=List[TextbookOut])
def list_textbooks(
    discipline_slug: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    q = db.query(Textbook).join(Discipline).options(joinedload(Textbook.discipline))
    if discipline_slug:
        q = q.filter(Discipline.slug == discipline_slug)
    books = q.order_by(Discipline.order_index, Textbook.id).all()
    return [
        TextbookOut(
            id=b.id,
            discipline_id=b.discipline_id,
            discipline_slug=b.discipline.slug,
            discipline_title=b.discipline.title,
            title=b.title,
            authors=b.authors,
            year=b.year,
            category=b.category,
            file_name=b.file_name,
            download_url=f"/api/materials/{b.file_name}" if b.file_name else None,
            external_url=b.external_url,
            description=b.description,
        )
        for b in books
    ]


@router.get("/search", response_model=SearchResponse)
def search_materials(
    q: str = Query(..., min_length=2),
    discipline_slug: Optional[str] = Query(None),
    limit: int = Query(10, ge=1, le=25),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    detected, ranked = search_paragraphs(db, q, discipline_slug=discipline_slug, limit=limit)
    items = []
    for r in ranked:
        content = r.paragraph.content.strip()
        snippet = content[:300] + ("..." if len(content) > 300 else "")
        items.append(
            SearchResultItem(
                paragraph_id=r.paragraph.id,
                topic_id=r.topic.id,
                topic_title=r.topic.title,
                discipline_slug=r.discipline.slug,
                discipline_title=r.discipline.title,
                heading=r.paragraph.heading,
                snippet=snippet,
                source_ref=r.paragraph.source_ref,
                score=r.score,
            )
        )
    return SearchResponse(
        query=q,
        detected_discipline_slug=detected.slug if detected else None,
        detected_discipline_title=detected.title if detected else None,
        total=len(items),
        results=items,
    )


@router.get("/materials/{file_name}")
def download_material(
    file_name: str,
    _: User = Depends(get_current_user),
):
    safe_name = os.path.basename(file_name)
    full_path = os.path.join(settings.materials_dir, safe_name)
    if not os.path.isfile(full_path):
        raise HTTPException(status_code=404, detail="Файл пособия не найден")
    return FileResponse(full_path, filename=safe_name, media_type="application/pdf")
