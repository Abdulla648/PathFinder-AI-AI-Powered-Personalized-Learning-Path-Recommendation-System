from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.auth import get_current_student
from app.database import get_db
from app.models import ChatbotConversation, Student
from app.schemas import ChatMessageOut, ChatRequest, ChatResponse
from app.services.chatbot_service import generate_chat_reply

router = APIRouter(prefix="/api/chatbot", tags=["AI Learning Assistant"])


@router.get("/history", response_model=List[ChatMessageOut])
def get_chat_history(
    limit: int = 30,
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student),
):
    messages = (
        db.query(ChatbotConversation)
        .filter(ChatbotConversation.student_id == current_student.id)
        .order_by(ChatbotConversation.created_at.desc(), ChatbotConversation.id.desc())
        .limit(limit)
        .all()
    )
    return list(reversed(messages))


@router.post("/ask", response_model=ChatResponse)
async def ask_chatbot(
    payload: ChatRequest,
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student),
):
    result = await generate_chat_reply(
        db=db,
        student=current_student,
        message=payload.message,
        course_id=payload.course_id,
    )
    return ChatResponse(**result)
