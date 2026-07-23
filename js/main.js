// main.js - Global Authentication & Navigation UI Logic
document.addEventListener("DOMContentLoaded", function () {
  const user = JSON.parse(localStorage.getItem("user"));
  const loginButton = document.getElementById("loginButton");
  const profileDropdown = document.getElementById("profileDropdown");
  const logoutBtn = document.getElementById("logoutBtn");

  if (user && loginButton) {
    // 1. Change Login text to a friendly name greeting
    loginButton.innerHTML =
      "👋 Hi, " + (user.name ? user.name.split(" ")[0] : "Friend"); // Safely grabs first name
    loginButton.href = "#"; // Prevent page redirecting to login page

    // 2. Click interaction to open/close the dropdown container
    loginButton.addEventListener("click", function (e) {
      e.preventDefault();
      e.stopPropagation();
      if (profileDropdown) {
        if (
          profileDropdown.style.display === "none" ||
          profileDropdown.style.display === ""
        ) {
          profileDropdown.style.display = "block";
        } else {
          profileDropdown.style.display = "none";
        }
      }
    });

    // 3. Hide the dropdown automatically if clicking anywhere outside of it
    window.addEventListener("click", function () {
      if (profileDropdown) profileDropdown.style.display = "none";
    });
  }

  // 4. Handle Logging out completely (Check attached event listener globally)
  if (logoutBtn) {
    logoutBtn.addEventListener("click", function (e) {
      e.preventDefault();

      // ✅ SECURE WIPE: Remove JWT token and user session data completely
      localStorage.removeItem("token");
      localStorage.removeItem("user");
      localStorage.removeItem("pendingPet");
      localStorage.clear();

      alert("Logged out successfully.");
      window.location.href = "index.html";
    });
  }
});
