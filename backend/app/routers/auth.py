from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.auth import create_access_token, get_current_student, hash_password, verify_password
from app.database import get_db
from app.models import Course, Enrollment, Student
from app.schemas import StudentLogin, StudentOut, StudentRegister, TokenResponse

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register_student(payload: StudentRegister, db: Session = Depends(get_db)):
    existing = db.query(Student).filter(Student.email == payload.email.lower()).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="An account with this email already exists.",
        )

    student = Student(
        name=payload.name.strip(),
        email=payload.email.lower(),
        password_hash=hash_password(payload.password),
        college_name=payload.college_name.strip(),
        department=payload.department.strip(),
        engineering_year=payload.engineering_year,
    )
    db.add(student)
    db.flush()

    # Auto-enroll in Java (first active course) so the student can start immediately
    java_course = db.query(Course).filter(Course.slug == "java").first()
    if java_course:
        db.add(Enrollment(student_id=student.id, course_id=java_course.id))

    db.commit()
    db.refresh(student)

    token = create_access_token(
        {
            "sub": str(student.id),
            "engineering_year": student.engineering_year,
            "department": student.department,
        }
    )
    return TokenResponse(access_token=token, student=StudentOut.model_validate(student))


@router.post("/login", response_model=TokenResponse)
def login_student(payload: StudentLogin, db: Session = Depends(get_db)):
    student = db.query(Student).filter(Student.email == payload.email.lower()).first()
    if not student or not verify_password(payload.password, student.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )

    token = create_access_token(
        {
            "sub": str(student.id),
            "engineering_year": student.engineering_year,
            "department": student.department,
        }
    )
    return TokenResponse(access_token=token, student=StudentOut.model_validate(student))


@router.post("/token", response_model=TokenResponse)
def login_oauth_form(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    """OAuth2-compatible token endpoint for Swagger UI Authorize button."""
    student = db.query(Student).filter(Student.email == form_data.username.lower()).first()
    if not student or not verify_password(form_data.password, student.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )
    token = create_access_token(
        {
            "sub": str(student.id),
            "engineering_year": student.engineering_year,
            "department": student.department,
        }
    )
    return TokenResponse(access_token=token, student=StudentOut.model_validate(student))


@router.get("/me", response_model=StudentOut)
def get_me(current_student: Student = Depends(get_current_student)):
    return StudentOut.model_validate(current_student)
