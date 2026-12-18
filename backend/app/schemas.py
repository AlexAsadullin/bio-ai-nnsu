from datetime import datetime
from typing import List, Literal, Optional
from pydantic import BaseModel


# --- Auth & Profile ---
class RegisterRequest(BaseModel):
    name: str
    unn_group: str
    email: str
    password: str
    password_confirm: str
    study_program: str


class LoginRequest(BaseModel):
    email: str
    password: str


class UserOut(BaseModel):
    id: int
    email: str
    name: str
    unn_group: str
    study_program: str
    avatar_url: Optional[str] = None

    class Config:
        from_attributes = True


class AuthResponse(BaseModel):
    token: str
    user: UserOut


class ProfileUpdateRequest(BaseModel):
    name: str
    unn_group: str
    study_program: str
    email: str


# --- Curriculum ---
class SubtopicOut(BaseModel):
    id: int
    heading: str
    source_ref: str

    class Config:
        from_attributes = True


class ParagraphOut(BaseModel):
    id: int
    topic_id: int
    heading: str
    content: str
    source_ref: str
    order_index: int

    class Config:
        from_attributes = True


class ExamQuestionOut(BaseModel):
    id: int
    topic_id: int
    question: str
    short_answer: str
    difficulty: str

    class Config:
        from_attributes = True


class TopicSummaryOut(BaseModel):
    id: int
    discipline_id: int
    code: str
    title: str
    summary: str
    hours: Optional[str] = None
    order_index: int
    paragraphs_count: int = 0
    questions_count: int = 0
    subtopics: List[SubtopicOut] = []

    class Config:
        from_attributes = True


class TopicDetailOut(BaseModel):
    id: int
    discipline_id: int
    discipline_slug: str
    discipline_title: str
    code: str
    title: str
    summary: str
    hours: Optional[str] = None
    order_index: int
    paragraphs: List[ParagraphOut] = []
    exam_questions: List[ExamQuestionOut] = []


class TextbookOut(BaseModel):
    id: int
    discipline_id: int
    discipline_slug: str = ""
    discipline_title: str = ""
    title: str
    authors: str
    year: str
    category: str
    file_name: Optional[str] = None
    download_url: Optional[str] = None
    external_url: Optional[str] = None
    description: str

    class Config:
        from_attributes = True


class DisciplineCardOut(BaseModel):
    id: int
    slug: str
    title: str
    short_title: str
    semester: str
    credits: str
    exam_type: str
    department: str
    description: str
    image_asset: str
    topics_count: int = 0
    paragraphs_count: int = 0
    questions_count: int = 0
    unn_textbook_url: str = "https://e-lib.unn.ru"

    class Config:
        from_attributes = True


class DisciplineDetailOut(DisciplineCardOut):
    topics: List[TopicSummaryOut] = []
    textbooks: List[TextbookOut] = []


class SearchResultItem(BaseModel):
    paragraph_id: int
    topic_id: int
    topic_title: str
    discipline_slug: str
    discipline_title: str
    heading: str
    snippet: str
    source_ref: str
    score: float


class SearchResponse(BaseModel):
    query: str
    detected_discipline_slug: Optional[str] = None
    detected_discipline_title: Optional[str] = None
    total: int
    results: List[SearchResultItem]


# --- Assistant & Persisted Chat Sessions ---
class AssistantAskRequest(BaseModel):
    query: str
    discipline_slug: Optional[str] = None
    topic_id: Optional[int] = None
    mode: Literal["fast", "thinking"] = "fast"


class RetrievedSourceOut(BaseModel):
    paragraph_id: int
    topic_id: int
    topic_title: str
    discipline_slug: str
    discipline_title: str
    heading: str
    excerpt: str
    source_ref: str
    score: float


class AssistantAskResponse(BaseModel):
    answer: str
    used_gigachat: bool
    mode: Literal["fast", "thinking"]
    detected_discipline_slug: Optional[str] = None
    detected_discipline_title: Optional[str] = None
    context_chars_used: int
    context_chars_limit: int
    sources: List[RetrievedSourceOut] = []
    notice: Optional[str] = None


class AssistantStatusOut(BaseModel):
    configured: bool
    modes: List[str] = ["fast", "thinking"]
    context_chars_limit: int
    top_k_paragraphs: int


class ChatSessionCreate(BaseModel):
    discipline_slug: Optional[str] = None
    title: Optional[str] = None


class ChatMessageOut(BaseModel):
    id: int
    role: str
    content: str
    mode: Optional[str] = None
    detected_discipline: Optional[str] = None
    context_chars_used: int = 0
    context_chars_limit: int = 3800
    notice: Optional[str] = None
    sources: List[RetrievedSourceOut] = []
    created_at: datetime


class ChatSessionOut(BaseModel):
    id: int
    discipline_slug: Optional[str] = None
    title: str
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime] = None
    days_left: Optional[int] = None
    messages_count: int = 0


class ChatSessionDetailOut(ChatSessionOut):
    messages: List[ChatMessageOut] = []


class ChatMessageSendRequest(BaseModel):
    query: str
    mode: Literal["fast", "thinking"] = "fast"
    topic_id: Optional[int] = None
