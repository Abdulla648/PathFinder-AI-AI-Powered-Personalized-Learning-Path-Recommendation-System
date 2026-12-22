from collections import defaultdict
from typing import Dict, List, Optional
import random
from fastapi import HTTPException, status
from sqlalchemy.orm import Session, joinedload

from app.models import (
    FinalAssessment,
    Question,
    QuizAttempt,
    StudentAnswer,
    SubConcept,
    SubConceptPerformance,
    Topic,
)
from app.schemas import (
    AnswerSubmit,
    QuestionFeedbackItem,
    QuestionOut,
    QuizResultOut,
    SubConceptAnalysisItem,
    TopicBreakdownItem,
)
from app.services.analysis_service import classify_score, recommend_next_difficulty
from app.services.roadmap_service import generate_personalized_roadmap


def get_adaptive_topic_questions(
    db: Session,
    student_id: int,
    topic_id: int,
    difficulty_filter: Optional[str] = None,
) -> List[QuestionOut]:
    topic = db.query(Topic).filter(Topic.id == topic_id).first()
    if not topic:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Topic not found.")

    sub_concepts = db.query(SubConcept).filter(SubConcept.topic_id == topic_id).all()
    if not sub_concepts:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No sub-concepts configured for this topic.",
        )

    perf_rows = (
        db.query(SubConceptPerformance)
        .filter(
            SubConceptPerformance.student_id == student_id,
            SubConceptPerformance.topic_id == topic_id,
        )
        .all()
    )
    perf_map = {p.sub_concept_id: p for p in perf_rows}

    selected_questions: List[Question] = []
    for sc in sub_concepts:
        q_query = db.query(Question).filter(Question.sub_concept_id == sc.id)
        if difficulty_filter in ("Easy", "Medium", "Hard"):
            filtered = q_query.filter(Question.difficulty == difficulty_filter).all()
            pool = filtered if filtered else q_query.all()
        else:
            all_sc_qs = q_query.all()
            if sc.id in perf_map:
                rec_diff = perf_map[sc.id].recommended_difficulty
                preferred = [q for q in all_sc_qs if q.difficulty == rec_diff]
                others = [q for q in all_sc_qs if q.difficulty != rec_diff]
                random.shuffle(preferred)
                random.shuffle(others)
                pool = (preferred + others)[:3]
            else:
                # First attempt: balanced Easy, Medium, Hard
                by_diff = {d: [q for q in all_sc_qs if q.difficulty == d] for d in ("Easy", "Medium", "Hard")}
                pool = []
                for d in ("Easy", "Medium", "Hard"):
                    if by_diff[d]:
                        pool.append(random.choice(by_diff[d]))
                if len(pool) < 3:
                    remaining = [q for q in all_sc_qs if q not in pool]
                    pool.extend(remaining[: 3 - len(pool)])
        selected_questions.extend(pool)

    random.shuffle(selected_questions)
    sc_name_map = {sc.id: sc.name for sc in sub_concepts}

    return [
        QuestionOut(
            id=q.id,
            course_id=q.course_id,
            topic_id=q.topic_id,
            topic_title=topic.title,
            sub_concept_id=q.sub_concept_id,
            sub_concept_name=sc_name_map.get(q.sub_concept_id, ""),
            difficulty=q.difficulty,
            question_text=q.question_text,
            option_a=q.option_a,
            option_b=q.option_b,
            option_c=q.option_c,
            option_d=q.option_d,
        )
        for q in selected_questions
    ]


def get_final_assessment_status(db: Session, student_id: int, course_id: int) -> dict:
    topics = (
        db.query(Topic)
        .filter(Topic.course_id == course_id)
        .order_by(Topic.topic_order.asc())
        .all()
    )
    completed_topic_ids = {
        a.topic_id
        for a in db.query(QuizAttempt)
        .filter(
            QuizAttempt.student_id == student_id,
            QuizAttempt.course_id == course_id,
            QuizAttempt.is_final_assessment == False,  # noqa: E712
            QuizAttempt.topic_id.isnot(None),
        )
        .all()
    }
    missing = [t.title for t in topics if t.id not in completed_topic_ids]
    final_attempts = (
        db.query(QuizAttempt)
        .filter(
            QuizAttempt.student_id == student_id,
            QuizAttempt.course_id == course_id,
            QuizAttempt.is_final_assessment == True,  # noqa: E712
        )
        .order_by(QuizAttempt.completed_at.desc())
        .all()
    )
    return {
        "unlocked": len(topics) > 0 and len(missing) == 0,
        "completed_topics": len(completed_topic_ids),
        "total_topics": len(topics),
        "missing_topics": missing,
        "latest_final_score": float(final_attempts[0].score_percentage) if final_attempts else None,
        "attempts_count": len(final_attempts),
    }


def get_final_assessment_questions(db: Session, student_id: int, course_id: int) -> List[QuestionOut]:
    status_info = get_final_assessment_status(db, student_id, course_id)
    if not status_info["unlocked"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Final Assessment is locked. Complete remaining topics first: {', '.join(status_info['missing_topics'])}",
        )

    topics = (
        db.query(Topic)
        .options(joinedload(Topic.sub_concepts))
        .filter(Topic.course_id == course_id)
        .order_by(Topic.topic_order.asc())
        .all()
    )
    perf_rows = (
        db.query(SubConceptPerformance)
        .filter(
            SubConceptPerformance.student_id == student_id,
            SubConceptPerformance.course_id == course_id,
        )
        .all()
    )
    perf_map = {p.sub_concept_id: p for p in perf_rows}

    questions_out: List[QuestionOut] = []
    for topic in topics:
        for sc in topic.sub_concepts:
            sc_qs = db.query(Question).filter(Question.sub_concept_id == sc.id).all()
            if not sc_qs:
                continue
            if sc.id in perf_map:
                rec_diff = perf_map[sc.id].recommended_difficulty
                matching = [q for q in sc_qs if q.difficulty == rec_diff]
                chosen = random.choice(matching) if matching else random.choice(sc_qs)
            else:
                chosen = random.choice(sc_qs)

            questions_out.append(
                QuestionOut(
                    id=chosen.id,
                    course_id=chosen.course_id,
                    topic_id=topic.id,
                    topic_title=topic.title,
                    sub_concept_id=sc.id,
                    sub_concept_name=sc.name,
                    difficulty=chosen.difficulty,
                    question_text=chosen.question_text,
                    option_a=chosen.option_a,
                    option_b=chosen.option_b,
                    option_c=chosen.option_c,
                    option_d=chosen.option_d,
                )
            )

    random.shuffle(questions_out)
    return questions_out


def evaluate_submission(
    db: Session,
    student_id: int,
    course_id: int,
    topic_id: Optional[int],
    is_final_assessment: bool,
    answers: List[AnswerSubmit],
) -> QuizResultOut:
    if not answers:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No answers were submitted.",
        )

    question_ids = [a.question_id for a in answers]
    questions = (
        db.query(Question)
        .options(joinedload(Question.topic), joinedload(Question.sub_concept))
        .filter(Question.id.in_(question_ids))
        .all()
    )
    q_map: Dict[int, Question] = {q.id: q for q in questions}

    if len(q_map) == 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Submitted questions not found.")

    # Count attempt number
    prior_attempts = (
        db.query(QuizAttempt)
        .filter(
            QuizAttempt.student_id == student_id,
            QuizAttempt.course_id == course_id,
            QuizAttempt.topic_id == topic_id,
            QuizAttempt.is_final_assessment == is_final_assessment,
        )
        .order_by(QuizAttempt.completed_at.desc())
        .all()
    )
    attempt_number = len(prior_attempts) + 1
    previous_overall = float(prior_attempts[0].score_percentage) if prior_attempts else None

    total_questions = len(answers)
    correct_count = 0

    sc_stats = defaultdict(lambda: {"total": 0, "correct": 0, "topic_id": None, "topic_title": "", "sc_name": ""})
    topic_stats = defaultdict(lambda: {"total": 0, "correct": 0, "title": ""})
    feedback_items: List[QuestionFeedbackItem] = []

    answer_records: List[StudentAnswer] = []
    for ans in answers:
        q = q_map.get(ans.question_id)
        if not q:
            continue
        is_correct = ans.selected_answer is not None and ans.selected_answer == q.correct_answer
        if is_correct:
            correct_count += 1

        sc_entry = sc_stats[q.sub_concept_id]
        sc_entry["total"] += 1
        sc_entry["correct"] += 1 if is_correct else 0
        sc_entry["topic_id"] = q.topic_id
        sc_entry["topic_title"] = q.topic.title if q.topic else ""
        sc_entry["sc_name"] = q.sub_concept.name if q.sub_concept else ""

        t_entry = topic_stats[q.topic_id]
        t_entry["total"] += 1
        t_entry["correct"] += 1 if is_correct else 0
        t_entry["title"] = q.topic.title if q.topic else ""

        feedback_items.append(
            QuestionFeedbackItem(
                question_id=q.id,
                question_text=q.question_text,
                sub_concept_name=sc_entry["sc_name"],
                difficulty=q.difficulty,
                selected_answer=ans.selected_answer,
                correct_answer=q.correct_answer,
                is_correct=is_correct,
                explanation=q.explanation,
            )
        )
        answer_records.append(
            StudentAnswer(
                question_id=q.id,
                sub_concept_id=q.sub_concept_id,
                selected_answer=ans.selected_answer,
                is_correct=is_correct,
            )
        )

    score_pct = round((correct_count / total_questions) * 100, 2) if total_questions > 0 else 0.0
    rec_diff, diff_reason = recommend_next_difficulty(score_pct, previous_overall)

    attempt = QuizAttempt(
        student_id=student_id,
        course_id=course_id,
        topic_id=topic_id,
        is_final_assessment=is_final_assessment,
        attempt_number=attempt_number,
        total_questions=total_questions,
        correct_answers=correct_count,
        score_percentage=score_pct,
        recommended_difficulty=rec_diff,
    )
    db.add(attempt)
    db.flush()

    for rec in answer_records:
        rec.attempt_id = attempt.id
        db.add(rec)

    # Update SubConceptPerformance & build sub-concept analysis
    sub_concept_analysis: List[SubConceptAnalysisItem] = []
    strong_concepts: List[str] = []
    average_concepts: List[str] = []
    weak_concepts: List[str] = []

    for sc_id, data in sc_stats.items():
        sc_score = round((data["correct"] / data["total"]) * 100, 2) if data["total"] > 0 else 0.0
        sc_status, sc_rec_diff, sc_rec_text = classify_score(sc_score)

        perf = (
            db.query(SubConceptPerformance)
            .filter(
                SubConceptPerformance.student_id == student_id,
                SubConceptPerformance.sub_concept_id == sc_id,
            )
            .first()
        )
        wrong_now = data["total"] - data["correct"]

        if perf:
            prev_sc_score = float(perf.latest_score)
            delta = round(sc_score - prev_sc_score, 2)
            perf.previous_score = prev_sc_score
            perf.latest_score = sc_score
            perf.attempts_count += 1
            perf.total_questions_answered += data["total"]
            perf.total_correct += data["correct"]
            perf.average_score = round((perf.total_correct / perf.total_questions_answered) * 100, 2)
            if wrong_now > 0:
                perf.repeated_mistakes += wrong_now
            perf.status = sc_status
            perf.recommended_difficulty = sc_rec_diff
        else:
            prev_sc_score = None
            delta = None
            perf = SubConceptPerformance(
                student_id=student_id,
                course_id=course_id,
                topic_id=data["topic_id"],
                sub_concept_id=sc_id,
                latest_score=sc_score,
                previous_score=None,
                average_score=sc_score,
                attempts_count=1,
                total_questions_answered=data["total"],
                total_correct=data["correct"],
                repeated_mistakes=0,
                status=sc_status,
                recommended_difficulty=sc_rec_diff,
            )
            db.add(perf)

        label = f"{data['topic_title']} - {data['sc_name']}" if is_final_assessment else data["sc_name"]
        if sc_status == "Strong":
            strong_concepts.append(label)
        elif sc_status == "Average":
            average_concepts.append(label)
        else:
            weak_concepts.append(label)

        sub_concept_analysis.append(
            SubConceptAnalysisItem(
                sub_concept_id=sc_id,
                sub_concept_name=data["sc_name"],
                topic_id=data["topic_id"],
                topic_title=data["topic_title"],
                total_questions=data["total"],
                correct_answers=data["correct"],
                score=sc_score,
                previous_score=prev_sc_score,
                improvement_delta=delta,
                status=sc_status,
                recommended_difficulty=sc_rec_diff,
                recommendation=sc_rec_text,
                repeated_mistakes=perf.repeated_mistakes,
            )
        )

    topic_breakdown: List[TopicBreakdownItem] = []
    for t_id, t_data in topic_stats.items():
        t_score = round((t_data["correct"] / t_data["total"]) * 100, 2) if t_data["total"] > 0 else 0.0
        t_status, _, _ = classify_score(t_score)
        topic_breakdown.append(
            TopicBreakdownItem(
                topic_id=t_id,
                topic_title=t_data["title"],
                total_questions=t_data["total"],
                correct_answers=t_data["correct"],
                score=t_score,
                status=t_status,
            )
        )

    db.flush()

    if is_final_assessment:
        fa = FinalAssessment(
            student_id=student_id,
            course_id=course_id,
            attempt_id=attempt.id,
            overall_score=score_pct,
            strong_count=len(strong_concepts),
            average_count=len(average_concepts),
            weak_count=len(weak_concepts),
            analysis_json={
                "topic_breakdown": [tb.model_dump() for tb in topic_breakdown],
                "sub_concept_analysis": [sc.model_dump() for sc in sub_concept_analysis],
                "strong_concepts": strong_concepts,
                "average_concepts": average_concepts,
                "weak_concepts": weak_concepts,
            },
        )
        db.add(fa)

    db.commit()

    # Regenerate personalized roadmap dynamically after every quiz / final assessment
    generate_personalized_roadmap(db, student_id, course_id)

    return QuizResultOut(
        attempt_id=attempt.id,
        is_final_assessment=is_final_assessment,
        attempt_number=attempt_number,
        total_questions=total_questions,
        correct_answers=correct_count,
        score_percentage=score_pct,
        recommended_difficulty=rec_diff,
        difficulty_explanation=diff_reason,
        sub_concept_analysis=sorted(sub_concept_analysis, key=lambda x: x.score),
        topic_breakdown=sorted(topic_breakdown, key=lambda x: x.topic_id),
        strong_concepts=strong_concepts,
        average_concepts=average_concepts,
        weak_concepts=weak_concepts,
        question_feedback=feedback_items,
        roadmap_updated=True,
    )
