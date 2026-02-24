from sqlalchemy import Column, Integer, String, Text, DateTime, Enum, ForeignKey, Boolean, Date, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base
from datetime import datetime
import enum


class MistakeStatus(str, enum.Enum):
    ORIGINAL = "original"
    REDONE = "redone"
    MASTERED = "mastered"


class ImageType(str, enum.Enum):
    ORIGINAL = "original"
    REDO = "redo"
    PRACTICE = "practice"


class ReminderType(str, enum.Enum):
    MISTAKE_REVIEW = "mistake_review"
    WEAK_POINT_PRACTICE = "weak_point_practice"
    DAILY_STUDY = "daily_study"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    grade = Column(String(20), nullable=False)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    mistakes = relationship("Mistake", back_populates="user")
    weak_points = relationship("UserWeakPoint", back_populates="user")
    tags = relationship("Tag", back_populates="user")
    statistics = relationship("StudyStatistic", back_populates="user")
    reminders = relationship("Reminder", back_populates="user")
    api_keys = relationship("APIKey", back_populates="user")


class Subject(Base):
    __tablename__ = "subjects"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), nullable=False)
    created_at = Column(DateTime, server_default=func.now())

    mistakes = relationship("Mistake", back_populates="subject")
    knowledge_points = relationship("KnowledgePoint", back_populates="subject")


class Mistake(Base):
    __tablename__ = "mistakes"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    subject_id = Column(Integer, ForeignKey("subjects.id"), nullable=False)
    title = Column(Text)
    content = Column(Text)
    correct_answer = Column(Text)
    user_answer = Column(Text)
    analysis = Column(Text)
    knowledge_points = Column(JSON)
    chapter = Column(String(100))
    question_type = Column(String(50))
    source = Column(String(200))
    source_date = Column(Date)
    status = Column(Enum(MistakeStatus), default=MistakeStatus.ORIGINAL)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    user = relationship("User", back_populates="mistakes")
    subject = relationship("Subject", back_populates="mistakes")
    images = relationship("MistakeImage", back_populates="mistake", cascade="all, delete-orphan")
    redo_records = relationship("RedoRecord", back_populates="mistake", cascade="all, delete-orphan")
    practice_questions = relationship("PracticeQuestion", back_populates="mistake", cascade="all, delete-orphan")
    tags = relationship("Tag", secondary="mistake_tags", back_populates="mistakes")
    reminders = relationship("Reminder", back_populates="mistake", cascade="all, delete-orphan")


class MistakeImage(Base):
    __tablename__ = "mistake_images"

    id = Column(Integer, primary_key=True, index=True)
    mistake_id = Column(Integer, ForeignKey("mistakes.id"), nullable=False)
    image_path = Column(String(500), nullable=False)
    image_type = Column(Enum(ImageType), default=ImageType.ORIGINAL)
    sort_order = Column(Integer, default=0)
    created_at = Column(DateTime, server_default=func.now())

    mistake = relationship("Mistake", back_populates="images")


class RedoRecord(Base):
    __tablename__ = "redo_records"

    id = Column(Integer, primary_key=True, index=True)
    mistake_id = Column(Integer, ForeignKey("mistakes.id"), nullable=False)
    user_answer = Column(Text)
    is_correct = Column(Boolean, default=False)
    redo_at = Column(DateTime, server_default=func.now())

    mistake = relationship("Mistake", back_populates="redo_records")


class PracticeQuestion(Base):
    __tablename__ = "practice_questions"

    id = Column(Integer, primary_key=True, index=True)
    mistake_id = Column(Integer, ForeignKey("mistakes.id"), nullable=False)
    question_content = Column(Text)
    correct_answer = Column(Text)
    user_answer = Column(Text)
    is_correct = Column(Boolean)
    created_at = Column(DateTime, server_default=func.now())
    answered_at = Column(DateTime)

    mistake = relationship("Mistake", back_populates="practice_questions")


class KnowledgePoint(Base):
    __tablename__ = "knowledge_points"

    id = Column(Integer, primary_key=True, index=True)
    subject_id = Column(Integer, ForeignKey("subjects.id"), nullable=False)
    name = Column(String(100), nullable=False)
    chapter = Column(String(100))
    created_at = Column(DateTime, server_default=func.now())

    subject = relationship("Subject", back_populates="knowledge_points")
    user_weak_points = relationship("UserWeakPoint", back_populates="knowledge_point")


class UserWeakPoint(Base):
    __tablename__ = "user_weak_points"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    knowledge_point_id = Column(Integer, ForeignKey("knowledge_points.id"), nullable=False)
    mistake_count = Column(Integer, default=0)
    mastered_count = Column(Integer, default=0)
    last_mistake_at = Column(DateTime)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    user = relationship("User", back_populates="weak_points")
    knowledge_point = relationship("KnowledgePoint", back_populates="user_weak_points")


class Tag(Base):
    __tablename__ = "tags"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name = Column(String(50), nullable=False)
    color = Column(String(20))
    created_at = Column(DateTime, server_default=func.now())

    user = relationship("User", back_populates="tags")
    mistakes = relationship("Mistake", secondary="mistake_tags", back_populates="tags")


class MistakeTag(Base):
    __tablename__ = "mistake_tags"

    mistake_id = Column(Integer, ForeignKey("mistakes.id"), primary_key=True)
    tag_id = Column(Integer, ForeignKey("tags.id"), primary_key=True)
    created_at = Column(DateTime, server_default=func.now())


class StudyStatistic(Base):
    __tablename__ = "study_statistics"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    stat_date = Column(Date, nullable=False)
    mistakes_added = Column(Integer, default=0)
    mistakes_redone = Column(Integer, default=0)
    mistakes_mastered = Column(Integer, default=0)
    study_duration = Column(Integer, default=0)
    created_at = Column(DateTime, server_default=func.now())

    user = relationship("User", back_populates="statistics")


class Reminder(Base):
    __tablename__ = "reminders"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    mistake_id = Column(Integer, ForeignKey("mistakes.id"), nullable=True)
    reminder_type = Column(Enum(ReminderType), nullable=False)
    reminder_time = Column(DateTime, nullable=False)
    is_sent = Column(Boolean, default=False)
    message = Column(Text)
    created_at = Column(DateTime, server_default=func.now())

    user = relationship("User", back_populates="reminders")
    mistake = relationship("Mistake", back_populates="reminders")


class APIKey(Base):
    __tablename__ = "api_keys"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    key = Column(String(100), unique=True, nullable=False, index=True)
    name = Column(String(100), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, server_default=func.now())
    last_used_at = Column(DateTime, nullable=True)
    expires_at = Column(DateTime, nullable=True)

    user = relationship("User", back_populates="api_keys")

