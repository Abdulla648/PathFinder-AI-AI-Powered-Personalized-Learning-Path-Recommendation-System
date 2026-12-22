# AI-Powered Personalized Learning Path Recommendation System

A full-stack, responsive educational SaaS application built for engineering students across all departments and all four academic years. It analyzes each student's topic-wise and sub-concept-wise quiz performance, adapts question difficulty, generates a dynamic day-by-day learning roadmap, and provides a context-aware AI Learning Assistant chatbot.

## Architecture & Folder Structure

```text
PROJECT_5/
├── frontend/                  # Responsive HTML, CSS, JavaScript + Chart.js
│   ├── index.html
│   ├── css/styles.css
│   └── js/
│       ├── api.js             # Authenticated REST client
│       ├── charts.js          # Chart.js visualizations
│       └── app.js             # SPA views, quiz engine, roadmap, chatbot
├── backend/                   # Python FastAPI REST API + Swagger (/docs)
│   ├── requirements.txt
│   └── app/
│       ├── main.py            # FastAPI entrypoint & static frontend mount
│       ├── config.py          # Env-based settings & configurable thresholds
│       ├── database.py        # SQLAlchemy MySQL engine & session
│       ├── models.py          # 14 relational MySQL ORM models
│       ├── schemas.py         # Pydantic request/response schemas
│       ├── auth.py            # JWT authentication & bcrypt hashing
│       ├── seed.py            # 14 courses + full Java curriculum (10 topics, 40 sub-concepts, 120 questions)
│       ├── routers/           # auth, courses, quizzes, roadmap, analytics, chatbot
│       └── services/          # analysis_service, quiz_service, roadmap_service, chatbot_service
├── database/
│   └── schema.sql             # Complete MySQL DDL schema
├── ml/                        # Scikit-learn + Pandas + NumPy pipeline
│   ├── train_model.py         # Trains & evaluates RandomForestClassifier + StandardScaler
│   └── predictor.py           # Runs live predictions on student SubConceptPerformance
├── tests/
│   └── test_ml_and_analysis.py
└── .env.example
```

## Key Features

1. **Student Registration & Secure Login**: Collects Name, Email, Password (bcrypt hashed), College Name, Department, and Engineering Year (1st–4th). No department restrictions on course enrollment.
2. **14 Engineering Courses (Java Fully Implemented in v1)**: Java, Python, C, C++, HTML, CSS, JavaScript, SQL, DBMS, DSA, Operating Systems, Computer Networks, Machine Learning, Data Science.
3. **Java Curriculum**: 10 topics (*Variables, Data Types, Operators, Conditional Statements, Loops, Arrays, Methods, OOP, Exception Handling, Collections*), each with learning notes, simple explanations, code examples, optional video lesson, and a compulsory quiz.
4. **Sub-Concept-Wise Quiz Analysis**: Every question is tagged with `course_id`, `topic_id`, `sub_concept_id`, and `difficulty` (`Easy`, `Medium`, `Hard`). Classifies each sub-concept using configurable thresholds (`>= 80%` Strong, `50–79%` Average, `< 50%` Weak).
5. **Complete Java Final Assessment**: Unlocks after all 10 Java topic quizzes are completed; evaluates all topics and sub-concepts using the same tagged analysis engine.
6. **Adaptive Difficulty & Dynamic Day-by-Day Roadmap**: Automatically adjusts next question difficulty and regenerates a personalized multi-day study plan after every quiz or reassessment.
7. **Rule-Based vs. Scikit-learn ML Separation**:
   - **Rule-Based Engine**: Transparent threshold classification, repeated-mistake tracking, and attempt-over-attempt delta.
   - **Scikit-learn ML Module**: Trained `RandomForestClassifier + StandardScaler` (`ml/train_model.py`) predicting mastery tier (`Needs Support`, `Developing`, `Proficient`) and readiness index from real student performance vectors, with low-sample confidence capping and explainable `reason_tags`. See [docs/model-card.md](file:///c:/Users/ASUS/Downloads/PROJECT_5/docs/model-card.md).
8. **AI Learning Assistant Chatbot**: Floating bottom-right assistant grounded in the logged-in student's actual weak concepts, quiz mistakes, and roadmap. Supports any OpenAI-compatible LLM via `LLM_API_KEY` in `.env`, with a grounded local fallback when no key is set.

## Non-Goals (v1.1 Scope)
- **Full Content for All 14 Courses**: Only **Java** is active in v1.1 (10 topics, 40 sub-concepts, 120 questions). The remaining 13 courses are intentionally marked **Planned / Syllabus Only** and are not shown as active enrolled chips on the dashboard.
- **Production Institutional ML Training**: The Scikit-learn model is trained on synthetic educational vectors; see [docs/model-card.md](file:///c:/Users/ASUS/Downloads/PROJECT_5/docs/model-card.md) for cold-start and dataset caveats.
- **Public Swagger Exposure**: The Swagger API Docs sidebar link is hidden by default (`SHOW_API_DOCS_NAV=false` in `.env`) and should only be enabled in dev/admin environments.

## Setup & Running Locally

### 1. Prerequisites
- Python 3.10+
- MySQL Server 8.0+

### 2. Create MySQL Database
```sql
SOURCE database/schema.sql;
```
*(Or create `personalized_learning_db` in MySQL and let FastAPI create tables and seed data automatically on startup.)*

### 3. Configure Environment
Copy `.env.example` to `.env` and update `DATABASE_URL` with your MySQL credentials (and optionally `LLM_API_KEY`):
```bash
cp .env.example .env
```

### 4. Install Dependencies & Train ML Model
```bash
cd backend
pip install -r requirements.txt
cd ..
python -m ml.train_model
```

### 5. Run the Application
```bash
cd backend
uvicorn app.main:app --reload --port 8000
```
- **Web Application**: `http://localhost:8000`
- **Swagger API Docs**: `http://localhost:8000/docs`

### 6. Run Tests
```bash
pytest tests/
```

## Demo & Clean Screenshot Checklist
- Use browser DevTools device/viewport capture (`Ctrl+Shift+P` -> *Capture full size screenshot*) or a clean browser window instead of OS Snipping Tool overlays so no floating toolbars or desktop notifications appear.
- Verify the top-right badge displays the logged-in student's real **Engineering Year** and **Department**.
- Ensure `SHOW_API_DOCS_NAV=false` (default) so **Swagger API Docs** does not clutter the student sidebar.
- Capture distinct views: **Dashboard** (actions & progress formula), **Java Learning Path**, **Quiz Analysis** (sub-concept table), **Daily Roadmap**, and **Progress & ML Insights** (charts + calibrated confidence & reason signals).

## v1.2 Release Freeze Note
- **What Changed in v1.2**:
  - **Roadmap Sync**: Progress & ML Insights and Daily Roadmap now read from the exact same persisted `Roadmap` & `RoadmapTask` state for the active course (auto-initializing starter roadmaps consistently).
  - **Profile / Year Sync**: JWT claims and DB profile responses carry `engineering_year` and `department` with no hardcoded `"Year 1"` fallback.
  - **Honest Course Status & Clean Labels**: Courses distinguish `Full Course` (Java, 10 topics) from `Core Topics` (5 topics each across the other 13 courses) consistently across Dashboard and All Courses; repetitive `Topic: Sub-concept` prefixes are deduplicated.
  - **3-Theme Switcher**: Added persisted **Light**, **Dark**, and **Aurora** themes in the topbar.
  - **Bilingual & Actionable AI Chatbot**: Added Tamil/Tanglish & English detection, removed quick-prompt chips, and added direct action links/navigation for all 14 courses and assessments.
- **Freeze Status**: Core auth, quiz scoring, the 120-question Java bank, and `start_project.bat` are frozen; no further core refactors are planned.
