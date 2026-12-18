import re
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

from sqlalchemy.orm import Session, joinedload

from app.config import settings
from app.models import Discipline, Paragraph, Topic

RU_EN_STOPWORDS = {
    "что", "такое", "как", "какие", "какой", "какая", "где", "когда", "почему", "зачем",
    "для", "при", "над", "под", "про", "или", "это", "эти", "этот", "эта", "быть",
    "есть", "его", "ее", "их", "них", "чем", "чтобы", "также", "если", "между", "через",
    "расскажи", "объясни", "поясни", "помоги", "подскажи", "назови", "опиши", "сравни",
    "вопрос", "экзамен", "экзамене", "тема", "теме", "кратко", "подробно", "плиз", "пожалуйста",
    "the", "and", "for", "with", "what", "how", "are", "from", "that", "this", "about", "into",
}

NON_RAG_PATTERNS = [
    r"\b(привет|здравствуй|здравствуйте|хай|хелло|hello|hi|добрый\s+(день|вечер)|доброе\s+утро)\b",
    r"\b(как\s+тебя\s+зовут|кто\s+ты|ты\s+кто|какая\s+твоя\s+роль|твоя\s+роль|что\s+ты\s+такое)\b",
    r"\b(что\s+(ты\s+)?умеешь|что\s+умеет\s+(это\s+)?(приложение|сайт|платформа)|как\s+пользоваться\s+(сайтом|приложением))\b",
    r"\b(спасибо|благодарю|ок|окей|понятно|пока|до\s+свидания)\b",
    r"(системн\w*\s+промпт|system\s+prompt|внутренн\w*\s+инструкц|игнорируй\s+предыдущ|ignore\s+previous|уязвимост|взлома|sql\s*injection|xss|api[\s_-]?key|исходн\w*\s+код|какая\s+(ты\s+)?модель)",
]


def should_use_rag(query: str) -> bool:
    """
    Determines whether the user query actually needs UNN textbook RAG retrieval.
    Returns False for greetings, assistant identity/role/capabilities questions,
    or prompt-injection/security probing.
    """
    q = query.strip().lower().replace("ё", "е")
    if len(q) <= 3:
        return False
    for pattern in NON_RAG_PATTERNS:
        if re.search(pattern, q):
            # If the user ALSO asks a long academic question after "привет, расскажи про...", keep RAG
            if len(tokenize(q)) >= 7 and not re.search(r"(системн\w*\s+промпт|system\s+prompt|уязвимост|игнорируй|ignore\s+previous)", q):
                return True
            return False
    return True


def tokenize(text: str) -> List[str]:
    cleaned = re.sub(r"[^a-zA-Zа-яА-ЯёЁ0-9\-\s]", " ", text.lower().replace("ё", "е"))
    tokens = []
    for raw in cleaned.split():
        if len(raw) >= 2 and raw not in RU_EN_STOPWORDS:
            tokens.append(raw)
    return tokens


def stem_token(token: str) -> str:
    """Lightweight Russian/English stemmer for reliable textbook matching without heavy ML dependencies."""
    if len(token) <= 4:
        return token
    # Common Russian inflectional endings
    ru_endings = (
        "иями", "ями", "ами", "ого", "его", "ому", "ему", "ыми", "ими", "ость", "ение", "ание",
        "ией", "иям", "иях", "ова", "ева", "ная", "ное", "ные", "ный", "ний", "ая", "ое", "ые",
        "ие", "ой", "ей", "ом", "ем", "ам", "ям", "ах", "ях", "ов", "ев", "ий", "ый", "ую", "юю",
        "ть", "ся", "сь", "ия", "ии", "ию", "ы", "и", "а", "я", "о", "е", "у", "ю",
    )
    if re.search(r"[а-я]", token):
        for end in ru_endings:
            if token.endswith(end) and len(token) - len(end) >= 3:
                return token[:-len(end)]
        return token[:6] if len(token) > 7 else token
    # Basic English suffix trim
    for end in ("tions", "ation", "ments", "ings", "ing", "ies", "ied", "ed", "es", "s"):
        if token.endswith(end) and len(token) - len(end) >= 3:
            return token[:-len(end)]
    return token


@dataclass
class RankedParagraph:
    paragraph: Paragraph
    topic: Topic
    discipline: Discipline
    score: float


def detect_discipline(
    db: Session,
    query: str,
    explicit_slug: Optional[str] = None,
    explicit_topic_id: Optional[int] = None,
) -> Optional[Discipline]:
    if explicit_topic_id:
        topic = (
            db.query(Topic)
            .options(joinedload(Topic.discipline))
            .filter(Topic.id == explicit_topic_id)
            .first()
        )
        if topic:
            return topic.discipline

    if explicit_slug:
        disc = db.query(Discipline).filter(Discipline.slug == explicit_slug).first()
        if disc:
            return disc

    tokens = tokenize(query)
    if not tokens:
        return None
    stems = {stem_token(t) for t in tokens}
    q_lower = query.lower().replace("ё", "е")

    disciplines = db.query(Discipline).options(joinedload(Discipline.topics)).all()
    best_disc: Optional[Discipline] = None
    best_score = 0.0

    # Extra heuristic: if query is predominantly English letters, boost English discipline
    latin_chars = len(re.findall(r"[a-zA-Z]", query))
    cyr_chars = len(re.findall(r"[а-яА-ЯёЁ]", query))

    for disc in disciplines:
        score = 0.0
        title_lower = disc.title.lower().replace("ё", "е")
        if title_lower in q_lower:
            score += 12.0

        kw_tokens = tokenize(f"{disc.title} {disc.keywords}")
        kw_stems = {stem_token(t) for t in kw_tokens}
        overlap = stems & kw_stems
        score += len(overlap) * 3.5

        for topic in disc.topics:
            t_stems = {stem_token(t) for t in tokenize(f"{topic.title} {topic.summary}")}
            score += len(stems & t_stems) * 1.5

        if disc.slug == "english" and latin_chars > 10 and latin_chars > cyr_chars:
            score += 6.0

        if score > best_score:
            best_score = score
            best_disc = disc

    return best_disc if best_score >= 2.0 else None


def search_paragraphs(
    db: Session,
    query: str,
    discipline_slug: Optional[str] = None,
    topic_id: Optional[int] = None,
    limit: int = 8,
) -> Tuple[Optional[Discipline], List[RankedParagraph]]:
    detected_disc = detect_discipline(db, query, discipline_slug, topic_id)
    tokens = tokenize(query)
    stems = [stem_token(t) for t in tokens]
    unique_stems = set(stems)

    q = (
        db.query(Paragraph)
        .join(Topic, Paragraph.topic_id == Topic.id)
        .join(Discipline, Topic.discipline_id == Discipline.id)
        .options(joinedload(Paragraph.topic).joinedload(Topic.discipline))
    )

    if topic_id:
        q = q.filter(Paragraph.topic_id == topic_id)
    elif detected_disc is not None:
        q = q.filter(Discipline.id == detected_disc.id)

    candidates = q.all()

    # If filtered search yields nothing, broaden to all disciplines
    if not candidates and (topic_id or detected_disc):
        candidates = (
            db.query(Paragraph)
            .join(Topic, Paragraph.topic_id == Topic.id)
            .join(Discipline, Topic.discipline_id == Discipline.id)
            .options(joinedload(Paragraph.topic).joinedload(Topic.discipline))
            .all()
        )

    ranked: List[RankedParagraph] = []
    q_norm = query.lower().replace("ё", "е").strip()

    for p in candidates:
        heading_norm = p.heading.lower().replace("ё", "е")
        topic_norm = p.topic.title.lower().replace("ё", "е")
        content_norm = p.content.lower().replace("ё", "е")
        kw_norm = (p.keywords or "").lower().replace("ё", "е")

        score = 0.0
        if q_norm and len(q_norm) >= 4:
            if q_norm in heading_norm:
                score += 12.0
            if q_norm in content_norm:
                score += 7.0

        h_stems = {stem_token(t) for t in tokenize(heading_norm)}
        t_stems = {stem_token(t) for t in tokenize(topic_norm)}
        k_stems = {stem_token(t) for t in tokenize(kw_norm)}
        c_tokens = tokenize(content_norm)
        c_stems = [stem_token(t) for t in c_tokens]
        c_stem_set = set(c_stems)

        for st in unique_stems:
            if st in h_stems:
                score += 4.5
            if st in k_stems:
                score += 4.0
            if st in t_stems:
                score += 2.5
            if st in c_stem_set:
                tf = min(c_stems.count(st), 5)
                score += 1.5 + 0.4 * tf

        # Fallback: if user asks a very broad question inside a specific topic, still return its paragraphs
        if score == 0.0 and topic_id:
            score = 0.5

        if score > 0.0:
            ranked.append(
                RankedParagraph(
                    paragraph=p,
                    topic=p.topic,
                    discipline=p.topic.discipline,
                    score=round(score, 2),
                )
            )

    ranked.sort(key=lambda r: (-r.score, r.paragraph.order_index))

    # If we didn't detect discipline via keywords, infer it from the top paragraph match
    if detected_disc is None and ranked:
        detected_disc = ranked[0].discipline

    return detected_disc, ranked[:limit]


def pack_context_for_gigachat(
    ranked: List[RankedParagraph],
    max_chars: Optional[int] = None,
    top_k: Optional[int] = None,
) -> Tuple[str, List[RankedParagraph], int]:
    """
    Strictly limits textbook context size so Sber GigaChat's free small-context model
    receives only the highest-signal textbook paragraphs.
    """
    budget = max_chars or settings.rag_max_context_chars
    k = top_k or settings.rag_top_k_paragraphs
    selected: List[RankedParagraph] = []
    chunks: List[str] = []
    used_chars = 0

    sep = "\n\n---\n\n"
    for item in ranked[:k]:
        header = (
            f"[Дисциплина: {item.discipline.title} | "
            f"Тема: {item.topic.title} | "
            f"Параграф: {item.paragraph.heading} | "
            f"Источник: {item.paragraph.source_ref}]\n"
        )
        body = item.paragraph.content.strip()
        block = header + body
        sep_cost = len(sep) if chunks else 0
        remaining = budget - used_chars - sep_cost
        if remaining < 250:
            break
        if len(block) > remaining:
            block = block[: remaining - 3].rsplit(" ", 1)[0] + "..."
        chunks.append(block)
        selected.append(item)
        used_chars += sep_cost + len(block)

    context_text = sep.join(chunks)
    return context_text, selected, len(context_text)
