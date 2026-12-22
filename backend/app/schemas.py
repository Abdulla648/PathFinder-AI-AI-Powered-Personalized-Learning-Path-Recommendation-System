from datetime import datetime
from typing import List, Optional, Dict, Any, Literal
from pydantic import BaseModel, EmailStr, Field


# --- Auth & Student Schemas ---
class StudentRegister(BaseModel):
    name: str = Field(..., min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(..., min_length=6, max_length=100)
    college_name: str = Field(..., min_length=2, max_length=200)
    department: str = Field(..., min_length=2, max_length=100)
    engineering_year: int = Field(..., ge=1, le=4)


class StudentLogin(BaseModel):
    email: EmailStr
    password: str


class StudentOut(BaseModel):
    id: int
    name: str
    email: EmailStr
    college_name: str
    department: str
    engineering_year: int
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    student: StudentOut


# --- Course & Topic Schemas ---
class CourseOut(BaseModel):
    id: int
    title: str
    slug: str
    description: str
    category: str
    icon: str
    is_active: bool
    display_order: int
    is_enrolled: bool = False
    completion_percentage: float = 0.0
    topic_count: int = 0
    content_tier: str = "Core Topics"

    class Config:
        from_attributes = True


class SubConceptOut(BaseModel):
    id: int
    topic_id: int
    name: str
    description: Optional[str] = None

    class Config:
        from_attributes = True


class LearningMaterialOut(BaseModel):
    learning_notes: str
    simple_explanation: str
    code_examples: str
    video_url: Optional[str] = None
    video_title: Optional[str] = None

    class Config:
        from_attributes = True


class TopicOut(BaseModel):
    id: int
    course_id: int
    title: str
    slug: str
    summary: str
    topic_order: int
    estimated_minutes: int
    quiz_completed: bool = False
    latest_score: Optional[float] = None
    attempts_count: int = 0
    sub_concepts: List[SubConceptOut] = []

    class Config:
        from_attributes = True


class TopicDetailOut(TopicOut):
    learning_material: Optional[LearningMaterialOut] = None


# --- Quiz & Assessment Schemas ---
class QuestionOut(BaseModel):
    id: int
    course_id: int
    topic_id: int
    topic_title: Optional[str] = None
    sub_concept_id: int
    sub_concept_name: Optional[str] = None
    difficulty: Literal["Easy", "Medium", "Hard"]
    question_text: str
    option_a: str
    option_b: str
    option_c: str
    option_d: str

    class Config:
        from_attributes = True


class AnswerSubmit(BaseModel):
    question_id: int
    selected_answer: Optional[Literal["A", "B", "C", "D"]] = None


class QuizSubmission(BaseModel):
    answers: List[AnswerSubmit]


class SubConceptAnalysisItem(BaseModel):
    sub_concept_id: int
    sub_concept_name: str
    topic_id: int
    topic_title: str
    total_questions: int
    correct_answers: int
    score: float
    previous_score: Optional[float] = None
    improvement_delta: Optional[float] = None
    status: Literal["Strong", "Average", "Weak"]
    recommended_difficulty: Literal["Easy", "Medium", "Hard"]
    recommendation: str
    repeated_mistakes: int = 0


class TopicBreakdownItem(BaseModel):
    topic_id: int
    topic_title: str
    total_questions: int
    correct_answers: int
    score: float
    status: Literal["Strong", "Average", "Weak"]


class QuestionFeedbackItem(BaseModel):
    question_id: int
    question_text: str
    sub_concept_name: str
    difficulty: str
    selected_answer: Optional[str]
    correct_answer: str
    is_correct: bool
    explanation: str


class QuizResultOut(BaseModel):
    attempt_id: int
    is_final_assessment: bool
    attempt_number: int
    total_questions: int
    correct_answers: int
    score_percentage: float
    recommended_difficulty: Literal["Easy", "Medium", "Hard"]
    difficulty_explanation: str
    sub_concept_analysis: List[SubConceptAnalysisItem]
    topic_breakdown: List[TopicBreakdownItem] = []
    strong_concepts: List[str]
    average_concepts: List[str]
    weak_concepts: List[str]
    question_feedback: List[QuestionFeedbackItem]
    roadmap_updated: bool = True


class FinalAssessmentStatusOut(BaseModel):
    unlocked: bool
    completed_topics: int
    total_topics: int
    missing_topics: List[str]
    latest_final_score: Optional[float] = None
    attempts_count: int = 0


# --- Roadmap Schemas ---
class RoadmapTaskOut(BaseModel):
    id: int
    day_number: int
    topic_id: Optional[int] = None
    topic_title: Optional[str] = None
    sub_concept_id: Optional[int] = None
    sub_concept_name: Optional[str] = None
    task_title: str
    task_description: str
    task_type: str
    target_difficulty: Optional[str] = None
    is_completed: bool
    completed_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class RoadmapOut(BaseModel):
    id: int
    course_id: int
    title: str
    summary: str
    total_days: int
    completion_percentage: float
    updated_at: Optional[datetime] = None
    tasks: List[RoadmapTaskOut]


class TaskToggleIn(BaseModel):
    is_completed: bool


# --- Chatbot Schemas ---
class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)
    course_id: Optional[int] = None


class ChatMessageOut(BaseModel):
    id: int
    role: Literal["user", "assistant"]
    message: str
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class ChatResponse(BaseModel):
    reply: str
    used_llm: bool
    context_summary: Dict[str, Any]
    action: Optional[Dict[str, Any]] = None
