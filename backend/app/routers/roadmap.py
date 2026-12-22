from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload

from app.auth import get_current_student
from app.database import get_db
from app.models import Roadmap, RoadmapTask, Student
from app.schemas import RoadmapOut, RoadmapTaskOut, TaskToggleIn
from app.services.roadmap_service import generate_personalized_roadmap

router = APIRouter(prefix="/api/roadmap", tags=["Personalized Roadmap"])


def _serialize_roadmap(roadmap: Roadmap, db: Session) -> RoadmapOut:
    tasks = (
        db.query(RoadmapTask)
        .options(joinedload(RoadmapTask.topic), joinedload(RoadmapTask.sub_concept))
        .filter(RoadmapTask.roadmap_id == roadmap.id)
        .order_by(RoadmapTask.day_number.asc(), RoadmapTask.id.asc())
        .all()
    )
    total = len(tasks)
    completed = sum(1 for t in tasks if t.is_completed)
    pct = round((completed / total) * 100, 1) if total > 0 else 0.0

    return RoadmapOut(
        id=roadmap.id,
        course_id=roadmap.course_id,
        title=roadmap.title,
        summary=roadmap.summary,
        total_days=roadmap.total_days,
        completion_percentage=pct,
        updated_at=roadmap.updated_at,
        tasks=[
            RoadmapTaskOut(
                id=t.id,
                day_number=t.day_number,
                topic_id=t.topic_id,
                topic_title=t.topic.title if t.topic else None,
                sub_concept_id=t.sub_concept_id,
                sub_concept_name=t.sub_concept.name if t.sub_concept else None,
                task_title=t.task_title,
                task_description=t.task_description,
                task_type=t.task_type,
                target_difficulty=t.target_difficulty,
                is_completed=t.is_completed,
                completed_at=t.completed_at,
            )
            for t in tasks
        ],
    )


@router.get("/courses/{course_id}", response_model=RoadmapOut)
def get_course_roadmap(
    course_id: int,
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student),
):
    roadmap = (
        db.query(Roadmap)
        .filter(Roadmap.student_id == current_student.id, Roadmap.course_id == course_id)
        .first()
    )
    if not roadmap:
        roadmap = generate_personalized_roadmap(db, current_student.id, course_id)
    return _serialize_roadmap(roadmap, db)


@router.post("/courses/{course_id}/regenerate", response_model=RoadmapOut)
def regenerate_course_roadmap(
    course_id: int,
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student),
):
    roadmap = generate_personalized_roadmap(db, current_student.id, course_id)
    return _serialize_roadmap(roadmap, db)


@router.patch("/tasks/{task_id}", response_model=RoadmapTaskOut)
def toggle_roadmap_task(
    task_id: int,
    payload: TaskToggleIn,
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student),
):
    task = (
        db.query(RoadmapTask)
        .join(Roadmap, RoadmapTask.roadmap_id == Roadmap.id)
        .options(joinedload(RoadmapTask.topic), joinedload(RoadmapTask.sub_concept))
        .filter(RoadmapTask.id == task_id, Roadmap.student_id == current_student.id)
        .first()
    )
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Roadmap task not found.")

    task.is_completed = payload.is_completed
    task.completed_at = datetime.now(timezone.utc) if payload.is_completed else None
    db.commit()
    db.refresh(task)

    return RoadmapTaskOut(
        id=task.id,
        day_number=task.day_number,
        topic_id=task.topic_id,
        topic_title=task.topic.title if task.topic else None,
        sub_concept_id=task.sub_concept_id,
        sub_concept_name=task.sub_concept.name if task.sub_concept else None,
        task_title=task.task_title,
        task_description=task.task_description,
        task_type=task.task_type,
        target_difficulty=task.target_difficulty,
        is_completed=task.is_completed,
        completed_at=task.completed_at,
    )
