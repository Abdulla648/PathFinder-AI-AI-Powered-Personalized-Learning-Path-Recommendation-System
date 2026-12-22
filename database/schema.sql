-- ============================================================================
-- AI-Powered Personalized Learning Path Recommendation System
-- MySQL Database Schema
-- ============================================================================

CREATE DATABASE IF NOT EXISTS personalized_learning_db
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE personalized_learning_db;

-- 1. Students
CREATE TABLE IF NOT EXISTS students (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(120) NOT NULL,
    email VARCHAR(160) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    college_name VARCHAR(200) NOT NULL,
    department VARCHAR(100) NOT NULL,
    engineering_year TINYINT NOT NULL CHECK (engineering_year BETWEEN 1 AND 4),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_students_email (email)
) ENGINE=InnoDB;

-- 2. Courses (14 engineering & CS courses; Java fully implemented in v1)
CREATE TABLE IF NOT EXISTS courses (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(120) NOT NULL UNIQUE,
    slug VARCHAR(120) NOT NULL UNIQUE,
    description TEXT NOT NULL,
    category VARCHAR(80) NOT NULL,
    icon VARCHAR(50) DEFAULT 'book',
    is_active BOOLEAN NOT NULL DEFAULT FALSE,
    display_order INT NOT NULL DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- 3. Student Course Enrollments (unrestricted by department)
CREATE TABLE IF NOT EXISTS enrollments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    course_id INT NOT NULL,
    enrolled_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uq_student_course (student_id, course_id),
    CONSTRAINT fk_enroll_student FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
    CONSTRAINT fk_enroll_course FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- 4. Topics
CREATE TABLE IF NOT EXISTS topics (
    id INT AUTO_INCREMENT PRIMARY KEY,
    course_id INT NOT NULL,
    title VARCHAR(150) NOT NULL,
    slug VARCHAR(150) NOT NULL,
    summary TEXT NOT NULL,
    topic_order INT NOT NULL,
    estimated_minutes INT NOT NULL DEFAULT 30,
    UNIQUE KEY uq_course_topic_slug (course_id, slug),
    CONSTRAINT fk_topic_course FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE,
    INDEX idx_topics_course_order (course_id, topic_order)
) ENGINE=InnoDB;

-- 5. Sub-concepts
CREATE TABLE IF NOT EXISTS sub_concepts (
    id INT AUTO_INCREMENT PRIMARY KEY,
    topic_id INT NOT NULL,
    name VARCHAR(150) NOT NULL,
    description TEXT,
    UNIQUE KEY uq_topic_subconcept (topic_id, name),
    CONSTRAINT fk_subconcept_topic FOREIGN KEY (topic_id) REFERENCES topics(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- 6. Learning Materials
CREATE TABLE IF NOT EXISTS learning_materials (
    id INT AUTO_INCREMENT PRIMARY KEY,
    topic_id INT NOT NULL UNIQUE,
    learning_notes TEXT NOT NULL,
    simple_explanation TEXT NOT NULL,
    code_examples TEXT NOT NULL,
    video_url VARCHAR(500) NULL,
    video_title VARCHAR(200) NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_material_topic FOREIGN KEY (topic_id) REFERENCES topics(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- 7. Questions (tagged with course, topic, sub-concept, difficulty)
CREATE TABLE IF NOT EXISTS questions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    course_id INT NOT NULL,
    topic_id INT NOT NULL,
    sub_concept_id INT NOT NULL,
    difficulty ENUM('Easy', 'Medium', 'Hard') NOT NULL,
    question_text TEXT NOT NULL,
    option_a VARCHAR(500) NOT NULL,
    option_b VARCHAR(500) NOT NULL,
    option_c VARCHAR(500) NOT NULL,
    option_d VARCHAR(500) NOT NULL,
    correct_answer ENUM('A', 'B', 'C', 'D') NOT NULL,
    explanation TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_q_course FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE,
    CONSTRAINT fk_q_topic FOREIGN KEY (topic_id) REFERENCES topics(id) ON DELETE CASCADE,
    CONSTRAINT fk_q_subconcept FOREIGN KEY (sub_concept_id) REFERENCES sub_concepts(id) ON DELETE CASCADE,
    INDEX idx_q_lookup (course_id, topic_id, sub_concept_id, difficulty)
) ENGINE=InnoDB;

-- 8. Quiz Attempts (both topic quizzes and final assessments)
CREATE TABLE IF NOT EXISTS quiz_attempts (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    course_id INT NOT NULL,
    topic_id INT NULL, -- NULL when is_final_assessment = TRUE
    is_final_assessment BOOLEAN NOT NULL DEFAULT FALSE,
    attempt_number INT NOT NULL DEFAULT 1,
    total_questions INT NOT NULL,
    correct_answers INT NOT NULL,
    score_percentage DECIMAL(5,2) NOT NULL,
    recommended_difficulty ENUM('Easy', 'Medium', 'Hard') NOT NULL DEFAULT 'Medium',
    started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_attempt_student FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
    CONSTRAINT fk_attempt_course FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE,
    CONSTRAINT fk_attempt_topic FOREIGN KEY (topic_id) REFERENCES topics(id) ON DELETE SET NULL,
    INDEX idx_attempt_student_course (student_id, course_id, topic_id)
) ENGINE=InnoDB;

-- 9. Student Answers (granular per-question record)
CREATE TABLE IF NOT EXISTS student_answers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    attempt_id INT NOT NULL,
    question_id INT NOT NULL,
    sub_concept_id INT NOT NULL,
    selected_answer ENUM('A', 'B', 'C', 'D') NULL,
    is_correct BOOLEAN NOT NULL,
    CONSTRAINT fk_ans_attempt FOREIGN KEY (attempt_id) REFERENCES quiz_attempts(id) ON DELETE CASCADE,
    CONSTRAINT fk_ans_question FOREIGN KEY (question_id) REFERENCES questions(id) ON DELETE CASCADE,
    CONSTRAINT fk_ans_subconcept FOREIGN KEY (sub_concept_id) REFERENCES sub_concepts(id) ON DELETE CASCADE,
    INDEX idx_ans_attempt (attempt_id),
    INDEX idx_ans_subconcept (sub_concept_id)
) ENGINE=InnoDB;

-- 10. Sub-concept Performance (tracks latest, previous, attempts, repeated mistakes, status)
CREATE TABLE IF NOT EXISTS sub_concept_performance (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    course_id INT NOT NULL,
    topic_id INT NOT NULL,
    sub_concept_id INT NOT NULL,
    latest_score DECIMAL(5,2) NOT NULL DEFAULT 0.00,
    previous_score DECIMAL(5,2) NULL,
    average_score DECIMAL(5,2) NOT NULL DEFAULT 0.00,
    attempts_count INT NOT NULL DEFAULT 0,
    total_questions_answered INT NOT NULL DEFAULT 0,
    total_correct INT NOT NULL DEFAULT 0,
    repeated_mistakes INT NOT NULL DEFAULT 0,
    status ENUM('Strong', 'Average', 'Weak') NOT NULL DEFAULT 'Weak',
    recommended_difficulty ENUM('Easy', 'Medium', 'Hard') NOT NULL DEFAULT 'Easy',
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY uq_student_subconcept (student_id, sub_concept_id),
    CONSTRAINT fk_scp_student FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
    CONSTRAINT fk_scp_course FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE,
    CONSTRAINT fk_scp_topic FOREIGN KEY (topic_id) REFERENCES topics(id) ON DELETE CASCADE,
    CONSTRAINT fk_scp_subconcept FOREIGN KEY (sub_concept_id) REFERENCES sub_concepts(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- 11. Final Assessments Summary
CREATE TABLE IF NOT EXISTS final_assessments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    course_id INT NOT NULL,
    attempt_id INT NOT NULL,
    overall_score DECIMAL(5,2) NOT NULL,
    strong_count INT NOT NULL DEFAULT 0,
    average_count INT NOT NULL DEFAULT 0,
    weak_count INT NOT NULL DEFAULT 0,
    analysis_json JSON NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_fa_student FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
    CONSTRAINT fk_fa_course FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE,
    CONSTRAINT fk_fa_attempt FOREIGN KEY (attempt_id) REFERENCES quiz_attempts(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- 12. Personalized Roadmaps
CREATE TABLE IF NOT EXISTS roadmaps (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    course_id INT NOT NULL,
    title VARCHAR(200) NOT NULL,
    summary TEXT NOT NULL,
    total_days INT NOT NULL DEFAULT 5,
    generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY uq_student_course_roadmap (student_id, course_id),
    CONSTRAINT fk_rm_student FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
    CONSTRAINT fk_rm_course FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- 13. Roadmap Tasks (day-by-day actionable items)
CREATE TABLE IF NOT EXISTS roadmap_tasks (
    id INT AUTO_INCREMENT PRIMARY KEY,
    roadmap_id INT NOT NULL,
    day_number INT NOT NULL,
    topic_id INT NULL,
    sub_concept_id INT NULL,
    task_title VARCHAR(255) NOT NULL,
    task_description TEXT NOT NULL,
    task_type ENUM('revision', 'notes', 'examples', 'practice_easy', 'practice_medium', 'practice_hard', 'reattempt', 'reassessment') NOT NULL,
    target_difficulty ENUM('Easy', 'Medium', 'Hard') NULL,
    is_completed BOOLEAN NOT NULL DEFAULT FALSE,
    completed_at TIMESTAMP NULL,
    CONSTRAINT fk_rt_roadmap FOREIGN KEY (roadmap_id) REFERENCES roadmaps(id) ON DELETE CASCADE,
    CONSTRAINT fk_rt_topic FOREIGN KEY (topic_id) REFERENCES topics(id) ON DELETE SET NULL,
    CONSTRAINT fk_rt_subconcept FOREIGN KEY (sub_concept_id) REFERENCES sub_concepts(id) ON DELETE SET NULL,
    INDEX idx_rt_roadmap_day (roadmap_id, day_number)
) ENGINE=InnoDB;

-- 14. Chatbot Conversation History
CREATE TABLE IF NOT EXISTS chatbot_conversations (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    course_id INT NULL,
    role ENUM('user', 'assistant') NOT NULL,
    message TEXT NOT NULL,
    context_snapshot JSON NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_chat_student FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
    CONSTRAINT fk_chat_course FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE SET NULL,
    INDEX idx_chat_student_time (student_id, created_at)
) ENGINE=InnoDB;
