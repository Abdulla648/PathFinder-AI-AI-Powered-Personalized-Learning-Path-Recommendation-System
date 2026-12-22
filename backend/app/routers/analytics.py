from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session, joinedload

from app.auth import get_current_student
from app.database import get_db
from app.models import (
    Course,
    Enrollment,
    FinalAssessment,
    QuizAttempt,
    Roadmap,
    RoadmapTask,
    Student,
    SubConceptPerformance,
    Topic,
)
from app.services.quiz_service import get_final_assessment_status

router = APIRouter(prefix="/api/analytics", tags=["Analytics & Progress"])


@router.get("/dashboard")
def get_dashboard_summary(
    course_id: int = Query(1, description="Primary course ID (defaults to Java)"),
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student),
):
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        course = db.query(Course).filter(Course.is_active == True).first()  # noqa: E712
    active_course_id = course.id if course else course_id
    active_course_title = course.title if course else "Java"
    all_courses = [
        {"id": c.id, "title": c.title, "slug": c.slug}
        for c in db.query(Course).order_by(Course.display_order.asc()).all()
    ]

    enrollments = (
        db.query(Enrollment)
        .options(joinedload(Enrollment.course))
        .filter(Enrollment.student_id == current_student.id)
        .all()
    )
    enrolled_courses = [
        {
            "id": e.course.id,
            "title": e.course.title,
            "is_active": e.course.is_active,
            "content_tier": "Full Course" if e.course.slug == "java" else "Core Topics",
        }
        for e in enrollments
        if e.course and e.course.is_active
    ]

    topics = (
        db.query(Topic)
        .filter(Topic.course_id == active_course_id)
        .order_by(Topic.topic_order.asc())
        .all()
    )
    attempts = (
        db.query(QuizAttempt)
        .filter(
            QuizAttempt.student_id == current_student.id,
            QuizAttempt.course_id == active_course_id,
        )
        .order_by(QuizAttempt.completed_at.asc())
        .all()
    )
    completed_topic_ids = {
        a.topic_id for a in attempts if not a.is_final_assessment and a.topic_id is not None
    }
    completed_quizzes = [t.title for t in topics if t.id in completed_topic_ids]
    pending_quizzes = [t.title for t in topics if t.id not in completed_topic_ids]

    overall_progress = (
        round((len(completed_topic_ids) / len(topics)) * 100, 1) if topics else 0.0
    )

    perfs = (
        db.query(SubConceptPerformance)
        .options(joinedload(SubConceptPerformance.topic), joinedload(SubConceptPerformance.sub_concept))
        .filter(
            SubConceptPerformance.student_id == current_student.id,
            SubConceptPerformance.course_id == active_course_id,
        )
        .all()
    )
    strong_concepts = [
        {
            "sub_concept": p.sub_concept.name if p.sub_concept else "",
            "topic": p.topic.title if p.topic else "",
            "score": float(p.latest_score),
            "recommended_difficulty": p.recommended_difficulty,
        }
        for p in perfs
        if p.status == "Strong"
    ]
    average_concepts = [
        {
            "sub_concept": p.sub_concept.name if p.sub_concept else "",
            "topic": p.topic.title if p.topic else "",
            "score": float(p.latest_score),
            "recommended_difficulty": p.recommended_difficulty,
        }
        for p in perfs
        if p.status == "Average"
    ]
    weak_concepts = [
        {
            "sub_concept": p.sub_concept.name if p.sub_concept else "",
            "topic": p.topic.title if p.topic else "",
            "score": float(p.latest_score),
            "recommended_difficulty": p.recommended_difficulty,
        }
        for p in perfs
        if p.status == "Weak"
    ]

    roadmap = (
        db.query(Roadmap)
        .filter(Roadmap.student_id == current_student.id, Roadmap.course_id == active_course_id)
        .first()
    )
    if not roadmap:
        from app.services.roadmap_service import generate_personalized_roadmap
        roadmap = generate_personalized_roadmap(db, current_student.id, active_course_id)
    roadmap_tasks = []
    roadmap_completion = 0.0
    if roadmap:
        tasks = (
            db.query(RoadmapTask)
            .filter(RoadmapTask.roadmap_id == roadmap.id)
            .order_by(RoadmapTask.day_number.asc(), RoadmapTask.id.asc())
            .all()
        )
        total_t = len(tasks)
        done_t = sum(1 for t in tasks if t.is_completed)
        roadmap_completion = round((done_t / total_t) * 100, 1) if total_t > 0 else 0.0
        roadmap_tasks = [
            {
                "id": t.id,
                "day_number": t.day_number,
                "task_title": t.task_title,
                "task_type": t.task_type,
                "is_completed": t.is_completed,
            }
            for t in tasks[:6]
        ]

    # Topic scores for chart
    topic_score_map = {}
    for a in attempts:
        if not a.is_final_assessment and a.topic_id is not None:
            topic_score_map[a.topic_id] = float(a.score_percentage)

    topic_chart = [
        {"topic": t.title, "score": topic_score_map.get(t.id, 0.0), "attempted": t.id in topic_score_map}
        for t in topics
    ]

    final_status = get_final_assessment_status(db, current_student.id, active_course_id)

    return {
        "student": {
            "id": current_student.id,
            "name": current_student.name,
            "department": current_student.department,
            "engineering_year": current_student.engineering_year,
            "college_name": current_student.college_name,
        },
        "active_course_id": active_course_id,
        "active_course_title": active_course_title,
        "all_courses": all_courses,
        "enrolled_courses": enrolled_courses,
        "overall_progress": overall_progress,
        "progress_formula": f"Completed topic quizzes ({len(completed_topic_ids)}) / Total topics ({len(topics)}) × 100%",
        "completed_quizzes_count": len(completed_quizzes),
        "pending_quizzes_count": len(pending_quizzes),
        "completed_quizzes": completed_quizzes,
        "pending_quizzes": pending_quizzes,
        "strong_concepts": strong_concepts,
        "average_concepts": average_concepts,
        "weak_concepts": weak_concepts,
        "roadmap_preview": roadmap_tasks,
        "roadmap_completion": roadmap_completion,
        "topic_chart": topic_chart,
        "final_assessment_status": final_status,
        "total_attempts": len(attempts),
    }


@router.get("/progress")
def get_progress_tracking(
    course_id: int = Query(1),
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student),
):
    topics = (
        db.query(Topic)
        .filter(Topic.course_id == course_id)
        .order_by(Topic.topic_order.asc())
        .all()
    )
    topic_title_map = {t.id: t.title for t in topics}

    attempts = (
        db.query(QuizAttempt)
        .filter(
            QuizAttempt.student_id == current_student.id,
            QuizAttempt.course_id == course_id,
        )
        .order_by(QuizAttempt.completed_at.desc(), QuizAttempt.id.desc())
        .all()
    )

    attempt_history = [
        {
            "attempt_id": a.id,
            "title": "Java Final Assessment"
            if a.is_final_assessment
            else topic_title_map.get(a.topic_id, "Topic Quiz"),
            "is_final_assessment": a.is_final_assessment,
            "attempt_number": a.attempt_number,
            "score_percentage": float(a.score_percentage),
            "correct_answers": a.correct_answers,
            "total_questions": a.total_questions,
            "recommended_difficulty": a.recommended_difficulty,
            "completed_at": a.completed_at.isoformat() if a.completed_at else None,
        }
        for a in attempts
    ]

    perfs = (
        db.query(SubConceptPerformance)
        .options(joinedload(SubConceptPerformance.topic), joinedload(SubConceptPerformance.sub_concept))
        .filter(
            SubConceptPerformance.student_id == current_student.id,
            SubConceptPerformance.course_id == course_id,
        )
        .order_by(SubConceptPerformance.latest_score.asc())
        .all()
    )

    sub_concept_progress = []
    for p in perfs:
        prev = float(p.previous_score) if p.previous_score is not None else None
        curr = float(p.latest_score)
        delta = round(curr - prev, 2) if prev is not None else None
        sub_concept_progress.append(
            {
                "sub_concept": p.sub_concept.name if p.sub_concept else "",
                "topic": p.topic.title if p.topic else "",
                "previous_score": prev,
                "current_score": curr,
                "improvement": delta,
                "average_score": float(p.average_score),
                "attempts_count": p.attempts_count,
                "repeated_mistakes": p.repeated_mistakes,
                "status": p.status,
                "recommended_difficulty": p.recommended_difficulty,
            }
        )

    difficulty_progression = [
        {
            "attempt_number": idx + 1,
            "label": ("Final" if a.is_final_assessment else topic_title_map.get(a.topic_id, "Quiz")),
            "score": float(a.score_percentage),
            "recommended_difficulty": a.recommended_difficulty,
        }
        for idx, a in enumerate(reversed(attempts))
    ]

    latest_final = (
        db.query(FinalAssessment)
        .filter(
            FinalAssessment.student_id == current_student.id,
            FinalAssessment.course_id == course_id,
        )
        .order_by(FinalAssessment.created_at.desc())
        .first()
    )

    roadmap = (
        db.query(Roadmap)
        .filter(Roadmap.student_id == current_student.id, Roadmap.course_id == course_id)
        .first()
    )
    if not roadmap:
        from app.services.roadmap_service import generate_personalized_roadmap
        roadmap = generate_personalized_roadmap(db, current_student.id, course_id)
    tasks = db.query(RoadmapTask).filter(RoadmapTask.roadmap_id == roadmap.id).all()
    roadmap_total = len(tasks)
    roadmap_done = sum(1 for t in tasks if t.is_completed)

    completed_topic_ids = {
        a.topic_id for a in attempts if not a.is_final_assessment and a.topic_id is not None
    }

    return {
        "course_completion_percentage": round((len(completed_topic_ids) / len(topics)) * 100, 1)
        if topics
        else 0.0,
        "topics_status": [
            {
                "topic_id": t.id,
                "title": t.title,
                "completed": t.id in completed_topic_ids,
            }
            for t in topics
        ],
        "attempt_history": attempt_history,
        "sub_concept_progress": sub_concept_progress,
        "difficulty_progression": difficulty_progression,
        "roadmap_completion": {
            "completed_tasks": roadmap_done,
            "total_tasks": roadmap_total,
            "percentage": round((roadmap_done / roadmap_total) * 100, 1) if roadmap_total > 0 else 0.0,
        },
        "latest_final_assessment": {
            "overall_score": float(latest_final.overall_score),
            "strong_count": latest_final.strong_count,
            "average_count": latest_final.average_count,
            "weak_count": latest_final.weak_count,
            "analysis": latest_final.analysis_json,
        }
        if latest_final
        else None,
    }


@router.get("/ml-insights")
def get_ml_insights(
    course_id: int = Query(1),
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student),
):
    """
    Runs the trained Scikit-learn RandomForest model on the student's actual
    sub-concept performance vectors. Clearly separated from rule-based thresholds.
    """
    from ml.predictor import predict_student_mastery

    perfs = (
        db.query(SubConceptPerformance)
        .options(joinedload(SubConceptPerformance.topic), joinedload(SubConceptPerformance.sub_concept))
        .filter(
            SubConceptPerformance.student_id == current_student.id,
            SubConceptPerformance.course_id == course_id,
        )
        .all()
    )

    records = [
        {
            "sub_concept": p.sub_concept.name if p.sub_concept else "",
            "topic": p.topic.title if p.topic else "",
            "latest_score": float(p.latest_score),
            "previous_score": float(p.previous_score) if p.previous_score is not None else None,
            "average_score": float(p.average_score),
            "attempts_count": p.attempts_count,
            "repeated_mistakes": p.repeated_mistakes,
            "recommended_difficulty": p.recommended_difficulty,
            "status": p.status,
        }
        for p in perfs
    ]
    return predict_student_mastery(records)

