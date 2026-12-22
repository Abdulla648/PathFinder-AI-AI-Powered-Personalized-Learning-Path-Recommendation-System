from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload

from app.auth import get_current_student
from app.database import get_db
from app.models import Course, Enrollment, QuizAttempt, Student, Topic
from app.schemas import CourseOut, TopicDetailOut, TopicOut

router = APIRouter(prefix="/api/courses", tags=["Courses & Topics"])


@router.get("", response_model=List[CourseOut])
def list_courses(
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student),
):
    courses = db.query(Course).order_by(Course.display_order.asc()).all()
    enrolled_ids = {
        e.course_id
        for e in db.query(Enrollment).filter(Enrollment.student_id == current_student.id).all()
    }

    result: List[CourseOut] = []
    for course in courses:
        topics = db.query(Topic).filter(Topic.course_id == course.id).all()
        total_topics = len(topics)
        completed_topic_ids = {
            a.topic_id
            for a in db.query(QuizAttempt)
            .filter(
                QuizAttempt.student_id == current_student.id,
                QuizAttempt.course_id == course.id,
                QuizAttempt.is_final_assessment == False,  # noqa: E712
                QuizAttempt.topic_id.isnot(None),
            )
            .all()
        }
        completion_pct = (
            round((len(completed_topic_ids) / total_topics) * 100, 1) if total_topics > 0 else 0.0
        )

        result.append(
            CourseOut(
                id=course.id,
                title=course.title,
                slug=course.slug,
                description=course.description,
                category=course.category,
                icon=course.icon or "book",
                is_active=course.is_active,
                display_order=course.display_order,
                is_enrolled=course.id in enrolled_ids,
                completion_percentage=completion_pct,
                topic_count=total_topics,
                content_tier="Full Course" if total_topics >= 10 else "Core Topics",
            )
        )
    return result


@router.post("/{course_id}/enroll", status_code=status.HTTP_200_OK)
def enroll_course(
    course_id: int,
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student),
):
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Course not found.")

    existing = (
        db.query(Enrollment)
        .filter(Enrollment.student_id == current_student.id, Enrollment.course_id == course_id)
        .first()
    )
    if not existing:
        db.add(Enrollment(student_id=current_student.id, course_id=course_id))
        db.commit()

    return {"message": f"Enrolled in {course.title} successfully.", "course_id": course_id}


@router.get("/{course_id}/topics", response_model=List[TopicOut])
def list_course_topics(
    course_id: int,
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student),
):
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Course not found.")

    topics = (
        db.query(Topic)
        .options(joinedload(Topic.sub_concepts))
        .filter(Topic.course_id == course_id)
        .order_by(Topic.topic_order.asc())
        .all()
    )

    attempts = (
        db.query(QuizAttempt)
        .filter(
            QuizAttempt.student_id == current_student.id,
            QuizAttempt.course_id == course_id,
            QuizAttempt.is_final_assessment == False,  # noqa: E712
        )
        .order_by(QuizAttempt.completed_at.desc())
        .all()
    )

    topic_attempts_map = {}
    for att in attempts:
        if att.topic_id is not None:
            topic_attempts_map.setdefault(att.topic_id, []).append(att)

    output: List[TopicOut] = []
    for t in topics:
        t_attempts = topic_attempts_map.get(t.id, [])
        latest_score = float(t_attempts[0].score_percentage) if t_attempts else None
        output.append(
            TopicOut(
                id=t.id,
                course_id=t.course_id,
                title=t.title,
                slug=t.slug,
                summary=t.summary,
                topic_order=t.topic_order,
                estimated_minutes=t.estimated_minutes,
                quiz_completed=len(t_attempts) > 0,
                latest_score=latest_score,
                attempts_count=len(t_attempts),
                sub_concepts=t.sub_concepts,
            )
        )
    return output


@router.get("/topics/{topic_id}", response_model=TopicDetailOut)
def get_topic_detail(
    topic_id: int,
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student),
):
    topic = (
        db.query(Topic)
        .options(joinedload(Topic.sub_concepts), joinedload(Topic.learning_material))
        .filter(Topic.id == topic_id)
        .first()
    )
    if not topic:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Topic not found.")

    t_attempts = (
        db.query(QuizAttempt)
        .filter(
            QuizAttempt.student_id == current_student.id,
            QuizAttempt.topic_id == topic_id,
            QuizAttempt.is_final_assessment == False,  # noqa: E712
        )
        .order_by(QuizAttempt.completed_at.desc())
        .all()
    )

    return TopicDetailOut(
        id=topic.id,
        course_id=topic.course_id,
        title=topic.title,
        slug=topic.slug,
        summary=topic.summary,
        topic_order=topic.topic_order,
        estimated_minutes=topic.estimated_minutes,
        quiz_completed=len(t_attempts) > 0,
        latest_score=float(t_attempts[0].score_percentage) if t_attempts else None,
        attempts_count=len(t_attempts),
        sub_concepts=topic.sub_concepts,
        learning_material=topic.learning_material,
    )
