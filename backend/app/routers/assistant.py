import json
from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload

from app.config import settings
from app.database import get_db
from app.gigachat_client import gigachat_client
from app.models import ChatLog, ChatSession, ChatSessionMessage, User
from app.routers.auth import get_current_user
from app.schemas import (
    AssistantAskRequest,
    AssistantAskResponse,
    AssistantStatusOut,
    ChatMessageOut,
    ChatMessageSendRequest,
    ChatSessionCreate,
    ChatSessionDetailOut,
    ChatSessionOut,
    RetrievedSourceOut,
)
from app.search import pack_context_for_gigachat, search_paragraphs, should_use_rag

router = APIRouter(prefix="/api", tags=["assistant"])


def _run_rag_and_llm(
    db: Session,
    query: str,
    discipline_slug: Optional[str],
    topic_id: Optional[int],
    mode: str,
):
    use_rag = should_use_rag(query)

    if use_rag:
        detected_disc, ranked = search_paragraphs(
            db=db,
            query=query,
            discipline_slug=discipline_slug,
            topic_id=topic_id,
            limit=max(settings.rag_top_k_paragraphs * 2, 6),
        )
        context_text, selected, chars_used = pack_context_for_gigachat(
            ranked=ranked,
            max_chars=settings.rag_max_context_chars,
            top_k=settings.rag_top_k_paragraphs,
        )
    else:
        detected_disc, selected, context_text, chars_used = None, [], "", 0

    answer, used_gigachat, notice = gigachat_client.ask_with_context(
        user_query=query,
        context_text=context_text,
        discipline_title=detected_disc.title if detected_disc else None,
        mode=mode,
        use_rag=use_rag,
    )
    sources = [
        RetrievedSourceOut(
            paragraph_id=s.paragraph.id,
            topic_id=s.topic.id,
            topic_title=s.topic.title,
            discipline_slug=s.discipline.slug,
            discipline_title=s.discipline.title,
            heading=s.paragraph.heading,
            excerpt=s.paragraph.content[:280] + ("..." if len(s.paragraph.content) > 280 else ""),
            source_ref=s.paragraph.source_ref,
            score=s.score,
        )
        for s in selected
    ]
    return detected_disc, answer, used_gigachat, notice, chars_used, sources, selected


@router.get("/assistant/status", response_model=AssistantStatusOut)
def assistant_status():
    return AssistantStatusOut(
        configured=gigachat_client.is_configured,
        modes=["fast", "thinking"],
        context_chars_limit=settings.rag_max_context_chars,
        top_k_paragraphs=settings.rag_top_k_paragraphs,
    )


@router.post("/assistant/ask", response_model=AssistantAskResponse)
def ask_assistant(
    payload: AssistantAskRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = payload.query.strip()
    if len(query) < 2:
        raise HTTPException(status_code=400, detail="Введите вопрос длиной не менее 2 символов.")

    detected_disc, answer, used_gigachat, notice, chars_used, sources, selected = _run_rag_and_llm(
        db=db,
        query=query,
        discipline_slug=payload.discipline_slug,
        topic_id=payload.topic_id,
        mode=payload.mode,
    )

    db.add(
        ChatLog(
            user_query=query,
            detected_discipline=detected_disc.title if detected_disc else None,
            used_paragraph_ids=",".join(str(s.paragraph.id) for s in selected),
            assistant_reply=answer,
            used_gigachat=1 if used_gigachat else 0,
        )
    )
    db.commit()

    return AssistantAskResponse(
        answer=answer,
        used_gigachat=used_gigachat,
        mode=payload.mode,
        detected_discipline_slug=detected_disc.slug if detected_disc else None,
        detected_discipline_title=detected_disc.title if detected_disc else None,
        context_chars_used=chars_used,
        context_chars_limit=settings.rag_max_context_chars,
        sources=sources,
        notice=notice,
    )


# --- Persisted AI Chat Sessions (for the Discipline Workspace Left Sidebar) ---
def _serialize_message(m: ChatSessionMessage) -> ChatMessageOut:
    sources = []
    if m.sources_json:
        try:
            sources = [RetrievedSourceOut(**s) for s in json.loads(m.sources_json)]
        except Exception:
            sources = []
    return ChatMessageOut(
        id=m.id,
        role=m.role,
        content=m.content,
        mode=m.mode,
        detected_discipline=m.detected_discipline,
        context_chars_used=m.context_chars_used or 0,
        context_chars_limit=m.context_chars_limit or settings.rag_max_context_chars,
        notice=m.notice,
        sources=sources,
        created_at=m.created_at,
    )


@router.get("/chats", response_model=List[ChatSessionOut])
def list_chats(
    discipline_slug: Optional[str] = Query(default=None),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    q = (
        db.query(ChatSession)
        .options(joinedload(ChatSession.messages))
        .filter(ChatSession.user_id == user.id)
    )
    if discipline_slug:
        q = q.filter(ChatSession.discipline_slug == discipline_slug)
    sessions = q.order_by(ChatSession.updated_at.desc(), ChatSession.id.desc()).all()
    return [
        ChatSessionOut(
            id=s.id,
            discipline_slug=s.discipline_slug,
            title=s.title,
            created_at=s.created_at,
            updated_at=s.updated_at,
            messages_count=len(s.messages),
        )
        for s in sessions
    ]


@router.post("/chats", response_model=ChatSessionDetailOut)
def create_chat(
    payload: ChatSessionCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    sess = ChatSession(
        user_id=user.id,
        discipline_slug=payload.discipline_slug,
        title=(payload.title or "Новый чат").strip()[:120],
    )
    db.add(sess)
    db.commit()
    db.refresh(sess)
    return ChatSessionDetailOut(
        id=sess.id,
        discipline_slug=sess.discipline_slug,
        title=sess.title,
        created_at=sess.created_at,
        updated_at=sess.updated_at,
        messages_count=0,
        messages=[],
    )


@router.get("/chats/{chat_id}", response_model=ChatSessionDetailOut)
def get_chat(
    chat_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    sess = (
        db.query(ChatSession)
        .options(joinedload(ChatSession.messages))
        .filter(ChatSession.id == chat_id)
        .first()
    )
    if not sess:
        raise HTTPException(status_code=404, detail="Чат не найден")
    if sess.user_id != user.id:
        raise HTTPException(status_code=403, detail="Нет доступа к этому чату")
    return ChatSessionDetailOut(
        id=sess.id,
        discipline_slug=sess.discipline_slug,
        title=sess.title,
        created_at=sess.created_at,
        updated_at=sess.updated_at,
        messages_count=len(sess.messages),
        messages=[_serialize_message(m) for m in sess.messages],
    )


@router.post("/chats/{chat_id}/messages", response_model=ChatSessionDetailOut)
def send_chat_message(
    chat_id: int,
    payload: ChatMessageSendRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = payload.query.strip()
    if len(query) < 2:
        raise HTTPException(status_code=400, detail="Введите сообщение длиной от 2 символов")

    sess = (
        db.query(ChatSession)
        .options(joinedload(ChatSession.messages))
        .filter(ChatSession.id == chat_id)
        .first()
    )
    if not sess:
        raise HTTPException(status_code=404, detail="Чат не найден")
    if sess.user_id != user.id:
        raise HTTPException(status_code=403, detail="Нет доступа к этому чату")

    is_first_message = len(sess.messages) == 0

    user_msg = ChatSessionMessage(
        session_id=sess.id,
        role="user",
        content=query,
        mode=payload.mode,
    )
    db.add(user_msg)

    detected_disc, answer, used_gigachat, notice, chars_used, sources, _ = _run_rag_and_llm(
        db=db,
        query=query,
        discipline_slug=sess.discipline_slug,
        topic_id=payload.topic_id,
        mode=payload.mode,
    )

    # AI-generated concise 2-6 word chat title on the first message
    if is_first_message and sess.title == "Новый чат":
        sess.title = gigachat_client.generate_chat_title(query, answer)

    ai_msg = ChatSessionMessage(
        session_id=sess.id,
        role="assistant",
        content=answer,
        mode=payload.mode,
        detected_discipline=detected_disc.title if detected_disc else None,
        context_chars_used=chars_used,
        context_chars_limit=settings.rag_max_context_chars,
        notice=notice,
        sources_json=json.dumps([s.model_dump() for s in sources], ensure_ascii=False),
    )
    db.add(ai_msg)
    sess.updated_at = datetime.utcnow()
    db.commit()

    sess = (
        db.query(ChatSession)
        .options(joinedload(ChatSession.messages))
        .filter(ChatSession.id == chat_id)
        .first()
    )
    return ChatSessionDetailOut(
        id=sess.id,
        discipline_slug=sess.discipline_slug,
        title=sess.title,
        created_at=sess.created_at,
        updated_at=sess.updated_at,
        messages_count=len(sess.messages),
        messages=[_serialize_message(m) for m in sess.messages],
    )


@router.delete("/chats/{chat_id}")
def delete_chat(
    chat_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    sess = db.query(ChatSession).filter(ChatSession.id == chat_id).first()
    if not sess:
        raise HTTPException(status_code=404, detail="Чат не найден")
    if sess.user_id != user.id:
        raise HTTPException(status_code=403, detail="Нет доступа к этому чату")
    db.delete(sess)
    db.commit()
    return {"deleted": True}
