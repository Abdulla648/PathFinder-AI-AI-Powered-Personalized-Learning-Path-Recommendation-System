from typing import List
from sqlalchemy.orm import Session, joinedload

from app.models import (
    Course,
    Roadmap,
    RoadmapTask,
    SubConceptPerformance,
    Topic,
)


def generate_personalized_roadmap(
    db: Session,
    student_id: int,
    course_id: int,
) -> Roadmap:
    """
    Dynamically generates or updates a personalized day-by-day learning roadmap
    for the given student and course based on their actual SubConceptPerformance.
    """
    course = db.query(Course).filter(Course.id == course_id).first()
    course_title = course.title if course else "Java"

    performances: List[SubConceptPerformance] = (
        db.query(SubConceptPerformance)
        .options(
            joinedload(SubConceptPerformance.topic),
            joinedload(SubConceptPerformance.sub_concept),
        )
        .filter(
            SubConceptPerformance.student_id == student_id,
            SubConceptPerformance.course_id == course_id,
        )
        .order_by(SubConceptPerformance.latest_score.asc())
        .all()
    )

    weak_list = [p for p in performances if p.status == "Weak"]
    avg_list = [p for p in performances if p.status == "Average"]
    strong_list = [p for p in performances if p.status == "Strong"]

    roadmap = (
        db.query(Roadmap)
        .filter(Roadmap.student_id == student_id, Roadmap.course_id == course_id)
        .first()
    )

    if not roadmap:
        roadmap = Roadmap(
            student_id=student_id,
            course_id=course_id,
            title=f"Personalized {course_title} Learning Roadmap",
            summary="",
            total_days=5,
        )
        db.add(roadmap)
        db.flush()
    else:
        # Clear previous tasks and regenerate dynamically
        db.query(RoadmapTask).filter(RoadmapTask.roadmap_id == roadmap.id).delete()

    tasks_to_add: List[RoadmapTask] = []

    if not performances:
        # Starter diagnostic roadmap when no quizzes have been taken yet
        first_topics = (
            db.query(Topic)
            .filter(Topic.course_id == course_id)
            .order_by(Topic.topic_order.asc())
            .limit(3)
            .all()
        )
        roadmap.summary = (
            f"Diagnostic starter plan for {course_title}. Complete your first topic quizzes "
            "so the system can analyze your sub-concept strengths and personalize your daily schedule."
        )
        day = 1
        for t in first_topics:
            tasks_to_add.append(
                RoadmapTask(
                    roadmap_id=roadmap.id,
                    day_number=day,
                    topic_id=t.id,
                    task_title=f"Study {t.title} Notes & Examples",
                    task_description=f"Read the learning notes and simple explanations for {t.title}.",
                    task_type="notes",
                    target_difficulty="Easy",
                )
            )
            tasks_to_add.append(
                RoadmapTask(
                    roadmap_id=roadmap.id,
                    day_number=day,
                    topic_id=t.id,
                    task_title=f"Complete {t.title} Topic Quiz",
                    task_description=f"Take the {t.title} quiz to benchmark your sub-concept mastery.",
                    task_type="reattempt",
                    target_difficulty="Medium",
                )
            )
            day += 1
        roadmap.total_days = max(1, day - 1)
    else:
        day = 1
        # Schedule Weak sub-concepts first (up to 2 weak sub-concepts per day, max 3 days)
        if weak_list:
            for idx, perf in enumerate(weak_list[:6]):
                if idx > 0 and idx % 2 == 0:
                    day += 1
                t_title = perf.topic.title if perf.topic else "Topic"
                sc_name = perf.sub_concept.name if perf.sub_concept else "Sub-concept"
                tasks_to_add.append(
                    RoadmapTask(
                        roadmap_id=roadmap.id,
                        day_number=day,
                        topic_id=perf.topic_id,
                        sub_concept_id=perf.sub_concept_id,
                        task_title=f"Revise {t_title} - {sc_name} ({float(perf.latest_score):.0f}%)",
                        task_description=(
                            f"Read the learning notes and simple explanation for {t_title}. "
                            f"Focus specifically on {sc_name} where your latest score is {float(perf.latest_score):.0f}%."
                        ),
                        task_type="revision",
                        target_difficulty="Easy",
                    )
                )
                tasks_to_add.append(
                    RoadmapTask(
                        roadmap_id=roadmap.id,
                        day_number=day,
                        topic_id=perf.topic_id,
                        sub_concept_id=perf.sub_concept_id,
                        task_title=f"Complete Easy Practice: {sc_name}",
                        task_description=(
                            f"Study code examples for {t_title} and solve Easy-level practice questions on {sc_name}."
                        ),
                        task_type="practice_easy",
                        target_difficulty="Easy",
                    )
                )
            day += 1

        # Schedule Average sub-concepts (Medium practice)
        if avg_list:
            for idx, perf in enumerate(avg_list[:4]):
                if idx > 0 and idx % 2 == 0:
                    day += 1
                t_title = perf.topic.title if perf.topic else "Topic"
                sc_name = perf.sub_concept.name if perf.sub_concept else "Sub-concept"
                tasks_to_add.append(
                    RoadmapTask(
                        roadmap_id=roadmap.id,
                        day_number=day,
                        topic_id=perf.topic_id,
                        sub_concept_id=perf.sub_concept_id,
                        task_title=f"Strengthen {t_title} - {sc_name} ({float(perf.latest_score):.0f}%)",
                        task_description=(
                            f"Review code examples and complete Medium-level practice questions for {sc_name}."
                        ),
                        task_type="practice_medium",
                        target_difficulty="Medium",
                    )
                )
            day += 1

        # Schedule Strong sub-concepts (Hard challenge) if no weak/avg or as bonus
        if strong_list and (not weak_list or len(avg_list) == 0):
            for perf in strong_list[:3]:
                t_title = perf.topic.title if perf.topic else "Topic"
                sc_name = perf.sub_concept.name if perf.sub_concept else "Sub-concept"
                tasks_to_add.append(
                    RoadmapTask(
                        roadmap_id=roadmap.id,
                        day_number=day,
                        topic_id=perf.topic_id,
                        sub_concept_id=perf.sub_concept_id,
                        task_title=f"Mastery Challenge: {t_title} - {sc_name}",
                        task_description=(
                            f"You scored {float(perf.latest_score):.0f}% (Strong). Attempt Hard-level questions on {sc_name}."
                        ),
                        task_type="practice_hard",
                        target_difficulty="Hard",
                    )
                )
            day += 1

        # Reattempt weak topic quizzes day
        if weak_list or avg_list:
            seen_topics = set()
            for perf in (weak_list + avg_list):
                if perf.topic_id not in seen_topics and len(seen_topics) < 3:
                    seen_topics.add(perf.topic_id)
                    t_title = perf.topic.title if perf.topic else "Topic"
                    tasks_to_add.append(
                        RoadmapTask(
                            roadmap_id=roadmap.id,
                            day_number=day,
                            topic_id=perf.topic_id,
                            task_title=f"Reattempt {t_title} Quiz",
                            task_description=(
                                f"Retake the {t_title} quiz to verify improvement on your weak/average sub-concepts."
                            ),
                            task_type="reattempt",
                            target_difficulty="Medium",
                        )
                    )
            day += 1

        # Final Day: Reassessment / Final Assessment
        tasks_to_add.append(
            RoadmapTask(
                roadmap_id=roadmap.id,
                day_number=day,
                task_title=f"Take {course_title} Reassessment / Final Assessment",
                task_description=(
                    f"Complete a full reassessment across {course_title} topics to measure overall mastery growth."
                ),
                task_type="reassessment",
                target_difficulty="Medium" if weak_list else "Hard",
            )
        )

        roadmap.total_days = day
        roadmap.summary = (
            f"Tailored {day}-day plan based on {len(weak_list)} weak, "
            f"{len(avg_list)} average, and {len(strong_list)} strong sub-concepts in {course_title}."
        )

    db.add_all(tasks_to_add)
    db.commit()
    db.refresh(roadmap)
    return roadmap
