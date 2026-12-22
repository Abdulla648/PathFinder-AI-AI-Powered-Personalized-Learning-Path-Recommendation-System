from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Boolean,
    DECIMAL,
    Enum,
    ForeignKey,
    TIMESTAMP,
    JSON,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import relationship
from app.database import Base


class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    email = Column(String(160), nullable=False, unique=True, index=True)
    password_hash = Column(String(255), nullable=False)
    college_name = Column(String(200), nullable=False)
    department = Column(String(100), nullable=False)
    engineering_year = Column(Integer, nullable=False)
    created_at = Column(TIMESTAMP, server_default=func.current_timestamp())
    updated_at = Column(
        TIMESTAMP, server_default=func.current_timestamp(), onupdate=func.current_timestamp()
    )

    enrollments = relationship("Enrollment", back_populates="student", cascade="all, delete-orphan")
    quiz_attempts = relationship("QuizAttempt", back_populates="student", cascade="all, delete-orphan")
    sub_concept_performances = relationship(
        "SubConceptPerformance", back_populates="student", cascade="all, delete-orphan"
    )
    roadmaps = relationship("Roadmap", back_populates="student", cascade="all, delete-orphan")
    chat_messages = relationship(
        "ChatbotConversation", back_populates="student", cascade="all, delete-orphan"
    )


class Course(Base):
    __tablename__ = "courses"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(120), nullable=False, unique=True)
    slug = Column(String(120), nullable=False, unique=True)
    description = Column(Text, nullable=False)
    category = Column(String(80), nullable=False)
    icon = Column(String(50), default="book")
    is_active = Column(Boolean, nullable=False, default=False)
    display_order = Column(Integer, nullable=False, default=0)
    created_at = Column(TIMESTAMP, server_default=func.current_timestamp())

    topics = relationship("Topic", back_populates="course", cascade="all, delete-orphan")
    enrollments = relationship("Enrollment", back_populates="course", cascade="all, delete-orphan")


class Enrollment(Base):
    __tablename__ = "enrollments"
    __table_args__ = (UniqueConstraint("student_id", "course_id", name="uq_student_course"),)

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False)
    course_id = Column(Integer, ForeignKey("courses.id", ondelete="CASCADE"), nullable=False)
    enrolled_at = Column(TIMESTAMP, server_default=func.current_timestamp())

    student = relationship("Student", back_populates="enrollments")
    course = relationship("Course", back_populates="enrollments")


class Topic(Base):
    __tablename__ = "topics"
    __table_args__ = (UniqueConstraint("course_id", "slug", name="uq_course_topic_slug"),)

    id = Column(Integer, primary_key=True, index=True)
    course_id = Column(Integer, ForeignKey("courses.id", ondelete="CASCADE"), nullable=False)
    title = Column(String(150), nullable=False)
    slug = Column(String(150), nullable=False)
    summary = Column(Text, nullable=False)
    topic_order = Column(Integer, nullable=False)
    estimated_minutes = Column(Integer, nullable=False, default=30)

    course = relationship("Course", back_populates="topics")
    sub_concepts = relationship("SubConcept", back_populates="topic", cascade="all, delete-orphan")
    learning_material = relationship(
        "LearningMaterial", back_populates="topic", uselist=False, cascade="all, delete-orphan"
    )
    questions = relationship("Question", back_populates="topic", cascade="all, delete-orphan")


class SubConcept(Base):
    __tablename__ = "sub_concepts"
    __table_args__ = (UniqueConstraint("topic_id", "name", name="uq_topic_subconcept"),)

    id = Column(Integer, primary_key=True, index=True)
    topic_id = Column(Integer, ForeignKey("topics.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(150), nullable=False)
    description = Column(Text, nullable=True)

    topic = relationship("Topic", back_populates="sub_concepts")
    questions = relationship("Question", back_populates="sub_concept", cascade="all, delete-orphan")


class LearningMaterial(Base):
    __tablename__ = "learning_materials"

    id = Column(Integer, primary_key=True, index=True)
    topic_id = Column(Integer, ForeignKey("topics.id", ondelete="CASCADE"), nullable=False, unique=True)
    learning_notes = Column(Text, nullable=False)
    simple_explanation = Column(Text, nullable=False)
    code_examples = Column(Text, nullable=False)
    video_url = Column(String(500), nullable=True)
    video_title = Column(String(200), nullable=True)
    updated_at = Column(
        TIMESTAMP, server_default=func.current_timestamp(), onupdate=func.current_timestamp()
    )

    topic = relationship("Topic", back_populates="learning_material")


class Question(Base):
    __tablename__ = "questions"

    id = Column(Integer, primary_key=True, index=True)
    course_id = Column(Integer, ForeignKey("courses.id", ondelete="CASCADE"), nullable=False)
    topic_id = Column(Integer, ForeignKey("topics.id", ondelete="CASCADE"), nullable=False)
    sub_concept_id = Column(Integer, ForeignKey("sub_concepts.id", ondelete="CASCADE"), nullable=False)
    difficulty = Column(Enum("Easy", "Medium", "Hard", name="difficulty_enum"), nullable=False)
    question_text = Column(Text, nullable=False)
    option_a = Column(String(500), nullable=False)
    option_b = Column(String(500), nullable=False)
    option_c = Column(String(500), nullable=False)
    option_d = Column(String(500), nullable=False)
    correct_answer = Column(Enum("A", "B", "C", "D", name="answer_enum"), nullable=False)
    explanation = Column(Text, nullable=False)
    created_at = Column(TIMESTAMP, server_default=func.current_timestamp())

    topic = relationship("Topic", back_populates="questions")
    sub_concept = relationship("SubConcept", back_populates="questions")


class QuizAttempt(Base):
    __tablename__ = "quiz_attempts"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False)
    course_id = Column(Integer, ForeignKey("courses.id", ondelete="CASCADE"), nullable=False)
    topic_id = Column(Integer, ForeignKey("topics.id", ondelete="SET NULL"), nullable=True)
    is_final_assessment = Column(Boolean, nullable=False, default=False)
    attempt_number = Column(Integer, nullable=False, default=1)
    total_questions = Column(Integer, nullable=False)
    correct_answers = Column(Integer, nullable=False)
    score_percentage = Column(DECIMAL(5, 2), nullable=False)
    recommended_difficulty = Column(
        Enum("Easy", "Medium", "Hard", name="rec_diff_enum"), nullable=False, default="Medium"
    )
    started_at = Column(TIMESTAMP, server_default=func.current_timestamp())
    completed_at = Column(TIMESTAMP, server_default=func.current_timestamp())

    student = relationship("Student", back_populates="quiz_attempts")
    answers = relationship("StudentAnswer", back_populates="attempt", cascade="all, delete-orphan")


class StudentAnswer(Base):
    __tablename__ = "student_answers"

    id = Column(Integer, primary_key=True, index=True)
    attempt_id = Column(Integer, ForeignKey("quiz_attempts.id", ondelete="CASCADE"), nullable=False)
    question_id = Column(Integer, ForeignKey("questions.id", ondelete="CASCADE"), nullable=False)
    sub_concept_id = Column(Integer, ForeignKey("sub_concepts.id", ondelete="CASCADE"), nullable=False)
    selected_answer = Column(Enum("A", "B", "C", "D", name="sel_ans_enum"), nullable=True)
    is_correct = Column(Boolean, nullable=False)

    attempt = relationship("QuizAttempt", back_populates="answers")
    question = relationship("Question")
    sub_concept = relationship("SubConcept")


class SubConceptPerformance(Base):
    __tablename__ = "sub_concept_performance"
    __table_args__ = (UniqueConstraint("student_id", "sub_concept_id", name="uq_student_subconcept"),)

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False)
    course_id = Column(Integer, ForeignKey("courses.id", ondelete="CASCADE"), nullable=False)
    topic_id = Column(Integer, ForeignKey("topics.id", ondelete="CASCADE"), nullable=False)
    sub_concept_id = Column(Integer, ForeignKey("sub_concepts.id", ondelete="CASCADE"), nullable=False)
    latest_score = Column(DECIMAL(5, 2), nullable=False, default=0.00)
    previous_score = Column(DECIMAL(5, 2), nullable=True)
    average_score = Column(DECIMAL(5, 2), nullable=False, default=0.00)
    attempts_count = Column(Integer, nullable=False, default=0)
    total_questions_answered = Column(Integer, nullable=False, default=0)
    total_correct = Column(Integer, nullable=False, default=0)
    repeated_mistakes = Column(Integer, nullable=False, default=0)
    status = Column(
        Enum("Strong", "Average", "Weak", name="perf_status_enum"), nullable=False, default="Weak"
    )
    recommended_difficulty = Column(
        Enum("Easy", "Medium", "Hard", name="scp_diff_enum"), nullable=False, default="Easy"
    )
    last_updated = Column(
        TIMESTAMP, server_default=func.current_timestamp(), onupdate=func.current_timestamp()
    )

    student = relationship("Student", back_populates="sub_concept_performances")
    topic = relationship("Topic")
    sub_concept = relationship("SubConcept")


class FinalAssessment(Base):
    __tablename__ = "final_assessments"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False)
    course_id = Column(Integer, ForeignKey("courses.id", ondelete="CASCADE"), nullable=False)
    attempt_id = Column(Integer, ForeignKey("quiz_attempts.id", ondelete="CASCADE"), nullable=False)
    overall_score = Column(DECIMAL(5, 2), nullable=False)
    strong_count = Column(Integer, nullable=False, default=0)
    average_count = Column(Integer, nullable=False, default=0)
    weak_count = Column(Integer, nullable=False, default=0)
    analysis_json = Column(JSON, nullable=False)
    created_at = Column(TIMESTAMP, server_default=func.current_timestamp())


class Roadmap(Base):
    __tablename__ = "roadmaps"
    __table_args__ = (UniqueConstraint("student_id", "course_id", name="uq_student_course_roadmap"),)

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False)
    course_id = Column(Integer, ForeignKey("courses.id", ondelete="CASCADE"), nullable=False)
    title = Column(String(200), nullable=False)
    summary = Column(Text, nullable=False)
    total_days = Column(Integer, nullable=False, default=5)
    generated_at = Column(TIMESTAMP, server_default=func.current_timestamp())
    updated_at = Column(
        TIMESTAMP, server_default=func.current_timestamp(), onupdate=func.current_timestamp()
    )

    student = relationship("Student", back_populates="roadmaps")
    tasks = relationship("RoadmapTask", back_populates="roadmap", cascade="all, delete-orphan")


class RoadmapTask(Base):
    __tablename__ = "roadmap_tasks"

    id = Column(Integer, primary_key=True, index=True)
    roadmap_id = Column(Integer, ForeignKey("roadmaps.id", ondelete="CASCADE"), nullable=False)
    day_number = Column(Integer, nullable=False)
    topic_id = Column(Integer, ForeignKey("topics.id", ondelete="SET NULL"), nullable=True)
    sub_concept_id = Column(Integer, ForeignKey("sub_concepts.id", ondelete="SET NULL"), nullable=True)
    task_title = Column(String(255), nullable=False)
    task_description = Column(Text, nullable=False)
    task_type = Column(
        Enum(
            "revision",
            "notes",
            "examples",
            "practice_easy",
            "practice_medium",
            "practice_hard",
            "reattempt",
            "reassessment",
            name="task_type_enum",
        ),
        nullable=False,
    )
    target_difficulty = Column(
        Enum("Easy", "Medium", "Hard", name="task_diff_enum"), nullable=True
    )
    is_completed = Column(Boolean, nullable=False, default=False)
    completed_at = Column(TIMESTAMP, nullable=True)

    roadmap = relationship("Roadmap", back_populates="tasks")
    topic = relationship("Topic")
    sub_concept = relationship("SubConcept")


class ChatbotConversation(Base):
    __tablename__ = "chatbot_conversations"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False)
    course_id = Column(Integer, ForeignKey("courses.id", ondelete="SET NULL"), nullable=True)
    role = Column(Enum("user", "assistant", name="chat_role_enum"), nullable=False)
    message = Column(Text, nullable=False)
    context_snapshot = Column(JSON, nullable=True)
    created_at = Column(TIMESTAMP, server_default=func.current_timestamp())

    student = relationship("Student", back_populates="chat_messages")
