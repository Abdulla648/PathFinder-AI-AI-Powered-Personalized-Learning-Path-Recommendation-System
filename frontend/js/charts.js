const Charts = {
  instances: {},

  destroy(id) {
    if (this.instances[id]) {
      this.instances[id].destroy();
      delete this.instances[id];
    }
  },

  renderTopicBarChart(canvasId, topicChartData) {
    this.destroy(canvasId);
    const el = document.getElementById(canvasId);
    if (!el || typeof Chart === "undefined") return;

    this.instances[canvasId] = new Chart(el, {
      type: "bar",
      data: {
        labels: topicChartData.map((d) => d.topic),
        datasets: [
          {
            label: "Latest Score (%)",
            data: topicChartData.map((d) => d.score),
            backgroundColor: topicChartData.map((d) =>
              !d.attempted
                ? "#e2e8f0"
                : d.score >= 80
                ? "#059669"
                : d.score >= 50
                ? "#d97706"
                : "#dc2626"
            ),
            borderRadius: 6,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        scales: {
          y: { beginAtZero: true, max: 100, ticks: { callback: (v) => `${v}%` } },
        },
        plugins: { legend: { display: false } },
      },
    });
  },

  renderProgressionLineChart(canvasId, progression) {
    this.destroy(canvasId);
    const el = document.getElementById(canvasId);
    if (!el || typeof Chart === "undefined") return;

    this.instances[canvasId] = new Chart(el, {
      type: "line",
      data: {
        labels: progression.map((p) => `#${p.attempt_number} ${p.label}`),
        datasets: [
          {
            label: "Quiz Score (%)",
            data: progression.map((p) => p.score),
            borderColor: "#4f46e5",
            backgroundColor: "rgba(79, 70, 229, 0.12)",
            fill: true,
            tension: 0.3,
            pointRadius: 5,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        scales: {
          y: { beginAtZero: true, max: 100, ticks: { callback: (v) => `${v}%` } },
        },
      },
    });
  },

  renderSubConceptChart(canvasId, subConcepts) {
    this.destroy(canvasId);
    const el = document.getElementById(canvasId);
    if (!el || typeof Chart === "undefined") return;
    if (!subConcepts || subConcepts.length === 0) return;

    const topItems = subConcepts.slice(0, 12);
    this.instances[canvasId] = new Chart(el, {
      type: "bar",
      data: {
        labels: topItems.map((s) => {
          const t = (s.topic || "").toLowerCase();
          const sc = (s.sub_concept || "").toLowerCase();
          return t && (t.includes(sc) || sc.includes(t)) ? s.sub_concept : `${s.topic}: ${s.sub_concept}`;
        }),
        datasets: [
          {
            label: "Previous (%)",
            data: topItems.map((s) => (s.previous_score !== null ? s.previous_score : 0)),
            backgroundColor: "#94a3b8",
            borderRadius: 4,
          },
          {
            label: "Current (%)",
            data: topItems.map((s) => s.current_score),
            backgroundColor: "#4f46e5",
            borderRadius: 4,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        scales: {
          y: { beginAtZero: true, max: 100, ticks: { callback: (v) => `${v}%` } },
        },
        plugins: {
          legend: { display: true },
        },
      },
    });
  },
};
