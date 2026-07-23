// quiz.js - Process Lifestyle Matrix Submission & Handle Preference Persistence

document.addEventListener("DOMContentLoaded", function () {
  const quizForm = document.getElementById("quizForm");
  const savePrefBtn = document.getElementById("savePrefBtn");

  // 1. Auto-populate saved preferences on page load
  const savedAnswers = JSON.parse(localStorage.getItem("quizAnswers"));
  if (savedAnswers) {
    Object.keys(savedAnswers).forEach((key) => {
      const field = quizForm.elements[key];
      if (field) {
        field.value = savedAnswers[key];
      }
    });
  }

  // 2. "Save Preferences" button click handler
  if (savePrefBtn) {
    savePrefBtn.addEventListener("click", function () {
      const formData = new FormData(quizForm);
      const answers = {};

      formData.forEach((value, key) => {
        answers[key] = value;
      });

      localStorage.setItem("quizAnswers", JSON.stringify(answers));
      alert("✅ Preferences saved successfully!");
    });
  }

  // 3. Main Form Submission Handler
  quizForm.addEventListener("submit", async function (e) {
    e.preventDefault();

    const formData = new FormData(this);
    const answers = {};

    formData.forEach((value, key) => {
      answers[key] = value;
    });

    // Always update saved preferences on submit
    localStorage.setItem("quizAnswers", JSON.stringify(answers));

    try {
      const response = await fetch("http://127.0.0.1:5000/recommend", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(answers),
      });

      if (!response.ok) {
        throw new Error("Server responded with a breakdown error status.");
      }

      const recommendations = await response.json();

      // Stash recommendation matrix safely for results.html
      localStorage.setItem("recommendations", JSON.stringify(recommendations));

      // Check if user came from a specific pet card match check
      const urlParams = new URLSearchParams(window.location.search);
      const targetPet = urlParams.get("targetPet");

      if (targetPet) {
        window.location.href = `match-detail.html?id=${targetPet}`;
      } else {
        window.location.href = "results.html";
      }
    } catch (error) {
      console.error("Quiz submission failure:", error);
      alert(
        "Failed to sync matrix calculation. Ensure backend python instance is executing.",
      );
    }
  });
});
