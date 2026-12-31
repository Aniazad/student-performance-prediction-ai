document.addEventListener("DOMContentLoaded", () => {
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

  const radius = progressCircle.r.baseVal.value;
  const circumference = 2 * Math.PI * radius;
  progressCircle.style.strokeDasharray = `${circumference} ${circumference}`;
  progressCircle.style.strokeDashoffset = circumference;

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
      label.textContent = `${input.value}${suffix}`;
    });
  }

  sliders.forEach(({ id }) => {
    document.getElementById(id).addEventListener("input", updateSliderLabels);
  });
  updateSliderLabels();

  const presets = {
    high: {
      study_hours: 7.5,
      attendance: 94,
      previous_score: 88,
      assignments_completed: 95,
      sleep_hours: 7.5,
      extracurricular: "1",
    },
    average: {
      study_hours: 4.0,
      attendance: 76,
      previous_score: 68,
      assignments_completed: 72,
      sleep_hours: 7.0,
      extracurricular: "1",
    },
    risk: {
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
      Object.entries(profile).forEach(([key, value]) => {
        document.getElementById(key).value = value;
      });
      updateSliderLabels();
    });
  });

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

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    clearError();

    const csrfInput = document.querySelector('input[name="csrfmiddlewaretoken"]');
    const csrfToken = csrfInput ? csrfInput.value : "";

    const payload = {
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
    predictBtn.textContent = "Running ML Model...";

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
    } catch (err) {
      showError("Could not reach the Django server. Make sure runserver is running.");
    } finally {
      predictBtn.disabled = false;
      predictBtn.textContent = "Predict Performance";
    }
  });
});