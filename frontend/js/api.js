const API_BASE = "";

const Api = {
  getToken() {
    return localStorage.getItem("pf_token");
  },

  setToken(token) {
    localStorage.setItem("pf_token", token);
  },

  clearToken() {
    localStorage.removeItem("pf_token");
    localStorage.removeItem("pf_student");
  },

  async request(path, options = {}) {
    const headers = { "Content-Type": "application/json", ...(options.headers || {}) };
    const token = this.getToken();
    if (token) {
      headers["Authorization"] = `Bearer ${token}`;
    }

    const res = await fetch(`${API_BASE}${path}`, { ...options, headers });
    if (res.status === 401 && !path.includes("/auth/login") && !path.includes("/auth/register")) {
      this.clearToken();
      window.location.reload();
      throw new Error("Session expired. Please sign in again.");
    }

    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      throw new Error(data.detail || `Request failed (${res.status})`);
    }
    return data;
  },

  register(payload) {
    return this.request("/api/auth/register", { method: "POST", body: JSON.stringify(payload) });
  },

  login(payload) {
    return this.request("/api/auth/login", { method: "POST", body: JSON.stringify(payload) });
  },

  me() {
    return this.request("/api/auth/me");
  },

  getHealth() {
    return this.request("/api/health");
  },

  getCourses() {
    return this.request("/api/courses");
  },

  enrollCourse(courseId) {
    return this.request(`/api/courses/${courseId}/enroll`, { method: "POST" });
  },

  getCourseTopics(courseId) {
    return this.request(`/api/courses/${courseId}/topics`);
  },

  getTopicDetail(topicId) {
    return this.request(`/api/courses/topics/${topicId}`);
  },

  getTopicQuestions(topicId, difficulty = null) {
    const q = difficulty ? `?difficulty=${encodeURIComponent(difficulty)}` : "";
    return this.request(`/api/quizzes/topics/${topicId}/questions${q}`);
  },

  submitTopicQuiz(topicId, answers) {
    return this.request(`/api/quizzes/topics/${topicId}/submit`, {
      method: "POST",
      body: JSON.stringify({ answers }),
    });
  },

  getFinalAssessmentStatus(courseId) {
    return this.request(`/api/quizzes/courses/${courseId}/final-assessment/status`);
  },

  getFinalAssessmentQuestions(courseId) {
    return this.request(`/api/quizzes/courses/${courseId}/final-assessment/questions`);
  },

  submitFinalAssessment(courseId, answers) {
    return this.request(`/api/quizzes/courses/${courseId}/final-assessment/submit`, {
      method: "POST",
      body: JSON.stringify({ answers }),
    });
  },

  getRoadmap(courseId) {
    return this.request(`/api/roadmap/courses/${courseId}`);
  },

  regenerateRoadmap(courseId) {
    return this.request(`/api/roadmap/courses/${courseId}/regenerate`, { method: "POST" });
  },

  toggleRoadmapTask(taskId, isCompleted) {
    return this.request(`/api/roadmap/tasks/${taskId}`, {
      method: "PATCH",
      body: JSON.stringify({ is_completed: isCompleted }),
    });
  },

  getDashboard(courseId = 1) {
    return this.request(`/api/analytics/dashboard?course_id=${courseId}`);
  },

  getProgress(courseId = 1) {
    return this.request(`/api/analytics/progress?course_id=${courseId}`);
  },

  getMlInsights(courseId = 1) {
    return this.request(`/api/analytics/ml-insights?course_id=${courseId}`);
  },

  getChatHistory() {
    return this.request("/api/chatbot/history");
  },

  askChatbot(message, courseId = 1) {
    return this.request("/api/chatbot/ask", {
      method: "POST",
      body: JSON.stringify({ message, course_id: courseId }),
    });
  },
};
