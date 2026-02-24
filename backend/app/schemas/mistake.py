from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime, date


class SubjectResponse(BaseModel):
    id: int
    name: str

    class Config:
        from_attributes = True


class MistakeImageResponse(BaseModel):
    id: int
    image_path: str
    image_type: str
    sort_order: int

    class Config:
        from_attributes = True


class MistakeCreate(BaseModel):
    subject_id: int
    source: Optional[str] = None
    source_date: Optional[date] = None


class MistakeUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    user_answer: Optional[str] = None
    source: Optional[str] = None
    source_date: Optional[date] = None


class MistakeResponse(BaseModel):
    id: int
    user_id: int
    subject_id: int
    title: Optional[str]
    content: Optional[str]
    correct_answer: Optional[str]
    user_answer: Optional[str]
    analysis: Optional[str]
    knowledge_points: Optional[List[str]]
    chapter: Optional[str]
    question_type: Optional[str]
    source: Optional[str]
    source_date: Optional[date]
    status: str
    created_at: datetime
    updated_at: datetime
    images: List[MistakeImageResponse] = []

    class Config:
        from_attributes = True


class RedoRequest(BaseModel):
    user_answer: str


class RedoRecordResponse(BaseModel):
    id: int
    user_answer: Optional[str]
    is_correct: bool
    redo_at: datetime

    class Config:
        from_attributes = True


class PracticeQuestionResponse(BaseModel):
    id: int
    question_content: Optional[str]
    correct_answer: Optional[str]
    user_answer: Optional[str]
    is_correct: Optional[bool]
    created_at: datetime
    answered_at: Optional[datetime]

    class Config:
        from_attributes = True


class PracticeAnswerRequest(BaseModel):
    user_answer: str
