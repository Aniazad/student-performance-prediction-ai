document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("prediction-form");
  const placeholder = document.getElementById("placeholder-state");
  const resultContent = document.getElementById("result-content");

  const ring = document.getElementById("ring-progress");
  const radius = ring.r.baseVal.value;
  const circumference = 2 * Math.PI * radius;
  ring.style.strokeDasharray = `${circumference} ${circumference}`;
  ring.style.strokeDashoffset = circumference;

  const sliders = [
    { id: "study_hours", suffix: " hrs" },
    { id: "attendance", suffix: "%" },
    { id: "previous_score", suffix: "%" },
    { id: "assignments_completed", suffix: "%" },
    { id: "sleep_hours", suffix: " hrs" },
  ];

  function updateSliderLabels() {
    sliders.forEach(({ id, suffix }) => {
      const el = document.getElementById(id);
      document.getElementById(`${id}_val`).textContent = `${el.value}${suffix}`;
    });
  }

  sliders.forEach(({ id }) => {
    document.getElementById(id).addEventListener("input", updateSliderLabels);
  });
  updateSliderLabels();

  const presets = {
    high: { study_hours: 7.5, attendance: 94, previous_score: 88, assignments_completed: 95, sleep_hours: 7.5, extracurricular: 1 },
    average: { study_hours: 4.0, attendance: 76, previous_score: 68, assignments_completed: 72, sleep_hours: 7.0, extracurricular: 1 },
    risk: { study_hours: 1.5, attendance: 52, previous_score: 45, assignments_completed: 40, sleep_hours: 5.0, extracurricular: 0 },
  };

  document.querySelectorAll(".btn-preset").forEach((btn) => {
    btn.addEventListener("click", () => {
      const p = presets[btn.dataset.preset];
      Object.entries(p).forEach(([key, val]) => {
        document.getElementById(key).value = val;
      });
      updateSliderLabels();
      form.dispatchEvent(new Event("submit"));
    });
  });

  function setProgress(score) {
    ring.style.strokeDashoffset = circumference - (score / 100) * circumference;
    ring.style.stroke = score >= 70 ? "#16a34a" : score >= 50 ? "#d97706" : "#dc2626";
  }

  // Day 1 UI Preview (Will be replaced with Django ML API on Day 3)
  form.addEventListener("submit", (e) => {
    e.preventDefault();
    const prev = parseFloat(document.getElementById("previous_score").value);
    const att = parseFloat(document.getElementById("attendance").value);
    const study = parseFloat(document.getElementById("study_hours").value);
    const previewScore = Math.min(100, Math.max(0, Math.round(prev * 0.5 + att * 0.25 + study * 2.5)));

    placeholder.classList.add("hidden");
    resultContent.classList.remove("hidden");

    document.getElementById("predicted-score").textContent = `${previewScore}%`;
    document.getElementById("predicted-grade").textContent = previewScore >= 80 ? "A" : previewScore >= 60 ? "B" : "D";
    document.getElementById("predicted-standing").textContent = previewScore >= 70 ? "Good" : previewScore >= 50 ? "Needs Work" : "At Risk";

    const riskBadge = document.getElementById("risk-badge");
    riskBadge.className = "risk-pill";
    if (previewScore >= 70) {
      riskBadge.textContent = "Low Risk";
      riskBadge.classList.add("risk-low");
    } else if (previewScore >= 50) {
      riskBadge.textContent = "Moderate Risk";
      riskBadge.classList.add("risk-moderate");
    } else {
      riskBadge.textContent = "High Risk";
      riskBadge.classList.add("risk-high");
    }

    setProgress(previewScore);

    const list = document.getElementById("recommendations-list");
    list.innerHTML = "<li>Frontend UI verified! Connect the Python ML model on Day 2 & Day 3 for real AI predictions.</li>";
  });
});
