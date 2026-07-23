// dashboard.js - Render adoption data fields dynamically with fallback protection
document.addEventListener("DOMContentLoaded", async function () {
  const user = JSON.parse(localStorage.getItem("user"));
  const authToken = localStorage.getItem("token");

  // 1. Guard check: Redirect to login if a non-authenticated user lands here
  if (!user || !authToken) {
    alert("Please login first to access your application dashboard.");
    window.location.href = "login.html";
    return;
  }

  // 2. Personalize header interface greeting
  const welcomeEl = document.getElementById("welcomeGreeting");
  if (welcomeEl) {
    welcomeEl.innerHTML = `👋 Welcome, ${user.name || "Pet Lover"}!`;
  }

  const container = document.getElementById("adoptionsListContainer");

  try {
    // 3. SECURE FETCH: Send JWT token in Authorization header
    const response = await fetch("http://127.0.0.1:5000/user-adoptions", {
      method: "GET",
      headers: {
        "Content-Type": "application/json",
        Authorization: "Bearer " + authToken,
      },
    });

    // If session expired or token invalidated
    if (response.status === 401 || response.status === 403) {
      alert("Your session has expired. Please log in again.");
      localStorage.removeItem("token");
      localStorage.removeItem("user");
      window.location.href = "login.html";
      return;
    }

    const data = await response.json();

    if (!data.success || !data.adoptions || data.adoptions.length === 0) {
      if (container) {
        container.innerHTML = `
                    <div class="no-applications">
                        <p>You haven't submitted any adoption requests yet.</p>
                        <a href="browse.html"><button class="browse-cta-btn">Find a pet to adopt</button></a>
                    </div>`;
      }
      return;
    }

    // 4. Construct clean panel layout elements for each application card row
    let listHtml = "";
    data.adoptions.forEach((app) => {
      const rawStatus = app.status || "Pending";
      const statusClass = rawStatus.toLowerCase();

      // Frontend safety guard for empty or missing text properties
      let cleanPetName = app.pet_name;
      if (
        !cleanPetName ||
        cleanPetName.trim() === "" ||
        cleanPetName === "NaN"
      ) {
        cleanPetName = "Unnamed Companion";
      }

      // Map date field fallback safely (matches request_date in app.py)
      const dateSubmitted = app.request_date || app.date || "Recently";
      const refCode = app.request_id || "ADP-CONFIRMED";

      listHtml += `
                <div class="dashboard-card">
                    <div class="card-left">
                        <h3>🐾 ${cleanPetName}</h3>
                        <p class="app-meta"><strong>Reference Code:</strong> ${refCode} | <strong>Submitted:</strong> ${dateSubmitted}</p>
                        ${app.message ? `<p class="app-message" style="margin-top:5px; font-style:italic; color:#666;">"${app.message}"</p>` : ""}
                    </div>
                    <div class="card-right">
                        <span class="status-badge ${statusClass}">${rawStatus}</span>
                        <button onclick="window.location.href='pet-detail.html?id=${app.pet_id}'" class="view-details-sub-btn">View Pet</button>
                    </div>
                </div>`;
    });

    if (container) {
      container.innerHTML = listHtml;
    }
  } catch (error) {
    console.error("Dashboard synchronization error:", error);
    if (container) {
      container.innerHTML =
        "<p class='error-text'>Unable to fetch application records right now. Please verify Flask API connectivity.</p>";
    }
  }
});
