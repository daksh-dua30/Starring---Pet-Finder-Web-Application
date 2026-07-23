const params = new URLSearchParams(window.location.search);
const petID = params.get("id");
const savedAnswers = JSON.parse(localStorage.getItem("quizAnswers")) || {};

if (!petID) {
  alert("No pet selected.");
  window.location.href = "browse.html";
}

async function calculateMatch() {
  try {
    let response = await fetch("http://127.0.0.1:5000/match-single", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        pet_id: petID,
        quiz_answers: savedAnswers,
      }),
    });

    let data = await response.json();
    if (data.success) {
      renderMatchResults(data);
    } else {
      alert("Error loading match analysis.");
      window.location.href = "browse.html";
    }
  } catch (e) {
    console.error("Match calculation error:", e);
  }
}

function renderMatchResults(data) {
  document.getElementById("matchTitle").innerText =
    `Match Breakdown for ${data.pet_name}`;
  document.getElementById("scoreCircle").innerText = `${data.compatibility}%`;
  document.getElementById("viewDetailsBtn").href =
    `pet-detail.html?id=${petID}`;

  const grid = document.getElementById("paramGrid");
  grid.innerHTML = "";

  const paramsList = [
    { key: "Type", label: "Pet Type", emoji: "🐶" },
    { key: "Size", label: "Size Requirement", emoji: "📏" },
    { key: "EnergyLevel", label: "Energy & Pace", emoji: "⚡" },
    { key: "ApartmentFriendly", label: "Living Space Fit", emoji: "🏠" },
    { key: "Grooming", label: "Grooming Maintenance", emoji: "✂️" },
    { key: "BeginnerFriendly", label: "Experience Level", emoji: "🐾" },
  ];

  paramsList.forEach((item) => {
    const userVal = savedAnswers[item.key] || "No Preference";
    const petVal = data.pet_details[item.key] || "Unspecified";

    let statusText = "";
    let cssClass = "";

    if (userVal === "No Preference") {
      statusText = `🔄 Open Choice (Matches ${petVal})`;
      cssClass = "wildcard";
    } else if (userVal.toLowerCase() === petVal.toLowerCase()) {
      statusText = `✅ Perfect Match (${petVal})`;
      cssClass = "match";
    } else {
      statusText = `❌ Mismatch (Wants ${userVal}, Pet is ${petVal})`;
      cssClass = "mismatch";
    }

    grid.innerHTML += `
            <div class="param-box ${cssClass}">
                <div class="param-title">${item.emoji} ${item.label}</div>
                <div class="param-status">${statusText}</div>
            </div>
        `;
  });
}

calculateMatch();
