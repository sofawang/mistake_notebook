from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime
from app.database import get_db
from app.models import User, Mistake, PracticeQuestion, RedoRecord, Subject, MistakeImage, ImageType, MistakeStatus
from app.schemas.mistake import PracticeQuestionResponse, PracticeAnswerRequest, RedoRequest, RedoRecordResponse
from app.api.auth import get_current_user_flexible
from app.services.ai_service import ai_service
from app.services.image_service import image_service

router = APIRouter(prefix="/api", tags=["练习与重做"])


@router.post("/mistakes/{mistake_id}/redo", response_model=RedoRecordResponse)
async def redo_mistake(
    mistake_id: int,
    image: UploadFile = File(...),
    current_user: User = Depends(get_current_user_flexible),
    db: Session = Depends(get_db)
):
    """重做错题（上传答案图片）"""
    mistake = db.query(Mistake).filter(
        Mistake.id == mistake_id,
        Mistake.user_id == current_user.id
    ).first()

    if not mistake:
        raise HTTPException(status_code=404, detail="错题不存在")

    # 保存重做图片
    image_path = await image_service.save_image(image)

    # OCR识别答案
    full_path = image_service.get_full_path(image_path)
    user_answer = ai_service.ocr_image(str(full_path))

    # 保存图片记录
    redo_image = MistakeImage(
        mistake_id=mistake.id,
        image_path=image_path,
        image_type=ImageType.REDO,
        sort_order=0
    )
    db.add(redo_image)

    # AI判断答案是否正确
    is_correct = ai_service.check_answer(
        question=mistake.content or "",
        user_answer=user_answer or "",
        correct_answer=mistake.correct_answer or ""
    )

    # 创建重做记录
    redo_record = RedoRecord(
        mistake_id=mistake.id,
        user_answer=user_answer,
        is_correct=is_correct
    )
    db.add(redo_record)

    # 如果正确，更新错题状态
    if is_correct:
        mistake.status = MistakeStatus.REDONE

    db.commit()
    db.refresh(redo_record)
    return redo_record


@router.get("/mistakes/{mistake_id}/redo-history", response_model=List[RedoRecordResponse])
def get_redo_history(
    mistake_id: int,
    current_user: User = Depends(get_current_user_flexible),
    db: Session = Depends(get_db)
):
    """获取重做历史"""
    mistake = db.query(Mistake).filter(
        Mistake.id == mistake_id,
        Mistake.user_id == current_user.id
    ).first()

    if not mistake:
        raise HTTPException(status_code=404, detail="错题不存在")

    records = db.query(RedoRecord).filter(
        RedoRecord.mistake_id == mistake_id
    ).order_by(RedoRecord.redo_at.desc()).all()

    return records


@router.post("/mistakes/{mistake_id}/generate-practice", response_model=List[PracticeQuestionResponse])
def generate_practice_for_mistake(
    mistake_id: int,
    current_user: User = Depends(get_current_user_flexible),
    db: Session = Depends(get_db)
):
    """为错题生成练习题"""
    mistake = db.query(Mistake).filter(
        Mistake.id == mistake_id,
        Mistake.user_id == current_user.id
    ).first()

    if not mistake:
        raise HTTPException(status_code=404, detail="错题不存在")

    if mistake.status != MistakeStatus.REDONE:
        raise HTTPException(status_code=400, detail="只有待巩固状态的题目才能生成练习题")

    subject = db.query(Subject).filter(Subject.id == mistake.subject_id).first()

    # 生成3道练习题
    questions_data = ai_service.generate_similar_questions(
        question_content=mistake.content or "",
        subject=subject.name,
        count=3
    )

    # 保存练习题
    practice_questions = []
    for q_data in questions_data:
        pq = PracticeQuestion(
            mistake_id=mistake.id,
            question_content=q_data.get('question', ''),
            correct_answer=q_data.get('answer', '')
        )
        db.add(pq)
        practice_questions.append(pq)

    db.commit()

    for pq in practice_questions:
        db.refresh(pq)

    return practice_questions


@router.post("/practice/{practice_id}/submit", response_model=PracticeQuestionResponse)
async def submit_practice_answer(
    practice_id: int,
    image: UploadFile = File(...),
    current_user: User = Depends(get_current_user_flexible),
    db: Session = Depends(get_db)
):
    """提交练习题答案"""
    practice = db.query(PracticeQuestion).join(Mistake).filter(
        PracticeQuestion.id == practice_id,
        Mistake.user_id == current_user.id
    ).first()

    if not practice:
        raise HTTPException(status_code=404, detail="练习题不存在")

    # 保存答案图片
    image_path = await image_service.save_image(image)

    # OCR识别答案
    full_path = image_service.get_full_path(image_path)
    user_answer = ai_service.ocr_image(str(full_path))

    # 保存图片记录
    practice_image = MistakeImage(
        mistake_id=practice.mistake_id,
        image_path=image_path,
        image_type=ImageType.PRACTICE,
        sort_order=0
    )
    db.add(practice_image)

    # AI判断答案是否正确
    is_correct = ai_service.check_answer(
        question=practice.question_content or "",
        user_answer=user_answer or "",
        correct_answer=practice.correct_answer or ""
    )

    # 更新练习题
    practice.user_answer = user_answer
    practice.is_correct = is_correct
    practice.answered_at = datetime.now()

    # 检查该错题的所有练习题是否都正确
    all_practices = db.query(PracticeQuestion).filter(
        PracticeQuestion.mistake_id == practice.mistake_id
    ).all()

    if all(p.is_correct for p in all_practices if p.is_correct is not None):
        # 所有练习题都正确，更新错题状态为已掌握
        mistake = db.query(Mistake).filter(Mistake.id == practice.mistake_id).first()
        if mistake:
            mistake.status = MistakeStatus.MASTERED

    db.commit()
    db.refresh(practice)
    return practice


@router.post("/weak-points/{knowledge_point_id}/generate-practice", response_model=List[PracticeQuestionResponse])
def generate_practice_for_weak_point(
    knowledge_point_id: int,
    current_user: User = Depends(get_current_user_flexible),
    db: Session = Depends(get_db)
):
    """为知识薄弱点生成练习题"""
    from app.models import KnowledgePoint, UserWeakPoint

    # 验证知识点
    weak_point = db.query(UserWeakPoint).filter(
        UserWeakPoint.user_id == current_user.id,
        UserWeakPoint.knowledge_point_id == knowledge_point_id
    ).first()

    if not weak_point:
        raise HTTPException(status_code=404, detail="知识薄弱点不存在")

    kp = db.query(KnowledgePoint).filter(KnowledgePoint.id == knowledge_point_id).first()
    subject = db.query(Subject).filter(Subject.id == kp.subject_id).first()

    # 找一道该知识点的错题作为参考
    mistake = db.query(Mistake).filter(
        Mistake.user_id == current_user.id,
        Mistake.subject_id == kp.subject_id
    ).first()

    if not mistake:
        raise HTTPException(status_code=404, detail="没有找到相关错题")

    # 生成练习题
    questions_data = ai_service.generate_similar_questions(
        question_content=f"知识点：{kp.name}\n章节：{kp.chapter}",
        subject=subject.name,
        count=3
    )

    # 保存练习题（关联到第一道错题）
    practice_questions = []
    for q_data in questions_data:
        pq = PracticeQuestion(
            mistake_id=mistake.id,
            question_content=q_data.get('question', ''),
            correct_answer=q_data.get('answer', '')
        )
        db.add(pq)
        practice_questions.append(pq)

    db.commit()

    for pq in practice_questions:
        db.refresh(pq)

    return practice_questions
