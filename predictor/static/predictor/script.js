document.addEventListener("DOMContentLoaded", () => {
  const sliders = [
    { id: "study_hours", suffix: " hrs" },
    { id: "attendance", suffix: "%" },
    { id: "previous_score", suffix: "%" },
    { id: "assignments_completed", suffix: "%" },
    { id: "sleep_hours", suffix: " hrs" },
  ];

  function updateSliderLabels() {
    sliders.forEach(({ id, suffix }) => {
      const input = document.getElementById(id);
      const label = document.getElementById(`${id}_val`);
      if (input && label) {
        label.textContent = `${input.value}${suffix}`;
      }
    });
  }

  sliders.forEach(({ id }) => {
    const input = document.getElementById(id);
    if (input) {
      input.addEventListener("input", updateSliderLabels);
      input.addEventListener("change", updateSliderLabels);
    }
  });
  updateSliderLabels();

  const presets = {
    high: {
      student_name: "Ananya Verma (Demo)",
      study_hours: 7.5,
      attendance: 94,
      previous_score: 88,
      assignments_completed: 95,
      sleep_hours: 7.5,
      extracurricular: "1",
    },
    average: {
      student_name: "Rohan Singh (Demo)",
      study_hours: 4.0,
      attendance: 76,
      previous_score: 68,
      assignments_completed: 72,
      sleep_hours: 7.0,
      extracurricular: "1",
    },
    risk: {
      student_name: "Kabir Mehta (Demo)",
      study_hours: 1.5,
      attendance: 52,
      previous_score: 45,
      assignments_completed: 40,
      sleep_hours: 5.0,
      extracurricular: "0",
    },
  };

  document.querySelectorAll(".btn-preset").forEach((btn) => {
    btn.addEventListener("click", () => {
      const profile = presets[btn.dataset.preset];
      if (!profile) return;
      Object.entries(profile).forEach(([key, value]) => {
        const el = document.getElementById(key);
        if (el) el.value = value;
      });
      updateSliderLabels();
    });
  });

  const form = document.getElementById("predictForm");
  const predictBtn = document.getElementById("predictBtn");
  const errorBanner = document.getElementById("errorBanner");
  const placeholder = document.getElementById("placeholder");
  const resultBox = document.getElementById("resultBox");

  const progressCircle = document.getElementById("progressCircle");
  const scoreValue = document.getElementById("scoreValue");
  const gradeBadge = document.getElementById("gradeBadge");
  const statusBadge = document.getElementById("statusBadge");
  const riskBadge = document.getElementById("riskBadge");
  const whatIfBox = document.getElementById("whatIfBox");
  const tipsList = document.getElementById("tipsList");
  const historyBody = document.getElementById("historyBody");
  const historyCount = document.getElementById("historyCount");

  const radius = parseFloat(progressCircle.getAttribute("r")) || 72;
  const circumference = 2 * Math.PI * radius;
  progressCircle.style.strokeDasharray = `${circumference} ${circumference}`;
  progressCircle.style.strokeDashoffset = circumference;

  function setProgress(score, riskColor) {
    const offset = circumference - (score / 100) * circumference;
    progressCircle.style.strokeDashoffset = offset;
    const colorMap = {
      green: "#16a34a",
      orange: "#d97706",
      red: "#dc2626",
    };
    progressCircle.style.stroke = colorMap[riskColor] || "#2563eb";
  }

  function showError(message) {
    errorBanner.textContent = message;
    errorBanner.classList.remove("hidden");
  }

  function clearError() {
    errorBanner.textContent = "";
    errorBanner.classList.add("hidden");
  }

  function renderHistoryTable(records, totalCount) {
    if (historyCount && typeof totalCount === "number") {
      historyCount.textContent = totalCount;
    }
    if (!historyBody || !Array.isArray(records)) return;

    historyBody.innerHTML = "";
    if (records.length === 0) {
      const tr = document.createElement("tr");
      const td = document.createElement("td");
      td.colSpan = 8;
      td.className = "empty-row";
      td.textContent = "No predictions saved yet. Run your first prediction above!";
      tr.appendChild(td);
      historyBody.appendChild(tr);
      return;
    }

    records.forEach((rec) => {
      const tr = document.createElement("tr");

      const nameTd = document.createElement("td");
      const nameStrong = document.createElement("strong");
      nameStrong.textContent = rec.student_name;
      nameTd.appendChild(nameStrong);
      tr.appendChild(nameTd);

      const cells = [
        `${rec.study_hours} hrs`,
        `${rec.attendance}%`,
        `${rec.previous_score}%`,
      ];
      cells.forEach((text) => {
        const td = document.createElement("td");
        td.textContent = text;
        tr.appendChild(td);
      });

      const scoreTd = document.createElement("td");
      const scoreStrong = document.createElement("strong");
      scoreStrong.textContent = `${rec.predicted_score}%`;
      scoreTd.appendChild(scoreStrong);
      tr.appendChild(scoreTd);

      const gradeTd = document.createElement("td");
      gradeTd.textContent = rec.grade;
      tr.appendChild(gradeTd);

      const riskTd = document.createElement("td");
      const pill = document.createElement("span");
      pill.className = `pill risk-${rec.risk_color}`;
      pill.textContent = rec.risk_level;
      riskTd.appendChild(pill);
      tr.appendChild(riskTd);

      const timeTd = document.createElement("td");
      timeTd.className = "time-cell";
      timeTd.textContent = rec.created_at;
      tr.appendChild(timeTd);

      historyBody.appendChild(tr);
    });
  }

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    clearError();

    const csrfInput = document.querySelector('input[name="csrfmiddlewaretoken"]');
    const csrfToken = csrfInput ? csrfInput.value : "";

    const payload = {
      student_name: document.getElementById("student_name").value.trim(),
      study_hours: parseFloat(document.getElementById("study_hours").value),
      attendance: parseFloat(document.getElementById("attendance").value),
      previous_score: parseFloat(document.getElementById("previous_score").value),
      assignments_completed: parseFloat(
        document.getElementById("assignments_completed").value
      ),
      sleep_hours: parseFloat(document.getElementById("sleep_hours").value),
      extracurricular: parseInt(
        document.getElementById("extracurricular").value,
        10
      ),
    };

    predictBtn.disabled = true;
    predictBtn.textContent = "Analyzing...";

    try {
      const response = await fetch("/predict/", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-CSRFToken": csrfToken,
        },
        body: JSON.stringify(payload),
      });

      const data = await response.json();
      if (!response.ok) {
        showError(data.error || "Prediction failed. Please check your inputs.");
        return;
      }

      placeholder.classList.add("hidden");
      resultBox.classList.remove("hidden");

      scoreValue.textContent = `${data.predicted_score}%`;
      setProgress(data.predicted_score, data.risk_color);

      gradeBadge.textContent = `Grade: ${data.grade}`;
      statusBadge.textContent = data.status;

      riskBadge.textContent = data.risk_level;
      riskBadge.className = `pill risk-${data.risk_color}`;

      whatIfBox.textContent = data.what_if;

      tipsList.innerHTML = "";
      data.recommendations.forEach((tip) => {
        const li = document.createElement("li");
        li.textContent = tip;
        tipsList.appendChild(li);
      });

      renderHistoryTable(data.recent_predictions, data.total_predictions);
    } catch (err) {
      showError("Could not reach the server. Make sure runserver is running.");
    } finally {
      predictBtn.disabled = false;
      predictBtn.textContent = "Predict Performance";
    }
  });
});