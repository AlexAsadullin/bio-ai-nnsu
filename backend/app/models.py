from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime, Index
from sqlalchemy.orm import relationship

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(200), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    name = Column(String(150), nullable=False)
    unn_group = Column(String(80), nullable=False, default="")
    study_program = Column(String(200), nullable=False, default="06.03.01 Биология")
    avatar_url = Column(String(300), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    sessions = relationship("UserSession", back_populates="user", cascade="all, delete-orphan")
    chats = relationship("ChatSession", back_populates="user", cascade="all, delete-orphan")


class UserSession(Base):
    __tablename__ = "user_sessions"

    id = Column(Integer, primary_key=True, index=True)
    token = Column(String(128), unique=True, nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="sessions")


class Discipline(Base):
    __tablename__ = "disciplines"

    id = Column(Integer, primary_key=True, index=True)
    slug = Column(String(100), unique=True, nullable=False, index=True)
    title = Column(String(200), nullable=False)
    short_title = Column(String(120), nullable=False)
    semester = Column(String(60), nullable=False)
    credits = Column(String(60), nullable=False)
    exam_type = Column(String(60), nullable=False)
    department = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    image_asset = Column(String(200), nullable=False)
    keywords = Column(Text, nullable=False, default="")
    order_index = Column(Integer, default=0)

    topics = relationship(
        "Topic",
        back_populates="discipline",
        cascade="all, delete-orphan",
        order_by="Topic.order_index",
    )
    textbooks = relationship(
        "Textbook",
        back_populates="discipline",
        cascade="all, delete-orphan",
    )


class Topic(Base):
    __tablename__ = "topics"

    id = Column(Integer, primary_key=True, index=True)
    discipline_id = Column(Integer, ForeignKey("disciplines.id", ondelete="CASCADE"), nullable=False, index=True)
    code = Column(String(40), nullable=False)
    title = Column(String(250), nullable=False)
    summary = Column(Text, nullable=False)
    hours = Column(String(60), nullable=True)
    order_index = Column(Integer, default=0)

    discipline = relationship("Discipline", back_populates="topics")
    paragraphs = relationship(
        "Paragraph",
        back_populates="topic",
        cascade="all, delete-orphan",
        order_by="Paragraph.order_index",
    )
    exam_questions = relationship(
        "ExamQuestion",
        back_populates="topic",
        cascade="all, delete-orphan",
        order_by="ExamQuestion.id",
    )


class Paragraph(Base):
    __tablename__ = "paragraphs"

    id = Column(Integer, primary_key=True, index=True)
    topic_id = Column(Integer, ForeignKey("topics.id", ondelete="CASCADE"), nullable=False, index=True)
    heading = Column(String(250), nullable=False)
    content = Column(Text, nullable=False)
    source_ref = Column(String(250), nullable=False, default="")
    keywords = Column(Text, nullable=False, default="")
    order_index = Column(Integer, default=0)

    topic = relationship("Topic", back_populates="paragraphs")


class ExamQuestion(Base):
    __tablename__ = "exam_questions"

    id = Column(Integer, primary_key=True, index=True)
    topic_id = Column(Integer, ForeignKey("topics.id", ondelete="CASCADE"), nullable=False, index=True)
    question = Column(Text, nullable=False)
    short_answer = Column(Text, nullable=False)
    difficulty = Column(String(30), default="базовый")

    topic = relationship("Topic", back_populates="exam_questions")


class Textbook(Base):
    __tablename__ = "textbooks"

    id = Column(Integer, primary_key=True, index=True)
    discipline_id = Column(Integer, ForeignKey("disciplines.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(300), nullable=False)
    authors = Column(String(250), nullable=False)
    year = Column(String(20), nullable=False)
    category = Column(String(80), nullable=False, default="Основная литература")
    file_name = Column(String(250), nullable=True)
    external_url = Column(String(500), nullable=True)
    description = Column(Text, nullable=False, default="")

    discipline = relationship("Discipline", back_populates="textbooks")


class ChatSession(Base):
    __tablename__ = "chat_sessions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=True, index=True)
    discipline_slug = Column(String(100), nullable=True, index=True)
    title = Column(String(200), nullable=False, default="Новый чат")
    deleted_at = Column(DateTime, nullable=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="chats")
    messages = relationship(
        "ChatSessionMessage",
        back_populates="session",
        cascade="all, delete-orphan",
        order_by="ChatSessionMessage.id",
    )


class ChatSessionMessage(Base):
    __tablename__ = "chat_session_messages"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("chat_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    role = Column(String(20), nullable=False)  # 'user' | 'assistant'
    content = Column(Text, nullable=False)
    mode = Column(String(20), nullable=True)
    detected_discipline = Column(String(150), nullable=True)
    context_chars_used = Column(Integer, default=0)
    context_chars_limit = Column(Integer, default=3800)
    notice = Column(Text, nullable=True)
    sources_json = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    session = relationship("ChatSession", back_populates="messages")


class ChatLog(Base):
    __tablename__ = "chat_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_query = Column(Text, nullable=False)
    detected_discipline = Column(String(120), nullable=True)
    used_paragraph_ids = Column(String(200), nullable=True)
    assistant_reply = Column(Text, nullable=False)
    used_gigachat = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)


Index("idx_paragraph_topic", Paragraph.topic_id, Paragraph.order_index)
