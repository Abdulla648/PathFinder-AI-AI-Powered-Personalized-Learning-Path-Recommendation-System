from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.auth import get_current_student
from app.database import get_db
from app.models import Course, Student, Topic
from app.schemas import FinalAssessmentStatusOut, QuestionOut, QuizResultOut, QuizSubmission
from app.services.quiz_service import (
    evaluate_submission,
    get_adaptive_topic_questions,
    get_final_assessment_questions,
    get_final_assessment_status,
)

router = APIRouter(prefix="/api/quizzes", tags=["Quizzes & Final Assessment"])


@router.get("/topics/{topic_id}/questions", response_model=List[QuestionOut])
def fetch_topic_quiz_questions(
    topic_id: int,
    difficulty: Optional[str] = Query(None, pattern="^(Easy|Medium|Hard)$"),
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student),
):
    return get_adaptive_topic_questions(db, current_student.id, topic_id, difficulty)


@router.post("/topics/{topic_id}/submit", response_model=QuizResultOut)
def submit_topic_quiz(
    topic_id: int,
    payload: QuizSubmission,
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student),
):
    topic = db.query(Topic).filter(Topic.id == topic_id).first()
    if not topic:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Topic not found.")

    return evaluate_submission(
        db=db,
        student_id=current_student.id,
        course_id=topic.course_id,
        topic_id=topic.id,
        is_final_assessment=False,
        answers=payload.answers,
    )


@router.get("/courses/{course_id}/final-assessment/status", response_model=FinalAssessmentStatusOut)
def final_assessment_status(
    course_id: int,
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student),
):
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Course not found.")
    return get_final_assessment_status(db, current_student.id, course_id)


@router.get("/courses/{course_id}/final-assessment/questions", response_model=List[QuestionOut])
def fetch_final_assessment_questions(
    course_id: int,
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student),
):
    return get_final_assessment_questions(db, current_student.id, course_id)


@router.post("/courses/{course_id}/final-assessment/submit", response_model=QuizResultOut)
def submit_final_assessment(
    course_id: int,
    payload: QuizSubmission,
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student),
):
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Course not found.")

    status_info = get_final_assessment_status(db, current_student.id, course_id)
    if not status_info["unlocked"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Final assessment is locked until all topic quizzes are completed.",
        )

    return evaluate_submission(
        db=db,
        student_id=current_student.id,
        course_id=course_id,
        topic_id=None,
        is_final_assessment=True,
        answers=payload.answers,
    )
