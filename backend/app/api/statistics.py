from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Dict, Any
from datetime import datetime, timedelta
from app.database import get_db
from app.models import (
    User, Mistake, Subject, KnowledgePoint, UserWeakPoint,
    StudyStatistic, MistakeStatus
)
from app.api.auth import get_current_user_flexible

router = APIRouter(prefix="/api", tags=["统计与报表"])


@router.get("/statistics/overview")
def get_overview_statistics(
    current_user: User = Depends(get_current_user_flexible),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """获取总体统计"""
    # 错题总数
    total_mistakes = db.query(func.count(Mistake.id)).filter(
        Mistake.user_id == current_user.id
    ).scalar()

    # 各状态错题数
    original_count = db.query(func.count(Mistake.id)).filter(
        Mistake.user_id == current_user.id,
        Mistake.status == MistakeStatus.ORIGINAL
    ).scalar()

    redone_count = db.query(func.count(Mistake.id)).filter(
        Mistake.user_id == current_user.id,
        Mistake.status == MistakeStatus.REDONE
    ).scalar()

    mastered_count = db.query(func.count(Mistake.id)).filter(
        Mistake.user_id == current_user.id,
        Mistake.status == MistakeStatus.MASTERED
    ).scalar()

    # 知识薄弱点数量
    weak_points_count = db.query(func.count(UserWeakPoint.id)).filter(
        UserWeakPoint.user_id == current_user.id
    ).scalar()

    # 最近7天学习统计
    seven_days_ago = datetime.now().date() - timedelta(days=7)
    recent_stats = db.query(StudyStatistic).filter(
        StudyStatistic.user_id == current_user.id,
        StudyStatistic.stat_date >= seven_days_ago
    ).all()

    return {
        "total_mistakes": total_mistakes,
        "original_count": original_count,
        "redone_count": redone_count,
        "mastered_count": mastered_count,
        "weak_points_count": weak_points_count,
        "recent_stats": [
            {
                "date": str(stat.stat_date),
                "mistakes_added": stat.mistakes_added,
                "mistakes_redone": stat.mistakes_redone,
                "mistakes_mastered": stat.mistakes_mastered
            }
            for stat in recent_stats
        ]
    }


@router.get("/statistics/by-subject")
def get_statistics_by_subject(
    current_user: User = Depends(get_current_user_flexible),
    db: Session = Depends(get_db)
) -> List[Dict[str, Any]]:
    """按科目统计"""
    subjects = db.query(Subject).all()
    result = []

    for subject in subjects:
        total = db.query(func.count(Mistake.id)).filter(
            Mistake.user_id == current_user.id,
            Mistake.subject_id == subject.id
        ).scalar()

        mastered = db.query(func.count(Mistake.id)).filter(
            Mistake.user_id == current_user.id,
            Mistake.subject_id == subject.id,
            Mistake.status == MistakeStatus.MASTERED
        ).scalar()

        result.append({
            "subject_id": subject.id,
            "subject_name": subject.name,
            "total_mistakes": total,
            "mastered_count": mastered,
            "mastery_rate": round(mastered / total * 100, 2) if total > 0 else 0
        })

    return result


@router.get("/statistics/by-knowledge-point")
def get_statistics_by_knowledge_point(
    subject_id: int = None,
    current_user: User = Depends(get_current_user_flexible),
    db: Session = Depends(get_db)
) -> List[Dict[str, Any]]:
    """按知识点统计"""
    query = db.query(
        UserWeakPoint, KnowledgePoint
    ).join(
        KnowledgePoint, UserWeakPoint.knowledge_point_id == KnowledgePoint.id
    ).filter(
        UserWeakPoint.user_id == current_user.id
    )

    if subject_id:
        query = query.filter(KnowledgePoint.subject_id == subject_id)

    weak_points = query.order_by(UserWeakPoint.mistake_count.desc()).all()

    result = []
    for wp, kp in weak_points:
        result.append({
            "knowledge_point_id": kp.id,
            "knowledge_point_name": kp.name,
            "chapter": kp.chapter,
            "mistake_count": wp.mistake_count,
            "mastered_count": wp.mastered_count,
            "last_mistake_at": wp.last_mistake_at.isoformat() if wp.last_mistake_at else None
        })

    return result


@router.get("/weak-points")
def get_weak_points(
    subject_id: int = None,
    current_user: User = Depends(get_current_user_flexible),
    db: Session = Depends(get_db)
) -> List[Dict[str, Any]]:
    """获取用户知识薄弱点列表（支持按科目筛选）"""
    query = db.query(
        UserWeakPoint, KnowledgePoint, Subject
    ).join(
        KnowledgePoint, UserWeakPoint.knowledge_point_id == KnowledgePoint.id
    ).join(
        Subject, KnowledgePoint.subject_id == Subject.id
    ).filter(
        UserWeakPoint.user_id == current_user.id
    )

    # 如果指定了科目，添加科目筛选
    if subject_id:
        query = query.filter(KnowledgePoint.subject_id == subject_id)

    weak_points = query.order_by(
        UserWeakPoint.mistake_count.desc()
    ).all()

    result = []
    for wp, kp, subject in weak_points:
        result.append({
            "id": wp.id,
            "knowledge_point_id": kp.id,
            "knowledge_point_name": kp.name,
            "subject_id": subject.id,
            "subject_name": subject.name,
            "chapter": kp.chapter,
            "mistake_count": wp.mistake_count,
            "mastered_count": wp.mastered_count
        })

    return result


@router.get("/weak-points/{knowledge_point_id}/mistakes")
def get_mistakes_by_weak_point(
    knowledge_point_id: int,
    current_user: User = Depends(get_current_user_flexible),
    db: Session = Depends(get_db)
):
    """获取薄弱点对应的错题列表"""
    kp = db.query(KnowledgePoint).filter(KnowledgePoint.id == knowledge_point_id).first()
    if not kp:
        raise HTTPException(status_code=404, detail="知识点不存在")

    # 查找包含该知识点的错题
    mistakes = db.query(Mistake).filter(
        Mistake.user_id == current_user.id,
        Mistake.subject_id == kp.subject_id
    ).all()

    # 过滤出包含该知识点的错题
    result = []
    for mistake in mistakes:
        if mistake.knowledge_points and kp.name in mistake.knowledge_points:
            result.append(mistake)

    return result


@router.get("/subjects")
def get_subjects(db: Session = Depends(get_db)):
    """获取科目列表"""
    subjects = db.query(Subject).all()
    return subjects
