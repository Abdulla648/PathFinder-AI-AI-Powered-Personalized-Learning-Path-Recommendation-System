import re
from typing import Any, Dict, List, Optional
import httpx
from sqlalchemy.orm import Session, joinedload

from app.config import get_settings
from app.models import (
    ChatbotConversation,
    Course,
    LearningMaterial,
    Question,
    QuizAttempt,
    Roadmap,
    RoadmapTask,
    Student,
    StudentAnswer,
    SubConcept,
    SubConceptPerformance,
    Topic,
)


def build_student_context(db: Session, student: Student, course_id: Optional[int] = None) -> Dict[str, Any]:
    if course_id is None:
        java = db.query(Course).filter(Course.slug == "java").first()
        course_id = java.id if java else 1

    course = db.query(Course).filter(Course.id == course_id).first()

    perfs = (
        db.query(SubConceptPerformance)
        .options(joinedload(SubConceptPerformance.topic), joinedload(SubConceptPerformance.sub_concept))
        .filter(
            SubConceptPerformance.student_id == student.id,
            SubConceptPerformance.course_id == course_id,
        )
        .order_by(SubConceptPerformance.latest_score.asc())
        .all()
    )

    weak = [
        f"{p.topic.title} - {p.sub_concept.name} ({float(p.latest_score):.0f}%)"
        for p in perfs
        if p.status == "Weak" and p.topic and p.sub_concept
    ]
    average = [
        f"{p.topic.title} - {p.sub_concept.name} ({float(p.latest_score):.0f}%)"
        for p in perfs
        if p.status == "Average" and p.topic and p.sub_concept
    ]
    strong = [
        f"{p.topic.title} - {p.sub_concept.name} ({float(p.latest_score):.0f}%)"
        for p in perfs
        if p.status == "Strong" and p.topic and p.sub_concept
    ]

    # Recent incorrect answers
    recent_wrong = (
        db.query(StudentAnswer)
        .join(QuizAttempt, StudentAnswer.attempt_id == QuizAttempt.id)
        .options(joinedload(StudentAnswer.question), joinedload(StudentAnswer.sub_concept))
        .filter(
            QuizAttempt.student_id == student.id,
            QuizAttempt.course_id == course_id,
            StudentAnswer.is_correct == False,  # noqa: E712
        )
        .order_by(StudentAnswer.id.desc())
        .limit(5)
        .all()
    )
    mistakes = [
        {
            "sub_concept": ans.sub_concept.name if ans.sub_concept else "",
            "question": ans.question.question_text if ans.question else "",
            "your_answer": ans.selected_answer or "Unanswered",
            "correct_answer": ans.question.correct_answer if ans.question else "",
            "explanation": ans.question.explanation if ans.question else "",
        }
        for ans in recent_wrong
    ]

    # Roadmap pending tasks
    roadmap = (
        db.query(Roadmap)
        .filter(Roadmap.student_id == student.id, Roadmap.course_id == course_id)
        .first()
    )
    pending_tasks: List[str] = []
    if roadmap:
        tasks = (
            db.query(RoadmapTask)
            .filter(RoadmapTask.roadmap_id == roadmap.id, RoadmapTask.is_completed == False)  # noqa: E712
            .order_by(RoadmapTask.day_number.asc(), RoadmapTask.id.asc())
            .limit(6)
            .all()
        )
        pending_tasks = [f"Day {t.day_number}: {t.task_title}" for t in tasks]

    return {
        "student_name": student.name,
        "department": student.department,
        "engineering_year": student.engineering_year,
        "course_id": course_id,
        "course_title": course.title if course else "Java",
        "weak_concepts": weak,
        "average_concepts": average,
        "strong_concepts": strong,
        "recent_mistakes": mistakes,
        "pending_roadmap_tasks": pending_tasks,
    }


COURSE_ICON_MAP = {
    "java": "☕",
    "python": "🐍",
    "c": "⚙️",
    "cpp": "💠",
    "html": "🌐",
    "css": "🎨",
    "javascript": "⚡",
    "sql": "🗄️",
    "dbms": "🏛️",
    "dsa": "🌳",
    "os": "💻",
    "cn": "📡",
    "ml": "🤖",
    "data-science": "📊",
}


def _detect_language(message: str) -> str:
    """Detect Tamil script or Tanglish keywords vs English."""
    if re.search(r"[\u0B80-\u0BFF]", message):
        return "ta"
    msg = message.lower()
    tanglish_markers = (
        "epdi", "sollu", "enna", "pannu", "kodu", "puriyala", "tamil",
        "enakku", "enaku", "venum", "padikanum", "kaami", "poganum",
        "athu", "ithu", "naan", "illa", "aama", "nalla", "mudinch",
    )
    if any(re.search(rf"\b{w}", msg) for w in tanglish_markers):
        return "ta"
    return "en"


def _generate_grounded_fallback_reply(
    db: Session,
    message: str,
    ctx: Dict[str, Any],
    lang: str = "en",
) -> str:
    msg = message.lower()

    if any(k in msg for k in ("weak", "improve", "struggl", "focus", "mistake", "wrong", "thappu", "kastam")):
        parts = []
        if lang == "ta":
            if ctx["weak_concepts"]:
                parts.append(
                    f"{ctx['course_title']} quiz முடிவுகளின்படி, நீங்கள் கவனம் செலுத்த வேண்டிய Weak sub-concepts:\n"
                    + "\n".join(f"- {c}" for c in ctx["weak_concepts"])
                )
            else:
                parts.append(
                    f"{ctx['course_title']}-ல் இதுவரை Weak sub-concepts எதுவும் இல்லை! மேலும் quizzes எழுதினால் துல்லியமாகச் சொல்ல முடியும்."
                )
            if ctx["recent_mistakes"]:
                m = ctx["recent_mistakes"][0]
                parts.append(
                    f"\nசமீபத்திய தவறைச் சரிபார்க்கவும் ({m['sub_concept']}):\n"
                    f"கேள்வி: {m['question']}\n"
                    f"உங்கள் பதில்: {m['your_answer']} | சரியான பதில்: {m['correct_answer']}\n"
                    f"காரணம்: {m['explanation']}"
                )
            return "\n".join(parts)

        if ctx["weak_concepts"]:
            parts.append(
                f"Based on your quiz results in {ctx['course_title']}, your current weak sub-concepts are:\n"
                + "\n".join(f"- {c}" for c in ctx["weak_concepts"])
            )
        else:
            parts.append(
                f"You don't have any weak sub-concepts recorded yet in {ctx['course_title']}! "
                "Complete more topic quizzes so I can pinpoint areas to improve."
            )
        if ctx["recent_mistakes"]:
            m = ctx["recent_mistakes"][0]
            parts.append(
                f"\nRecent mistake to review ({m['sub_concept']}):\n"
                f"Q: {m['question']}\n"
                f"Your answer: {m['your_answer']} | Correct: {m['correct_answer']}\n"
                f"Why: {m['explanation']}"
            )
        return "\n".join(parts)

    if any(k in msg for k in ("roadmap", "next", "study", "plan", "today", "day", "padikanum")):
        if lang == "ta":
            if ctx["pending_roadmap_tasks"]:
                return (
                    f"உங்கள் {ctx['course_title']} Personalized Roadmap-ன்படி அடுத்து படிக்க வேண்டியவை:\n"
                    + "\n".join(f"- {t}" for t in ctx["pending_roadmap_tasks"])
                    + "\n\nகுறிப்பு: Weak sub-concepts-க்கான notes படித்துவிட்டு மீண்டும் quiz முயற்சி செய்யுங்கள்."
                )
            return "உங்கள் roadmap tasks அனைத்தும் முடிந்துவிட்டன! அடுத்த topic quiz அல்லது Final Assessment-ஐ எழுதலாம்."

        if ctx["pending_roadmap_tasks"]:
            return (
                f"Here is what you should study next from your personalized {ctx['course_title']} roadmap:\n"
                + "\n".join(f"- {t}" for t in ctx["pending_roadmap_tasks"])
                + "\n\nTip: Focus on revising notes for your weak sub-concepts before reattempting the topic quiz."
            )
        return (
            "Your roadmap tasks are all caught up! Try taking the next pending topic quiz "
            f"or the {ctx['course_title']} Final Assessment if all topics are complete."
        )

    if any(k in msg for k in ("practice", "question", "example", "generate", "kelvi")):
        difficulty = "Easy"
        if "hard" in msg:
            difficulty = "Hard"
        elif "medium" in msg:
            difficulty = "Medium"

        topics = db.query(Topic).filter(Topic.course_id == ctx["course_id"]).all()
        matched_topic = next((t for t in topics if t.title.lower() in msg), None)

        q_query = db.query(Question).filter(
            Question.course_id == ctx["course_id"],
            Question.difficulty == difficulty,
        )
        if matched_topic:
            q_query = q_query.filter(Question.topic_id == matched_topic.id)

        q = q_query.first()
        if q:
            header = (
                f"{ctx['course_title']} ({q.difficulty}) பயிற்சி கேள்வி:\n\n"
                if lang == "ta"
                else f"Here is a {q.difficulty} practice question:\n\n"
            )
            ans_label = "சரியான பதில்" if lang == "ta" else "Answer"
            return (
                f"{header}"
                f"{q.question_text}\n"
                f"A) {q.option_a}\n"
                f"B) {q.option_b}\n"
                f"C) {q.option_c}\n"
                f"D) {q.option_d}\n\n"
                f"{ans_label}: {q.correct_answer} — {q.explanation}"
            )

    # Rich concept / comparison / debugging lookup from DB LearningMaterials + general CS knowledge
    all_topics = (
        db.query(Topic)
        .options(joinedload(Topic.learning_material), joinedload(Topic.course))
        .all()
    )
    for t in all_topics:
        if t.title.lower() in msg and any(w in msg for w in ("what", "explain", "how", "why", "epdi", "enna", "sollu", "example", "code")):
            mat = t.learning_material
            c_name = t.course.title if t.course else ctx["course_title"]
            if mat:
                if lang == "ta":
                    return (
                        f"**{c_name} — {t.title}**\n\n"
                        f"{mat.simple_explanation}\n\n"
                        f"முக்கிய குறிப்பு: {mat.learning_notes}\n\n"
                        f"Code Example:\n{mat.code_examples}"
                    )
                return (
                    f"**{c_name} — {t.title}**\n\n"
                    f"{mat.simple_explanation}\n\n"
                    f"Key Notes: {mat.learning_notes}\n\n"
                    f"Code Example:\n{mat.code_examples}"
                )

    # Check sub-concepts across all topics
    all_scs = (
        db.query(SubConcept)
        .options(joinedload(SubConcept.topic).joinedload(Topic.learning_material), joinedload(SubConcept.topic).joinedload(Topic.course))
        .all()
    )
    for sc in all_scs:
        if sc.name.lower() in msg and len(sc.name) >= 4:
            t = sc.topic
            mat = t.learning_material if t else None
            c_name = t.course.title if t and t.course else ctx["course_title"]
            if t and mat:
                if lang == "ta":
                    return (
                        f"**{c_name} → {t.title} ({sc.name})**\n\n"
                        f"{mat.simple_explanation}\n\n"
                        f"{mat.learning_notes}\n\nExample:\n{mat.code_examples}"
                    )
                return (
                    f"**{c_name} → {t.title} ({sc.name})**\n\n"
                    f"{mat.simple_explanation}\n\n"
                    f"{mat.learning_notes}\n\nExample:\n{mat.code_examples}"
                )

    # General CS / programming / debugging Q&A (works even for questions outside current course)
    general_qa = [
        (("java", "python"), "Java is statically typed and compiled to JVM bytecode (great for enterprise & strict OOP), while Python is dynamically typed and concise (great for AI/ML, scripting, and rapid prototyping).", "Java என்பது statically typed & JVM-ல் இயங்கும் வேகமான மொழி; Python என்பது எளிமையான syntax கொண்ட dynamically typed மொழி (AI/ML மற்றும் scripting-க்கு சிறந்தது)."),
        (("arraylist", "linkedlist"), "ArrayList uses a dynamic array (O(1) random access by index, O(N) middle insert), whereas LinkedList uses doubly-linked nodes (O(1) head/tail insert, O(N) index lookup).", "ArrayList-ல் index மூலம் O(1) வேகத்தில் எடுக்கலாம்; LinkedList-ல் நடுவில் சேர்ப்பது/நீக்குவது எளிது, ஆனால் index lookup O(N) ஆகும்."),
        (("nullpointer", "npe"), "A NullPointerException happens when you call a method or access a field on a reference that is null. Fix it by initializing objects before use, adding null checks, or using Optional.", "NullPointerException என்பது null-ஆக உள்ள object-ன் method-ஐ call செய்யும்போது வரும். Object-ஐ initialize செய்தும், null check போட்டதும் இதைத் தவிர்க்கலாம்."),
        (("api", "rest"), "A REST API lets a frontend talk to a backend over HTTP using JSON and standard methods: GET (read), POST (create), PUT/PATCH (update), DELETE (remove).", "REST API என்பது frontend-உம் backend-உம் HTTP + JSON மூலம் பேசும் வழி: GET (படிக்க), POST (உருவாக்க), PUT (மாற்ற), DELETE (நீக்க)."),
        (("oop", "polymorphism", "encapsulation", "abstraction"), "The 4 pillars of OOP are Encapsulation (hiding state via private fields + getters/setters), Inheritance (reusing parent behavior via extends), Polymorphism (one interface, multiple implementations via overriding/overloading), and Abstraction (exposing essential behavior via interfaces/abstract classes).", "OOP-ன் 4 தூண்கள்: Encapsulation (தரவைப் பாதுகாத்தல்), Inheritance (மரபுரிமை), Polymorphism (பல வடிவங்கள்), Abstraction (அவசியமானதை மட்டும் காட்டுதல்)."),
    ]
    for keywords, en_ans, ta_ans in general_qa:
        if all(k in msg for k in keywords) or (len(keywords) > 2 and any(k in msg for k in keywords)):
            return ta_ans if lang == "ta" else en_ans

    weak_summary = ", ".join(ctx["weak_concepts"][:3]) if ctx["weak_concepts"] else ("இன்னும் இல்லை" if lang == "ta" else "none identified yet")
    next_step = ctx["pending_roadmap_tasks"][0] if ctx["pending_roadmap_tasks"] else ("அடுத்த topic quiz-ஐத் தொடங்குங்கள்" if lang == "ta" else "Start your next topic quiz")
    if lang == "ta":
        return (
            f"வணக்கம் {ctx['student_name']}! ({ctx['course_title']} — Weak: {weak_summary} | அடுத்து: {next_step}). "
            "எந்த coding சந்தேகம், debugging கேள்வி, course, அல்லது assessment பற்றியும் நேரடியாகக் கேளுங்கள்!"
        )

    return (
        f"Hi {ctx['student_name']}! You're currently on {ctx['course_title']} "
        f"(Weak concepts: {weak_summary} | Next: {next_step}). "
        "Ask me any coding, debugging, or concept question, or ask to jump to any course, topic, or assessment!"
    )


def _detect_navigation_action(
    db: Session,
    student_id: int,
    message: str,
    default_course_id: int,
    lang: str = "en",
) -> tuple[Optional[Dict[str, Any]], Optional[str]]:
    """
    Centralized catalog/route matcher for ALL 14 courses, topic quizzes,
    assessments, roadmap, and progress views.
    """
    from app.services.quiz_service import get_final_assessment_status

    msg = message.lower().strip()
    courses = db.query(Course).order_by(Course.display_order.asc()).all()

    aliases = {
        "dsa": "dsa",
        "data structures": "dsa",
        "operating systems": "os",
        "computer networks": "cn",
        "machine learning": "ml",
        "data science": "data-science",
    }
    matched_course: Optional[Course] = None
    for alias, slug in aliases.items():
        if alias in msg:
            matched_course = next((c for c in courses if c.slug == slug), None)
            if matched_course:
                break

    if not matched_course:
        sorted_courses = sorted(courses, key=lambda c: len(c.title), reverse=True)
        for c in sorted_courses:
            title_l = c.title.lower()
            if title_l == "c":
                if re.search(r"\bc\b", msg) and "c++" not in msg:
                    matched_course = c
                    break
            elif title_l in msg or c.slug in msg:
                matched_course = c
                break

    target_course = matched_course or next((c for c in courses if c.id == default_course_id), None)
    if not target_course:
        return None, None

    icon = COURSE_ICON_MAP.get(target_course.slug, "📘")
    content_tier = "Full Course" if target_course.slug == "java" else "Core Topics"

    # 1. Final Assessment intent
    if any(k in msg for k in ("assessment", "final test", "final quiz", "final exam")):
        fa_status = get_final_assessment_status(db, student_id, target_course.id)
        if fa_status["unlocked"]:
            reply = (
                f"{icon} {target_course.title} Final Assessment-ஐ இப்போது open செய்கிறேன்!"
                if lang == "ta"
                else f"Opening the Complete {target_course.title} Final Assessment now!"
            )
            return (
                {
                    "type": "start_final_assessment",
                    "course_id": target_course.id,
                    "course_title": target_course.title,
                    "course_slug": target_course.slug,
                    "course_icon": icon,
                    "content_tier": content_tier,
                    "label": f"{icon} Open {target_course.title} Final Assessment",
                    "route": f"#/courses/{target_course.slug}/final-assessment",
                    "auto_navigate": True,
                },
                reply,
            )
        reply = (
            f"{icon} {target_course.title} Final Assessment இன்னும் lock ஆகியுள்ளது ({fa_status['completed_topics']}/{fa_status['total_topics']} topics முடிந்துள்ளன). "
            f"மீதமுள்ள quizzes முடிக்க {target_course.title} பக்கத்தை open செய்கிறேன்!"
            if lang == "ta"
            else (
                f"The {target_course.title} Final Assessment is locked until all {fa_status['total_topics']} "
                f"topic quizzes are completed ({fa_status['completed_topics']}/{fa_status['total_topics']} done). "
                f"Opening {target_course.title} topics now so you can finish the remaining quizzes!"
            )
        )
        return (
            {
                "type": "open_course_topics",
                "course_id": target_course.id,
                "course_title": target_course.title,
                "course_slug": target_course.slug,
                "course_icon": icon,
                "content_tier": content_tier,
                "label": f"{icon} Go to {target_course.title} Learning Path",
                "route": f"#/courses/{target_course.slug}",
                "auto_navigate": True,
            },
            reply,
        )

    # 2. Specific topic OR sub-concept intent (prioritize target_course, then search across all 14 courses)
    explicit_nav = any(
        k in msg for k in ("open", "go to", "start", "show", "select", "take", "poganum", "kaami", "kodu")
    ) or len(msg.split()) <= 2
    wants_quiz = any(k in msg for k in ("quiz", "test"))

    # Search topics & sub-concepts in target_course first, then globally
    candidate_topics = (
        db.query(Topic)
        .options(joinedload(Topic.sub_concepts), joinedload(Topic.course))
        .all()
    )
    candidate_topics.sort(key=lambda t: (0 if t.course_id == target_course.id else 1, t.topic_order))

    matched_topic: Optional[Topic] = None
    matched_sub_name: Optional[str] = None

    for t in candidate_topics:
        if t.title.lower() in msg:
            matched_topic = t
            break

    if not matched_topic:
        for t in candidate_topics:
            for sc in t.sub_concepts:
                if len(sc.name) >= 4 and sc.name.lower() in msg:
                    matched_topic = t
                    matched_sub_name = sc.name
                    break
            if matched_topic:
                break

    if matched_topic:
        c_obj = matched_topic.course or target_course
        c_icon = COURSE_ICON_MAP.get(c_obj.slug, "📘")
        sc_suffix = f" ({matched_sub_name})" if matched_sub_name else ""
        if wants_quiz:
            reply = (
                f"{c_icon} {c_obj.title} — {matched_topic.title}{sc_suffix} quiz-ஐத் தொடங்குகிறேன்!"
                if lang == "ta"
                else f"Launching the {c_obj.title} — {matched_topic.title}{sc_suffix} quiz!"
            )
            return (
                {
                    "type": "start_topic_quiz",
                    "course_id": c_obj.id,
                    "course_title": c_obj.title,
                    "course_slug": c_obj.slug,
                    "course_icon": c_icon,
                    "topic_id": matched_topic.id,
                    "topic_title": matched_topic.title,
                    "label": f"{c_icon} Start {matched_topic.title} Quiz",
                    "route": f"#/courses/{c_obj.slug}/topics/{matched_topic.id}/quiz",
                    "auto_navigate": explicit_nav or wants_quiz,
                },
                reply,
            )
        if explicit_nav:
            reply = (
                f"{c_icon} {c_obj.title} — {matched_topic.title}{sc_suffix} பக்கத்தை open செய்கிறேன்!"
                if lang == "ta"
                else f"Opening {c_obj.title} — {matched_topic.title}{sc_suffix}!"
            )
            return (
                {
                    "type": "open_topic_detail",
                    "course_id": c_obj.id,
                    "course_title": c_obj.title,
                    "course_slug": c_obj.slug,
                    "course_icon": c_icon,
                    "topic_id": matched_topic.id,
                    "topic_title": matched_topic.title,
                    "label": f"{c_icon} Open {matched_topic.title}{sc_suffix}",
                    "route": f"#/courses/{c_obj.slug}/topics/{matched_topic.id}",
                    "auto_navigate": True,
                },
                reply,
            )
        # Pure conceptual question about a topic/sub-concept: attach action button WITHOUT overwriting the detailed answer!
        return (
            {
                "type": "open_topic_detail",
                "course_id": c_obj.id,
                "course_title": c_obj.title,
                "course_slug": c_obj.slug,
                "course_icon": c_icon,
                "topic_id": matched_topic.id,
                "topic_title": matched_topic.title,
                "label": f"{c_icon} Study {matched_topic.title}{sc_suffix}",
                "route": f"#/courses/{c_obj.slug}/topics/{matched_topic.id}",
                "auto_navigate": False,
            },
            None,
        )

    # 3. Direct view navigation intents
    if any(k in msg for k in ("open roadmap", "go to roadmap", "show roadmap", "my roadmap")):
        return (
            {
                "type": "navigate",
                "view": "roadmap",
                "course_id": target_course.id,
                "course_title": target_course.title,
                "label": "📅 Open Daily Roadmap",
                "route": "#/roadmap",
                "auto_navigate": True,
            },
            f"உங்கள் {target_course.title} Daily Roadmap-ஐ open செய்கிறேன்!" if lang == "ta" else f"Opening your personalized {target_course.title} Daily Roadmap!",
        )
    if any(k in msg for k in ("open progress", "show progress", "ml insights", "analytics")):
        return (
            {
                "type": "navigate",
                "view": "progress",
                "course_id": target_course.id,
                "course_title": target_course.title,
                "label": "📈 Open Progress & ML Insights",
                "route": "#/progress",
                "auto_navigate": True,
            },
            f"{target_course.title} Progress & ML Insights பக்கத்தை open செய்கிறேன்!" if lang == "ta" else f"Opening Progress & ML Insights for {target_course.title}!",
        )
    if any(k in msg for k in ("all courses", "open courses", "show courses")):
        return (
            {
                "type": "navigate",
                "view": "courses",
                "label": "📚 Browse All 14 Courses",
                "route": "#/courses",
                "auto_navigate": True,
            },
            "அனைத்து 14 Courses பக்கத்தையும் open செய்கிறேன்!" if lang == "ta" else "Opening All 14 Courses!",
        )

    # 4. Any of the 14 courses matched directly (e.g., "sql", "open python", "machine learning")
    if matched_course:
        explicit_nav = any(
            k in msg for k in ("open", "go to", "start", "show", "select", "learn", "topics", "course", "poganum", "kaami", "kodu")
        ) or len(msg.split()) <= 2
        reply = (
            f"{icon} {matched_course.title} ({content_tier}) course-க்குச் செல்ல கீழே உள்ள button-ஐ click செய்யவும்."
            if lang == "ta"
            else f"Here is the direct link to {matched_course.title} ({content_tier}):"
        )
        return (
            {
                "type": "open_course_topics",
                "course_id": matched_course.id,
                "course_title": matched_course.title,
                "course_slug": matched_course.slug,
                "course_icon": icon,
                "content_tier": content_tier,
                "label": f"{icon} Open {matched_course.title} Course",
                "route": f"#/courses/{matched_course.slug}",
                "auto_navigate": explicit_nav,
            },
            reply,
        )

    return None, None


async def generate_chat_reply(
    db: Session,
    student: Student,
    message: str,
    course_id: Optional[int] = None,
) -> Dict[str, Any]:
    settings = get_settings()
    lang = _detect_language(message)
    ctx = build_student_context(db, student, course_id)
    action, action_reply = _detect_navigation_action(db, student.id, message, ctx["course_id"], lang=lang)

    # Save user message
    db.add(
        ChatbotConversation(
            student_id=student.id,
            course_id=ctx["course_id"],
            role="user",
            message=message,
            context_snapshot=ctx,
        )
    )
    db.flush()

    used_llm = False
    reply = ""

    if action_reply:
        reply = action_reply
    elif settings.llm_api_key:
        lang_instruction = "Respond in clear, natural Tamil." if lang == "ta" else "Respond in clear English."
        system_prompt = (
            "You are an encouraging, concise AI Engineering Tutor for the AI-Powered Personalized Learning Path "
            f"Recommendation System. {lang_instruction} Always ground your advice in the student's actual data below.\n\n"
            f"Student: {ctx['student_name']} ({ctx['department']}, Year {ctx['engineering_year']})\n"
            f"Course: {ctx['course_title']}\n"
            f"Weak sub-concepts: {ctx['weak_concepts']}\n"
            f"Average sub-concepts: {ctx['average_concepts']}\n"
            f"Strong sub-concepts: {ctx['strong_concepts']}\n"
            f"Recent mistakes: {ctx['recent_mistakes']}\n"
            f"Pending roadmap tasks: {ctx['pending_roadmap_tasks']}\n\n"
            "Explain concepts simply, clarify wrong answers, suggest what to study next, and generate practice "
            "questions when asked."
        )
        try:
            async with httpx.AsyncClient(timeout=20.0) as client:
                resp = await client.post(
                    f"{settings.llm_base_url.rstrip('/')}/chat/completions",
                    headers={
                        "Authorization": f"Bearer {settings.llm_api_key}",
                        "Content-Type": "application/json",
                    },
                    json={
                        "model": settings.llm_model,
                        "messages": [
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": message},
                        ],
                        "temperature": 0.4,
                        "max_tokens": 500,
                    },
                )
                if resp.status_code == 200:
                    data = resp.json()
                    reply = data["choices"][0]["message"]["content"].strip()
                    used_llm = True
        except Exception:
            used_llm = False

    if not reply:
        reply = _generate_grounded_fallback_reply(db, message, ctx, lang=lang)

    db.add(
        ChatbotConversation(
            student_id=student.id,
            course_id=ctx["course_id"],
            role="assistant",
            message=reply,
            context_snapshot=None,
        )
    )
    db.commit()

    return {
        "reply": reply,
        "used_llm": used_llm,
        "context_summary": {
            "course_title": ctx["course_title"],
            "weak_count": len(ctx["weak_concepts"]),
            "pending_tasks_count": len(ctx["pending_roadmap_tasks"]),
        },
        "action": action,
    }
