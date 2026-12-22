const State = {
  student: null,
  activeCourseId: 1,
  activeCourseTitle: "Java",
  currentView: "dashboard",
  activeQuiz: null, // { mode: 'topic'|'final', topicId, topicTitle, questions }
};

function escapeHtml(str) {
  if (str === null || str === undefined) return "";
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function statusPill(status) {
  const cls =
    status === "Strong" ? "pill-strong" : status === "Average" ? "pill-average" : "pill-weak";
  return `<span class="pill ${cls}">${escapeHtml(status)}</span>`;
}

function formatConceptLabel(topic, subConcept) {
  if (!topic) return subConcept || "";
  if (!subConcept) return topic;
  const t = topic.toLowerCase();
  const sc = subConcept.toLowerCase();
  if (t.includes(sc) || sc.includes(t)) {
    return subConcept;
  }
  return `${topic}: ${subConcept}`;
}

function applyTheme(theme) {
  const valid = ["light", "dark", "aurora"].includes(theme) ? theme : "light";
  document.documentElement.setAttribute("data-theme", valid);
  localStorage.setItem("pf_theme", valid);
  document.querySelectorAll(".theme-btn").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.theme === valid);
  });
}

function setupThemeSwitcher() {
  const saved = localStorage.getItem("pf_theme") || "light";
  applyTheme(saved);
  document.querySelectorAll(".theme-btn").forEach((btn) => {
    btn.addEventListener("click", () => applyTheme(btn.dataset.theme));
  });
}

// --- Bootstrap & Auth ---
document.addEventListener("DOMContentLoaded", async () => {
  setupThemeSwitcher();
  setupAuthHandlers();
  setupShellHandlers();
  setupChatbotHandlers();

  if (Api.getToken()) {
    try {
      State.student = await Api.me();
      enterApp();
    } catch {
      Api.clearToken();
      showAuth();
    }
  } else {
    showAuth();
  }
});

function showAuth() {
  document.getElementById("auth-view").classList.remove("hidden");
  document.getElementById("app-shell").classList.add("hidden");
  document.getElementById("chatbot-root").classList.add("hidden");
}

function syncStudentProfileUI(student) {
  if (!student) return;
  document.getElementById("sidebar-name").textContent = student.name;
  document.getElementById("sidebar-dept").textContent = student.department;
  document.getElementById("sidebar-avatar").textContent = student.name.charAt(0).toUpperCase();
  document.getElementById("topbar-year-badge").textContent = `Year ${student.engineering_year}`;
}

async function enterApp() {
  document.getElementById("auth-view").classList.add("hidden");
  document.getElementById("app-shell").classList.remove("hidden");
  document.getElementById("chatbot-root").classList.remove("hidden");

  syncStudentProfileUI(State.student);

  try {
    const health = await Api.getHealth();
    const swaggerLink = document.getElementById("nav-swagger-docs");
    if (swaggerLink) {
      swaggerLink.classList.toggle("hidden", !health.show_api_docs_nav);
    }
  } catch {
    // Keep Swagger nav hidden by default
  }

  await loadChatHistory();
  navigateTo("dashboard");
}

function setupAuthHandlers() {
  const tabs = document.querySelectorAll(".auth-tab");
  const loginForm = document.getElementById("login-form");
  const regForm = document.getElementById("register-form");
  const errBox = document.getElementById("auth-error");

  tabs.forEach((tab) => {
    tab.addEventListener("click", () => {
      tabs.forEach((t) => t.classList.remove("active"));
      tab.classList.add("active");
      errBox.classList.add("hidden");
      if (tab.dataset.tab === "login") {
        loginForm.classList.remove("hidden");
        regForm.classList.add("hidden");
      } else {
        loginForm.classList.add("hidden");
        regForm.classList.remove("hidden");
      }
    });
  });

  loginForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    errBox.classList.add("hidden");
    try {
      const res = await Api.login({
        email: document.getElementById("login-email").value.trim(),
        password: document.getElementById("login-password").value,
      });
      Api.setToken(res.access_token);
      State.student = res.student;
      enterApp();
    } catch (err) {
      errBox.textContent = err.message;
      errBox.classList.remove("hidden");
    }
  });

  regForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    errBox.classList.add("hidden");
    try {
      const res = await Api.register({
        name: document.getElementById("reg-name").value.trim(),
        email: document.getElementById("reg-email").value.trim(),
        password: document.getElementById("reg-password").value,
        college_name: document.getElementById("reg-college").value.trim(),
        department: document.getElementById("reg-dept").value,
        engineering_year: parseInt(document.getElementById("reg-year").value, 10),
      });
      Api.setToken(res.access_token);
      State.student = res.student;
      enterApp();
    } catch (err) {
      errBox.textContent = err.message;
      errBox.classList.remove("hidden");
    }
  });
}

function setupShellHandlers() {
  const sidebar = document.getElementById("sidebar");
  document.getElementById("open-sidebar-btn").addEventListener("click", () => sidebar.classList.add("open"));
  document.getElementById("close-sidebar-btn").addEventListener("click", () => sidebar.classList.remove("open"));

  document.querySelectorAll(".nav-item[data-view]").forEach((btn) => {
    btn.addEventListener("click", () => {
      sidebar.classList.remove("open");
      navigateTo(btn.dataset.view);
    });
  });

  document.getElementById("logout-btn").addEventListener("click", () => {
    Api.clearToken();
    State.student = null;
    showAuth();
  });
}

function navigateTo(view, param = null) {
  State.currentView = view;
  document.querySelectorAll(".nav-item[data-view]").forEach((el) => {
    el.classList.toggle("active", el.dataset.view === view);
  });

  const titles = {
    dashboard: "Student Dashboard",
    courses: "Course Catalog (14 Engineering Courses)",
    "java-topics": "Java Course & Topics",
    "topic-detail": "Topic Learning Material",
    quiz: "Assessment",
    roadmap: "Personalized Day-by-Day Roadmap",
    progress: "Progress Tracking & ML Insights",
  };
  document.getElementById("page-title").textContent = titles[view] || "PathFinder AI";

  if (view === "dashboard") renderDashboard();
  else if (view === "courses") renderCourses();
  else if (view === "java-topics") renderJavaTopics();
  else if (view === "topic-detail" && param) renderTopicDetail(param);
  else if (view === "roadmap") renderRoadmap();
  else if (view === "progress") renderProgress();
}

// --- 1. Dashboard View ---
async function renderDashboard() {
  const main = document.getElementById("main-content");
  main.innerHTML = `<div class="card">Loading dashboard...</div>`;

  try {
    const data = await Api.getDashboard(State.activeCourseId);
    State.activeCourseId = data.active_course_id;
    State.activeCourseTitle = data.active_course_title || State.activeCourseTitle;
    State.student = { ...State.student, ...data.student };
    syncStudentProfileUI(State.student);

    main.innerHTML = `
      <div class="welcome-banner">
        <div>
          <h2>Welcome back, ${escapeHtml(data.student.name)}!</h2>
          <p>${escapeHtml(data.student.department)} &bull; Year ${data.student.engineering_year} &bull; ${escapeHtml(data.student.college_name)}</p>
        </div>
        <button class="btn btn-outline" onclick="navigateTo('java-topics')">Continue ${escapeHtml(State.activeCourseTitle)} Learning &rarr;</button>
      </div>

      <div class="grid grid-3" style="margin-bottom: 20px;">
        <div class="card">
          <div class="stat-label" title="${escapeHtml(data.progress_formula || 'Completed topic quizzes / Total topics × 100%')}">
            Overall ${escapeHtml(State.activeCourseTitle)} Progress &#9432;
          </div>
          <div class="stat-value">${data.overall_progress}%</div>
          <div class="progress-track"><div class="progress-fill" style="width:${data.overall_progress}%"></div></div>
          <div style="font-size:0.78rem;color:var(--text-muted)">
            Formula: ${escapeHtml(data.progress_formula || 'Completed topics / Total topics')}
          </div>
        </div>
        <div class="card">
          <div class="stat-label">${escapeHtml(State.activeCourseTitle)} Topic Quizzes</div>
          <div class="stat-value">${data.completed_quizzes_count} / ${data.completed_quizzes_count + data.pending_quizzes_count}</div>
          <div style="font-size:0.8rem;color:var(--text-muted)">${data.pending_quizzes_count} pending &bull; ${data.total_attempts} attempts</div>
        </div>
        <div class="card">
          <div class="stat-label" style="margin-bottom:6px">Switch Course Status (All 14 Courses)</div>
          <select id="dash-course-select" onchange="switchDashboardCourse(this.value)" style="width:100%;padding:8px 10px;border:1px solid var(--border);border-radius:8px;font-family:inherit;font-size:0.86rem;margin-bottom:8px">
            ${(data.all_courses || [])
              .map(
                (c) => `<option value="${c.id}" ${c.id === data.active_course_id ? "selected" : ""}>${escapeHtml(c.title)}</option>`
              )
              .join("")}
          </select>
          <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;font-size:0.8rem">
            <span style="color:${data.final_assessment_status.unlocked ? "var(--success)" : "var(--warning)"};font-weight:600">
              Final: ${
                data.final_assessment_status.unlocked
                  ? "Unlocked"
                  : `Locked (${data.final_assessment_status.completed_topics}/${data.final_assessment_status.total_topics})`
              }
            </span>
            <button class="btn btn-primary btn-sm" onclick="navigateTo('java-topics')">Open</button>
          </div>
        </div>
      </div>

      <div class="grid grid-2" style="margin-bottom: 20px;">
        <div class="card">
          <div class="card-header">
            <span class="card-title">Next Study Actions (${data.roadmap_completion}% roadmap done)</span>
            <button class="btn btn-outline btn-sm" onclick="navigateTo('roadmap')">Open Daily Roadmap</button>
          </div>
          ${
            data.roadmap_preview.length
              ? data.roadmap_preview
                  .map(
                    (t) => `
                  <div class="roadmap-task ${t.is_completed ? "done" : ""}">
                    <span class="pill pill-indigo">Day ${t.day_number}</span>
                    <div>
                      <div class="task-title" style="font-weight:600;font-size:0.88rem">${escapeHtml(t.task_title)}</div>
                    </div>
                  </div>`
                  )
                  .join("")
              : `<p style="color:var(--text-muted)">Take your first Java quiz to generate your personalized daily roadmap.</p>`
          }
        </div>

        <div class="card">
          <div class="card-header">
            <span class="card-title">Concept Focus Summary</span>
            <button class="btn btn-outline btn-sm" onclick="navigateTo('progress')">View Full Analytics</button>
          </div>
          <h4 style="font-size:0.85rem;color:var(--success);margin-bottom:6px">Strong Concepts (${data.strong_concepts.length})</h4>
          <div style="display:flex;flex-wrap:wrap;gap:6px;margin-bottom:14px">
            ${
              data.strong_concepts.length
                ? data.strong_concepts
                    .map((c) => `<span class="pill pill-strong">${escapeHtml(c.topic)}: ${escapeHtml(c.sub_concept)} (${c.score}%)</span>`)
                    .join("")
                : `<span style="font-size:0.84rem;color:var(--text-muted)">No strong sub-concepts yet.</span>`
            }
          </div>
          <h4 style="font-size:0.85rem;color:var(--danger);margin-bottom:6px">Weak Concepts — Priority Focus (${data.weak_concepts.length})</h4>
          <div style="display:flex;flex-wrap:wrap;gap:6px;margin-bottom:14px">
            ${
              data.weak_concepts.length
                ? data.weak_concepts
                    .map((c) => `<span class="pill pill-weak">${escapeHtml(c.topic)}: ${escapeHtml(c.sub_concept)} (${c.score}%)</span>`)
                    .join("")
                : `<span style="font-size:0.84rem;color:var(--text-muted)">No weak sub-concepts detected.</span>`
            }
          </div>
          <h4 style="font-size:0.85rem;color:var(--text-muted);margin-bottom:6px">Active Courses</h4>
          <div style="display:flex;flex-wrap:wrap;gap:8px;align-items:center">
            ${data.enrolled_courses
              .map((c) => `<span class="pill pill-indigo">${escapeHtml(c.title)} &bull; ${escapeHtml(c.content_tier || "Core Topics")}</span>`)
              .join("")}
            <button class="btn btn-outline btn-sm" onclick="navigateTo('courses')">Browse All 14 Courses</button>
          </div>
        </div>
      </div>
    `;
  } catch (err) {
    main.innerHTML = `<div class="alert alert-error">${escapeHtml(err.message)}</div>`;
  }
}

// --- 2. All 14 Courses View ---
async function renderCourses() {
  const main = document.getElementById("main-content");
  main.innerHTML = `<div class="card">Loading courses...</div>`;
  try {
    const courses = await Api.getCourses();
    main.innerHTML = `
      <div class="alert alert-info">
        Students from <strong>any engineering department or year</strong> can study any of the <strong>14 courses</strong> below.
        Every course includes topics, notes, code examples, English video lessons, sub-concept quizzes, and a Final Assessment.
      </div>
      <div class="grid grid-3">
        ${courses
          .map(
            (c) => `
          <div class="card" style="display:flex;flex-direction:column;justify-content:space-between;gap:12px">
            <div>
              <div class="card-header" style="margin-bottom:8px">
                <span class="pill ${c.content_tier === "Full Course" ? "pill-strong" : "pill-indigo"}">${escapeHtml(c.content_tier || "Core Topics")} (${c.topic_count || 5} Topics)</span>
                <span style="font-size:0.78rem;color:var(--text-muted)">${escapeHtml(c.category)}</span>
              </div>
              <h3 style="font-size:1.05rem;margin-bottom:6px">${escapeHtml(c.title)}</h3>
              <p style="font-size:0.86rem;color:var(--text-muted)">${escapeHtml(c.description)}</p>
            </div>
            <div>
              <div class="progress-track"><div class="progress-fill" style="width:${c.completion_percentage}%"></div></div>
              <div style="display:flex;justify-content:space-between;align-items:center;margin-top:8px">
                <span style="font-size:0.8rem;color:var(--text-muted)">${c.completion_percentage}% complete</span>
                <button class="btn btn-primary btn-sm" onclick="openCourse(${c.id}, '${escapeHtml(c.slug)}', '${escapeHtml(c.title)}')">Open Course</button>
              </div>
            </div>
          </div>`
          )
          .join("")}
      </div>
    `;
  } catch (err) {
    main.innerHTML = `<div class="alert alert-error">${escapeHtml(err.message)}</div>`;
  }
}

async function openCourse(courseId, slug, title) {
  await Api.enrollCourse(courseId);
  State.activeCourseId = courseId;
  State.activeCourseTitle = title || "Course";
  navigateTo("java-topics");
}

// --- 3. Course Topics & Final Assessment View ---
async function renderJavaTopics() {
  const main = document.getElementById("main-content");
  const courseTitle = State.activeCourseTitle || "Java";
  document.getElementById("page-title").textContent = `${courseTitle} Learning Path`;
  main.innerHTML = `<div class="card">Loading ${escapeHtml(courseTitle)} curriculum...</div>`;

  try {
    const [topics, finalStatus] = await Promise.all([
      Api.getCourseTopics(State.activeCourseId),
      Api.getFinalAssessmentStatus(State.activeCourseId),
    ]);

    main.innerHTML = `
      <div class="card" style="margin-bottom:20px;border-left:4px solid var(--primary)">
        <div class="card-header" style="margin-bottom:8px">
          <div>
            <h3 style="font-size:1.1rem">Complete ${escapeHtml(courseTitle)} Final Assessment</h3>
            <p style="font-size:0.86rem;color:var(--text-muted)">
              Covers ALL ${topics.length} ${escapeHtml(courseTitle)} topics and sub-concepts with full sub-concept-wise diagnostic analysis.
            </p>
          </div>
          <button class="btn ${finalStatus.unlocked ? "btn-primary" : "btn-outline"}"
            ${finalStatus.unlocked ? "" : "disabled"}
            onclick="startFinalAssessment()">
            ${finalStatus.unlocked ? "Start Final Assessment" : `Locked (${finalStatus.completed_topics}/${finalStatus.total_topics} Topics)`}
          </button>
        </div>
        ${
          !finalStatus.unlocked
            ? `<div style="font-size:0.82rem;color:var(--text-muted)">Remaining topics: ${escapeHtml(finalStatus.missing_topics.join(", "))}</div>`
            : `<div style="font-size:0.84rem;color:var(--success)">Unlocked! ${
                finalStatus.latest_final_score !== null ? `Latest Final Score: ${finalStatus.latest_final_score}%` : "Ready for your first attempt."
              }</div>`
        }
      </div>

      <div class="grid grid-2">
        ${topics
          .map(
            (t) => `
          <div class="card">
            <div class="card-header" style="margin-bottom:8px">
              <span class="pill pill-indigo">Topic ${t.topic_order}</span>
              ${
                t.quiz_completed
                  ? `<span class="pill pill-strong">Completed &bull; ${t.latest_score}%</span>`
                  : `<span class="pill pill-muted">Quiz Pending</span>`
              }
            </div>
            <h3 style="font-size:1.05rem;margin-bottom:6px">${escapeHtml(t.title)}</h3>
            <p style="font-size:0.86rem;color:var(--text-muted);margin-bottom:10px">${escapeHtml(t.summary)}</p>
            <div style="display:flex;flex-wrap:wrap;gap:6px;margin-bottom:14px">
              ${t.sub_concepts.map((sc) => `<span class="pill pill-muted">${escapeHtml(sc.name)}</span>`).join("")}
            </div>
            <div style="display:flex;gap:8px;flex-wrap:wrap">
              <button class="btn btn-outline btn-sm" onclick="navigateTo('topic-detail', ${t.id})">Study Notes &amp; Examples</button>
              <button class="btn btn-primary btn-sm" onclick="startTopicQuiz(${t.id}, '${escapeHtml(t.title)}')">
                ${t.quiz_completed ? "Retake Quiz" : "Start Quiz"}
              </button>
            </div>
          </div>`
          )
          .join("")}
      </div>
    `;
  } catch (err) {
    main.innerHTML = `<div class="alert alert-error">${escapeHtml(err.message)}</div>`;
  }
}

// --- 4. Topic Detail (Notes, Explanations, Code, Optional Video, Start Quiz) ---
async function renderTopicDetail(topicId) {
  const main = document.getElementById("main-content");
  main.innerHTML = `<div class="card">Loading topic material...</div>`;

  try {
    const t = await Api.getTopicDetail(topicId);
    const mat = t.learning_material;

    main.innerHTML = `
      <div style="margin-bottom:14px">
        <button class="btn btn-outline btn-sm" onclick="navigateTo('java-topics')">&larr; Back to ${escapeHtml(State.activeCourseTitle)} Topics</button>
      </div>

      <div class="card" style="margin-bottom:18px">
        <div class="card-header">
          <div>
            <span class="pill pill-indigo">Topic ${t.topic_order}</span>
            <h2 style="margin-top:6px">${escapeHtml(t.title)}</h2>
          </div>
          <button class="btn btn-primary" onclick="startTopicQuiz(${t.id}, '${escapeHtml(t.title)}')">
            Skip Video &amp; Start Quiz &rarr;
          </button>
        </div>
        <p style="color:var(--text-muted)">${escapeHtml(t.summary)}</p>
      </div>

      <div class="grid grid-2" style="margin-bottom:18px">
        <div class="card">
          <h3 class="card-title" style="margin-bottom:10px">Learning Notes</h3>
          <p style="font-size:0.92rem">${escapeHtml(mat ? mat.learning_notes : "")}</p>
        </div>
        <div class="card">
          <h3 class="card-title" style="margin-bottom:10px">Simple Explanation</h3>
          <p style="font-size:0.92rem">${escapeHtml(mat ? mat.simple_explanation : "")}</p>
        </div>
      </div>

      <div class="card" style="margin-bottom:18px">
        <h3 class="card-title" style="margin-bottom:8px">${escapeHtml(State.activeCourseTitle)} Code Examples</h3>
        <pre class="code-block"><code>${escapeHtml(mat ? mat.code_examples : "")}</code></pre>
      </div>

      ${
        mat && mat.video_url
          ? `<div class="card">
               <div class="card-header">
                 <div>
                   <span class="card-title">${escapeHtml(mat.video_title || "English Video Lesson")}</span>
                   <div style="font-size:0.8rem;color:var(--text-muted);margin-top:2px">Starts directly at this topic's exact timestamp segment (English)</div>
                 </div>
                 <button class="btn btn-outline btn-sm" onclick="document.getElementById('video-box').classList.toggle('hidden')">Toggle Video</button>
               </div>
               <div id="video-box">
                 <iframe width="100%" height="360" src="${escapeHtml(mat.video_url)}" frameborder="0" allowfullscreen style="border-radius:10px"></iframe>
               </div>
             </div>`
          : ""
      }
    `;
  } catch (err) {
    main.innerHTML = `<div class="alert alert-error">${escapeHtml(err.message)}</div>`;
  }
}

// --- 5. Quiz & Final Assessment Runner ---
async function startTopicQuiz(topicId, topicTitle) {
  const main = document.getElementById("main-content");
  document.getElementById("page-title").textContent = `${topicTitle} — Topic Quiz`;
  main.innerHTML = `<div class="card">Loading adaptive questions...</div>`;

  try {
    const questions = await Api.getTopicQuestions(topicId);
    State.activeQuiz = { mode: "topic", topicId, topicTitle, questions };
    renderQuizForm();
  } catch (err) {
    main.innerHTML = `<div class="alert alert-error">${escapeHtml(err.message)}</div>`;
  }
}

async function startFinalAssessment() {
  const main = document.getElementById("main-content");
  document.getElementById("page-title").textContent = "Complete Java Final Assessment";
  main.innerHTML = `<div class="card">Preparing comprehensive Java Final Assessment...</div>`;

  try {
    const questions = await Api.getFinalAssessmentQuestions(State.activeCourseId);
    State.activeQuiz = {
      mode: "final",
      topicId: null,
      topicTitle: "Complete Java Final Assessment",
      questions,
    };
    renderQuizForm();
  } catch (err) {
    main.innerHTML = `<div class="alert alert-error">${escapeHtml(err.message)}</div>`;
  }
}

function renderQuizForm() {
  const main = document.getElementById("main-content");
  const { topicTitle, questions } = State.activeQuiz;

  main.innerHTML = `
    <div class="card" style="margin-bottom:18px">
      <div class="card-header" style="margin-bottom:4px">
        <h3>${escapeHtml(topicTitle)}</h3>
        <span class="pill pill-indigo">${questions.length} Questions</span>
      </div>
      <p style="font-size:0.86rem;color:var(--text-muted)">
        Each question is tagged by topic, sub-concept, and difficulty (Easy / Medium / Hard) for personalized analysis.
      </p>
    </div>

    <form id="quiz-submit-form">
      ${questions
        .map(
          (q, idx) => `
        <div class="quiz-question-card">
          <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:8px">
            <strong>Question ${idx + 1}</strong>
            <div style="display:flex;gap:6px">
              <span class="pill pill-muted">${escapeHtml(q.topic_title || "")} &bull; ${escapeHtml(q.sub_concept_name || "")}</span>
              <span class="pill ${q.difficulty === "Hard" ? "pill-weak" : q.difficulty === "Medium" ? "pill-average" : "pill-strong"}">${q.difficulty}</span>
            </div>
          </div>
          <p style="font-weight:600;margin-bottom:10px">${escapeHtml(q.question_text)}</p>
          ${["A", "B", "C", "D"]
            .map(
              (opt) => `
            <label class="quiz-option">
              <input type="radio" name="q_${q.id}" value="${opt}" />
              <span><strong>${opt})</strong> ${escapeHtml(q["option_" + opt.toLowerCase()])}</span>
            </label>`
            )
            .join("")}
        </div>`
        )
        .join("")}

      <div style="display:flex;gap:12px;justify-content:flex-end">
        <button type="button" class="btn btn-outline" onclick="navigateTo('java-topics')">Cancel</button>
        <button type="submit" class="btn btn-primary">Submit &amp; Analyze Performance</button>
      </div>
    </form>
  `;

  document.getElementById("quiz-submit-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const answers = questions.map((q) => {
      const checked = document.querySelector(`input[name="q_${q.id}"]:checked`);
      return { question_id: q.id, selected_answer: checked ? checked.value : null };
    });

    main.innerHTML = `<div class="card">Analyzing sub-concept performance and updating your roadmap...</div>`;
    try {
      const result =
        State.activeQuiz.mode === "final"
          ? await Api.submitFinalAssessment(State.activeCourseId, answers)
          : await Api.submitTopicQuiz(State.activeQuiz.topicId, answers);
      renderQuizResult(result);
    } catch (err) {
      main.innerHTML = `<div class="alert alert-error">${escapeHtml(err.message)}</div>`;
    }
  });
}

function renderQuizResult(res) {
  const main = document.getElementById("main-content");
  main.innerHTML = `
    <div class="welcome-banner">
      <div>
        <h2>${res.is_final_assessment ? "Java Final Assessment Results" : "Quiz Analysis Complete"} (Attempt #${res.attempt_number})</h2>
        <p>Overall Score: <strong>${res.score_percentage}%</strong> (${res.correct_answers} / ${res.total_questions} correct)</p>
      </div>
      <div style="display:flex;gap:10px">
        <button class="btn btn-outline" onclick="navigateTo('roadmap')">View Updated Roadmap</button>
        <button class="btn btn-outline" onclick="navigateTo('java-topics')">Back to Topics</button>
      </div>
    </div>

    <div class="alert alert-info">
      <strong>Adaptive Difficulty Recommendation (${res.recommended_difficulty}):</strong> ${escapeHtml(res.difficulty_explanation)}
    </div>

    <div class="card" style="margin-bottom:20px">
      <div class="card-header">
        <span class="card-title">Sub-Concept-Wise Performance Analysis</span>
        <span style="font-size:0.8rem;color:var(--text-muted)">Strong &ge; 80% | Average 50–79% | Weak &lt; 50%</span>
      </div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Topic / Sub-Concept</th>
              <th>Score</th>
              <th>Status</th>
              <th>Change</th>
              <th>Next Difficulty</th>
              <th>Recommendation</th>
            </tr>
          </thead>
          <tbody>
            ${res.sub_concept_analysis
              .map((sc) => {
                const delta =
                  sc.improvement_delta === null
                    ? "First attempt"
                    : sc.improvement_delta > 0
                    ? `<span style="color:var(--success)">+${sc.improvement_delta}%</span>`
                    : sc.improvement_delta < 0
                    ? `<span style="color:var(--danger)">${sc.improvement_delta}%</span>`
                    : "0%";
                return `
                  <tr>
                    <td><strong>${escapeHtml(sc.topic_title)}</strong> &mdash; ${escapeHtml(sc.sub_concept_name)}</td>
                    <td>${sc.score}% (${sc.correct_answers}/${sc.total_questions})</td>
                    <td>${statusPill(sc.status)}</td>
                    <td>${delta}</td>
                    <td><span class="pill pill-indigo">${sc.recommended_difficulty}</span></td>
                    <td>${escapeHtml(sc.recommendation)}</td>
                  </tr>`;
              })
              .join("")}
          </tbody>
        </table>
      </div>
    </div>

    ${
      res.topic_breakdown && res.topic_breakdown.length > 1
        ? `<div class="card" style="margin-bottom:20px">
             <div class="card-header"><span class="card-title">Topic-Wise Breakdown</span></div>
             <div class="table-wrap">
               <table>
                 <thead><tr><th>Topic</th><th>Correct</th><th>Score</th><th>Status</th></tr></thead>
                 <tbody>
                   ${res.topic_breakdown
                     .map(
                       (tb) => `
                     <tr>
                       <td>${escapeHtml(tb.topic_title)}</td>
                       <td>${tb.correct_answers} / ${tb.total_questions}</td>
                       <td>${tb.score}%</td>
                       <td>${statusPill(tb.status)}</td>
                     </tr>`
                     )
                     .join("")}
                 </tbody>
               </table>
             </div>
           </div>`
        : ""
    }

    <div class="card">
      <div class="card-header"><span class="card-title">Question-by-Question Review</span></div>
      ${res.question_feedback
        .map(
          (q, idx) => `
        <div style="padding:12px;border-bottom:1px solid var(--border)">
          <div style="display:flex;justify-content:space-between;gap:8px;margin-bottom:4px">
            <strong>Q${idx + 1}: ${escapeHtml(q.question_text)}</strong>
            <span class="pill ${q.is_correct ? "pill-strong" : "pill-weak"}">${q.is_correct ? "Correct" : "Incorrect"}</span>
          </div>
          <div style="font-size:0.84rem;color:var(--text-muted)">
            Your answer: <strong>${q.selected_answer || "None"}</strong> | Correct: <strong>${q.correct_answer}</strong> | ${escapeHtml(q.sub_concept_name)} (${q.difficulty})
          </div>
          <div style="font-size:0.84rem;margin-top:4px">${escapeHtml(q.explanation)}</div>
        </div>`
        )
        .join("")}
    </div>
  `;
}

// --- 6. Personalized Day-by-Day Roadmap View ---
async function renderRoadmap() {
  const main = document.getElementById("main-content");
  main.innerHTML = `<div class="card">Loading personalized roadmap...</div>`;

  try {
    const rm = await Api.getRoadmap(State.activeCourseId);
    const byDay = {};
    rm.tasks.forEach((t) => {
      byDay[t.day_number] = byDay[t.day_number] || [];
      byDay[t.day_number].push(t);
    });

    main.innerHTML = `
      <div class="card" style="margin-bottom:20px">
        <div class="card-header">
          <div>
            <h3>${escapeHtml(rm.title)}</h3>
            <p style="font-size:0.88rem;color:var(--text-muted)">${escapeHtml(rm.summary)}</p>
          </div>
          <button class="btn btn-outline btn-sm" onclick="regenerateRoadmap()">Regenerate Plan</button>
        </div>
        <div class="progress-track"><div class="progress-fill" style="width:${rm.completion_percentage}%"></div></div>
        <div style="font-size:0.82rem;color:var(--text-muted)">${rm.completion_percentage}% of roadmap tasks completed</div>
      </div>

      <div class="card">
        ${Object.keys(byDay)
          .sort((a, b) => Number(a) - Number(b))
          .map(
            (day) => `
          <div class="roadmap-day">
            <h4 style="color:var(--primary);margin-bottom:8px">Day ${day}</h4>
            ${byDay[day]
              .map(
                (t) => `
              <div class="roadmap-task ${t.is_completed ? "done" : ""}">
                <input type="checkbox" ${t.is_completed ? "checked" : ""} onchange="toggleTask(${t.id}, this.checked)" style="margin-top:4px;cursor:pointer" />
                <div style="flex:1">
                  <div class="task-title" style="font-weight:700;font-size:0.92rem">${escapeHtml(t.task_title)}</div>
                  <div style="font-size:0.84rem;color:var(--text-muted)">${escapeHtml(t.task_description)}</div>
                </div>
                <div style="display:flex;gap:6px;align-items:center;flex-wrap:wrap">
                  ${t.target_difficulty ? `<span class="pill pill-indigo">${t.target_difficulty}</span>` : ""}
                  ${
                    t.topic_id
                      ? `<button type="button" class="btn btn-outline btn-sm" onclick="${
                          t.task_type === "reattempt"
                            ? `startTopicQuiz(${t.topic_id}, '${escapeHtml(t.topic_title || "Topic")}')`
                            : `navigateTo('topic-detail', ${t.topic_id})`
                        }">${t.task_type === "reattempt" ? "Take Quiz" : "Study Notes"}</button>`
                      : ""
                  }
                </div>
              </div>`
              )
              .join("")}
          </div>`
          )
          .join("")}
      </div>
    `;
  } catch (err) {
    main.innerHTML = `<div class="alert alert-error">${escapeHtml(err.message)}</div>`;
  }
}

async function toggleTask(taskId, isCompleted) {
  await Api.toggleRoadmapTask(taskId, isCompleted);
  renderRoadmap();
}

async function regenerateRoadmap() {
  await Api.regenerateRoadmap(State.activeCourseId);
  renderRoadmap();
}

// --- 7. Progress Tracking & Scikit-learn ML Insights ---
async function renderProgress() {
  const main = document.getElementById("main-content");
  Charts.destroy("prog-line-chart");
  Charts.destroy("prog-sc-chart");
  main.innerHTML = `<div class="card">Loading ${escapeHtml(State.activeCourseTitle)} progress analytics and ML insights...</div>`;

  try {
    const [prog, ml] = await Promise.all([
      Api.getProgress(State.activeCourseId),
      Api.getMlInsights(State.activeCourseId),
    ]);

    main.innerHTML = `
      <div class="grid grid-3" style="margin-bottom:20px">
        <div class="card">
          <div class="stat-label">Course Completion</div>
          <div class="stat-value">${prog.course_completion_percentage}%</div>
          <div class="progress-track"><div class="progress-fill" style="width:${prog.course_completion_percentage}%"></div></div>
        </div>
        <div class="card">
          <div class="stat-label">Roadmap Completion</div>
          <div class="stat-value">${prog.roadmap_completion.percentage}%</div>
          <div style="font-size:0.8rem;color:var(--text-muted)">${prog.roadmap_completion.completed_tasks} / ${prog.roadmap_completion.total_tasks} tasks</div>
        </div>
        <div class="card">
          <div class="stat-label">Scikit-learn ML Readiness</div>
          <div class="stat-value" style="color:var(--primary)">${ml.overall_readiness_score}%</div>
          <div style="font-size:0.8rem;color:var(--text-muted)">Tier: <strong>${escapeHtml(ml.predicted_tier)}</strong></div>
        </div>
      </div>

      <div class="grid grid-2" style="margin-bottom:20px">
        <div class="card">
          <div class="card-header"><span class="card-title">Score &amp; Difficulty Progression</span></div>
          <div style="height:250px"><canvas id="prog-line-chart"></canvas></div>
        </div>
        <div class="card">
          <div class="card-header"><span class="card-title">Sub-Concept Previous vs Current</span></div>
          <div style="height:250px"><canvas id="prog-sc-chart"></canvas></div>
        </div>
      </div>

      <div class="card" style="margin-bottom:20px">
        <div class="card-header">
          <span class="card-title">Scikit-learn ML Mastery Insights (Trained Model)</span>
          <span class="pill pill-indigo">${escapeHtml(ml.model_metadata.model_type)} &bull; Test Acc: ${(ml.model_metadata.test_accuracy * 100).toFixed(1)}%</span>
        </div>
        <p style="font-size:0.86rem;color:var(--text-muted);margin-bottom:12px">${escapeHtml(ml.note)}</p>
        ${
          ml.sub_concept_predictions.length
            ? `<div class="table-wrap">
                 <table>
                   <thead><tr><th>Topic: Sub-Concept</th><th>Rule-Based Status</th><th>ML Predicted Tier</th><th>Reason Signals</th><th>ML Confidence</th><th>Readiness Index</th></tr></thead>
                   <tbody>
                     ${ml.sub_concept_predictions
                       .map(
                         (p) => `
                       <tr>
                         <td><strong>${escapeHtml(formatConceptLabel(p.topic, p.sub_concept))}</strong></td>
                         <td>${statusPill(p.rule_based_status)}</td>
                         <td><span class="pill pill-indigo">${escapeHtml(p.ml_predicted_tier)}</span></td>
                         <td>
                           <div style="display:flex;gap:4px;flex-wrap:wrap">
                             ${(p.reason_tags || []).map((tag) => `<span class="pill pill-muted">${escapeHtml(tag)}</span>`).join("")}
                           </div>
                         </td>
                         <td>${p.ml_confidence}%${p.confidence_calibrated ? ` <span style="font-size:0.74rem;color:var(--text-muted)" title="Capped due to low attempt count">(capped)</span>` : ""}</td>
                         <td>${p.readiness_index}%</td>
                       </tr>`
                       )
                       .join("")}
                   </tbody>
                 </table>
               </div>`
            : `<p style="font-size:0.86rem;color:var(--text-muted)">Complete a topic quiz to see per-sub-concept ML predictions.</p>`
        }
      </div>

      <div class="card">
        <div class="card-header"><span class="card-title">Quiz Attempt History</span></div>
        <div class="table-wrap">
          <table>
            <thead><tr><th>Quiz</th><th>Attempt #</th><th>Score</th><th>Correct</th><th>Recommended Next Difficulty</th></tr></thead>
            <tbody>
              ${
                prog.attempt_history.length
                  ? prog.attempt_history
                      .map(
                        (a) => `
                      <tr>
                        <td><strong>${escapeHtml(a.title)}</strong></td>
                        <td>#${a.attempt_number}</td>
                        <td>${a.score_percentage}%</td>
                        <td>${a.correct_answers} / ${a.total_questions}</td>
                        <td><span class="pill pill-indigo">${a.recommended_difficulty}</span></td>
                      </tr>`
                      )
                      .join("")
                  : `<tr><td colspan="5" style="color:var(--text-muted)">No quiz attempts recorded yet.</td></tr>`
              }
            </tbody>
          </table>
        </div>
      </div>
    `;

    Charts.renderProgressionLineChart("prog-line-chart", prog.difficulty_progression);
    Charts.renderSubConceptChart("prog-sc-chart", prog.sub_concept_progress);
  } catch (err) {
    main.innerHTML = `<div class="alert alert-error">${escapeHtml(err.message)}</div>`;
  }
}

// --- 8. Floating AI Chatbot ---
function setupChatbotHandlers() {
  const panel = document.getElementById("chatbot-panel");
  document.getElementById("chatbot-toggle").addEventListener("click", () => panel.classList.toggle("hidden"));
  document.getElementById("chatbot-close").addEventListener("click", () => panel.classList.add("hidden"));

  document.getElementById("chatbot-form").addEventListener("submit", (e) => {
    e.preventDefault();
    const input = document.getElementById("chatbot-input");
    const msg = input.value.trim();
    if (!msg) return;
    input.value = "";
    sendChatMessage(msg);
  });
}

async function loadChatHistory() {
  const box = document.getElementById("chatbot-messages");
  try {
    const history = await Api.getChatHistory();
    box.innerHTML = "";
    if (history.length === 0) {
      appendChatBubble("assistant", "Hi! Ask me in English or Tamil about any of the 14 courses, assessments (e.g. 'Java assessment', 'SQL'), your weak concepts, or your roadmap.");
    } else {
      history.forEach((m) => appendChatBubble(m.role, m.message));
    }
  } catch {
    box.innerHTML = "";
  }
}

function appendChatBubble(role, text, action = null) {
  const box = document.getElementById("chatbot-messages");
  const div = document.createElement("div");
  div.className = `chat-bubble ${role}`;

  const textNode = document.createElement("div");
  textNode.textContent = text;
  div.appendChild(textNode);

  if (role === "assistant" && action && action.label) {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "chat-action-btn";
    btn.textContent = action.label;
    btn.addEventListener("click", () => handleChatbotAction(action));
    div.appendChild(btn);
  }

  box.appendChild(div);
  box.scrollTop = box.scrollHeight;
}

async function switchDashboardCourse(courseId) {
  const id = parseInt(courseId, 10);
  if (!id) return;
  await Api.enrollCourse(id);
  State.activeCourseId = id;
  renderDashboard();
}

async function handleChatbotAction(action) {
  if (!action || !action.type) return;
  if (action.course_id) {
    State.activeCourseId = action.course_id;
  }
  if (action.course_title) {
    State.activeCourseTitle = action.course_title;
  }

  if (action.type === "start_final_assessment") {
    await startFinalAssessment();
  } else if (action.type === "start_topic_quiz" && action.topic_id) {
    await startTopicQuiz(action.topic_id, action.topic_title || "Topic");
  } else if (action.type === "open_topic_detail" && action.topic_id) {
    navigateTo("topic-detail", action.topic_id);
  } else if (action.type === "open_course_topics") {
    navigateTo("java-topics");
  } else if (action.type === "navigate" && action.view) {
    navigateTo(action.view);
  }
}

async function sendChatMessage(text) {
  appendChatBubble("user", text);
  try {
    const res = await Api.askChatbot(text, State.activeCourseId);
    appendChatBubble("assistant", res.reply, res.action);
    if (res.action && res.action.auto_navigate) {
      await handleChatbotAction(res.action);
    }
  } catch (err) {
    appendChatBubble("assistant", `Sorry, I encountered an error: ${err.message}`);
  }
}
