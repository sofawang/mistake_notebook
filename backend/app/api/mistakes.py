from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import date, datetime
from app.database import get_db
from app.models import User, Mistake, MistakeImage, Subject, KnowledgePoint, UserWeakPoint, MistakeStatus, ImageType
from app.schemas.mistake import (
    MistakeResponse, MistakeUpdate, RedoRequest, RedoRecordResponse
)
from app.api.auth import get_current_user_flexible
from app.services.ai_service import ai_service
from app.services.image_service import image_service
import json

router = APIRouter(prefix="/api/mistakes", tags=["错题管理"])


@router.post("", response_model=MistakeResponse)
async def create_mistake(
    subject_id: int = Form(...),
    source: Optional[str] = Form(None),
    source_date: Optional[str] = Form(None),
    images: List[UploadFile] = File(...),
    current_user: User = Depends(get_current_user_flexible),
    db: Session = Depends(get_db)
):
    """创建错题（上传图片并OCR识别）"""
    # 验证科目
    subject = db.query(Subject).filter(Subject.id == subject_id).first()
    if not subject:
        raise HTTPException(status_code=404, detail="科目不存在")

    # 保存图片
    image_paths = await image_service.save_images(images)

    # OCR识别第一张图片，分离原题与原解答
    first_image_path = image_service.get_full_path(image_paths[0])
    ocr_result = ai_service.ocr_image_split(str(first_image_path))

    if not ocr_result or not ocr_result.get("question"):
        raise HTTPException(status_code=500, detail="OCR识别失败")

    # 创建错题记录：content 存原题，user_answer 存学生原始解答
    mistake = Mistake(
        user_id=current_user.id,
        subject_id=subject_id,
        content=ocr_result["question"],
        user_answer=ocr_result.get("original_answer", ""),
        source=source,
        source_date=date.fromisoformat(source_date) if source_date else None,
        status=MistakeStatus.ORIGINAL
    )
    db.add(mistake)
    db.flush()

    # 保存图片记录
    for idx, path in enumerate(image_paths):
        image = MistakeImage(
            mistake_id=mistake.id,
            image_path=path,
            image_type=ImageType.ORIGINAL,
            sort_order=idx
        )
        db.add(image)

    db.commit()
    db.refresh(mistake)

    # 异步进行AI分析（这里简化为同步）
    # 实际项目中可以使用Celery等任务队列
    _analyze_mistake_async(mistake.id, db)

    return mistake


def _analyze_mistake_async(mistake_id: int, db: Session, include_user_answer: bool = True):
    """异步分析错题。include_user_answer=False 时只将原题送给 AI 重新解答。"""
    mistake = db.query(Mistake).filter(Mistake.id == mistake_id).first()
    if not mistake:
        return

    subject = db.query(Subject).filter(Subject.id == mistake.subject_id).first()

    # 取第一张原始图片，与 OCR 修订文字一起送入 AI
    first_image = db.query(MistakeImage).filter(
        MistakeImage.mistake_id == mistake_id,
        MistakeImage.image_type == ImageType.ORIGINAL
    ).order_by(MistakeImage.sort_order).first()

    image_path = None
    if first_image:
        full_path = image_service.get_full_path(first_image.image_path)
        if full_path.exists():
            image_path = str(full_path)

    # AI分析：重新分析时不传学生原始解答，让 AI 独立解题
    analysis_result = ai_service.analyze_mistake(
        question_content=mistake.content or "",
        user_answer=mistake.user_answer or "" if include_user_answer else "",
        subject=subject.name,
        image_path=image_path
    )

    # 更新错题信息
    mistake.correct_answer = analysis_result.get('correct_answer', '')
    mistake.analysis = analysis_result.get('analysis', '')
    mistake.knowledge_points = analysis_result.get('knowledge_points', [])
    mistake.chapter = analysis_result.get('chapter', '')
    mistake.question_type = analysis_result.get('question_type', '')

    # 更新知识薄弱点
    for kp_name in analysis_result.get('knowledge_points', []):
        # 查找或创建知识点
        kp = db.query(KnowledgePoint).filter(
            KnowledgePoint.subject_id == mistake.subject_id,
            KnowledgePoint.name == kp_name
        ).first()

        if not kp:
            kp = KnowledgePoint(
                subject_id=mistake.subject_id,
                name=kp_name,
                chapter=mistake.chapter
            )
            db.add(kp)
            db.flush()

        # 更新用户薄弱点
        weak_point = db.query(UserWeakPoint).filter(
            UserWeakPoint.user_id == mistake.user_id,
            UserWeakPoint.knowledge_point_id == kp.id
        ).first()

        if not weak_point:
            weak_point = UserWeakPoint(
                user_id=mistake.user_id,
                knowledge_point_id=kp.id,
                mistake_count=1,
                last_mistake_at=datetime.now()
            )
            db.add(weak_point)
        else:
            weak_point.mistake_count += 1
            weak_point.last_mistake_at = datetime.now()

    db.commit()


@router.get("", response_model=List[MistakeResponse])
def get_mistakes(
    subject_id: Optional[int] = None,
    status: Optional[str] = None,
    skip: int = 0,
    limit: int = 50,
    current_user: User = Depends(get_current_user_flexible),
    db: Session = Depends(get_db)
):
    """获取错题列表"""
    query = db.query(Mistake).filter(Mistake.user_id == current_user.id)

    if subject_id:
        query = query.filter(Mistake.subject_id == subject_id)
    if status:
        query = query.filter(Mistake.status == status)

    mistakes = query.order_by(Mistake.created_at.desc()).offset(skip).limit(limit).all()
    return mistakes


@router.get("/{mistake_id}", response_model=MistakeResponse)
def get_mistake(
    mistake_id: int,
    current_user: User = Depends(get_current_user_flexible),
    db: Session = Depends(get_db)
):
    """获取错题详情"""
    mistake = db.query(Mistake).filter(
        Mistake.id == mistake_id,
        Mistake.user_id == current_user.id
    ).first()

    if not mistake:
        raise HTTPException(status_code=404, detail="错题不存在")

    return mistake


@router.put("/{mistake_id}", response_model=MistakeResponse)
def update_mistake(
    mistake_id: int,
    update_data: MistakeUpdate,
    current_user: User = Depends(get_current_user_flexible),
    db: Session = Depends(get_db)
):
    """更新错题（编辑OCR结果）"""
    mistake = db.query(Mistake).filter(
        Mistake.id == mistake_id,
        Mistake.user_id == current_user.id
    ).first()

    if not mistake:
        raise HTTPException(status_code=404, detail="错题不存在")

    # 更新字段
    for field, value in update_data.dict(exclude_unset=True).items():
        setattr(mistake, field, value)

    db.commit()
    db.refresh(mistake)
    return mistake


@router.delete("/{mistake_id}")
def delete_mistake(
    mistake_id: int,
    current_user: User = Depends(get_current_user_flexible),
    db: Session = Depends(get_db)
):
    """删除错题"""
    mistake = db.query(Mistake).filter(
        Mistake.id == mistake_id,
        Mistake.user_id == current_user.id
    ).first()

    if not mistake:
        raise HTTPException(status_code=404, detail="错题不存在")

    # 删除关联的图片文件
    for image in mistake.images:
        image_service.delete_image(image.image_path)

    db.delete(mistake)
    db.commit()
    return {"message": "删除成功"}


@router.put("/{mistake_id}/status")
def update_mistake_status(
    mistake_id: int,
    status: str,
    current_user: User = Depends(get_current_user_flexible),
    db: Session = Depends(get_db)
):
    """更新错题状态"""
    mistake = db.query(Mistake).filter(
        Mistake.id == mistake_id,
        Mistake.user_id == current_user.id
    ).first()

    if not mistake:
        raise HTTPException(status_code=404, detail="错题不存在")

    if status not in ['original', 'redone', 'mastered']:
        raise HTTPException(status_code=400, detail="无效的状态")

    mistake.status = status
    db.commit()
    return {"message": "状态更新成功"}


@router.post("/{mistake_id}/reanalyze", response_model=MistakeResponse)
def reanalyze_mistake(
    mistake_id: int,
    current_user: User = Depends(get_current_user_flexible),
    db: Session = Depends(get_db)
):
    """重新分析错题（用户修改OCR结果后调用）"""
    mistake = db.query(Mistake).filter(
        Mistake.id == mistake_id,
        Mistake.user_id == current_user.id
    ).first()

    if not mistake:
        raise HTTPException(status_code=404, detail="错题不存在")

    if not mistake.content:
        raise HTTPException(status_code=400, detail="错题内容为空，无法分析")

    # 重新分析：只将原题（content）送给 AI，不传学生原始解答
    _analyze_mistake_async(mistake.id, db, include_user_answer=False)

    # 刷新数据
    db.refresh(mistake)
    return mistake
