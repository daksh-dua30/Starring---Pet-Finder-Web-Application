const params = new URLSearchParams(window.location.search);
const petID = params.get("id");

// Retrieve saved JWT token
const authToken = localStorage.getItem("token");

// 🚨 1. IMMEDIATE STRICT GUARD: If no token or no petID, redirect BEFORE doing anything
if (!authToken || !petID || authToken === "null" || authToken === "undefined") {
  if (petID) {
    localStorage.setItem("pendingPet", petID);
  }
  alert(
    "🔒 Authentication Required: Please log in or register to adopt a pet.",
  );
  window.location.href = "login.html";
}

// Clean up pending state now that we successfully arrived on inquiry.html
if (localStorage.getItem("pendingPet")) {
  localStorage.removeItem("pendingPet");
}

// 2. VERIFY TOKEN WITH FLASK BACKEND ON PAGE LOAD
async function enforceAuthGuard() {
  try {
    // Send a quick check request to verify the token is active in DB
    const res = await fetch("http://127.0.0.1:5000/user-adoptions", {
      method: "GET",
      headers: {
        Authorization: "Bearer " + authToken,
      },
    });

    // If backend rejects the token (401 Unauthorized / 403 Forbidden)
    if (res.status === 401 || res.status === 403) {
      localStorage.removeItem("token");
      localStorage.removeItem("user");
      if (petID) localStorage.setItem("pendingPet", petID);

      alert("Session expired or invalid. Please log in again.");
      window.location.href = "login.html";
    }
  } catch (err) {
    console.warn("Could not verify session with backend server:", err);
  }
}

// Fetch pet details & image for summary display
async function fetchPetSummary() {
  try {
    let response = await fetch(`http://127.0.0.1:5000/pets?all=true`);
    if (!response.ok) throw new Error("Failed to load pet catalog");

    let pets = await response.json();
    let targetPet = pets.find((p) => p.PetID == petID);

    if (targetPet) {
      // 1. Update Pet Name
      const petNameEl = document.getElementById("targetPetName");
      if (petNameEl) {
        petNameEl.innerText = `${targetPet.Name || "Companion"} (${targetPet.Breed || "Pet"})`;
      }

      // 2. Resolve Image Path & Fallbacks
      let image = targetPet.ImagePath || "";
      let pType = (targetPet.Type || "").toLowerCase().trim();

      let fallbackImage = "assets/no-image.jpg";
      if (pType === "dog") {
        fallbackImage = "assets/no-dog.jpg";
      } else if (pType === "cat") {
        fallbackImage = "assets/no-cat.jpg";
      }

      if (!image || image.trim() === "" || image.toLowerCase() === "nan") {
        image = fallbackImage;
      } else if (image.startsWith("assets/")) {
        // Path correct
      } else if (image.startsWith("train_images/")) {
        image = "assets/" + image;
      } else {
        image = "assets/train_images/" + image;
      }

      // 3. Update Image Element
      const petImgEl = document.getElementById("targetPetImage");
      if (petImgEl) {
        petImgEl.onerror = function () {
          this.onerror = null;
          this.src = fallbackImage;
        };
        petImgEl.src = image;
        petImgEl.alt = `Photo of ${targetPet.Name || "Pet"}`;
      }
    }
  } catch (e) {
    console.warn("Could not fetch pet summary:", e);
  }
}

// Attach submission handler
document.addEventListener("DOMContentLoaded", function () {
  const inquiryForm = document.getElementById("inquiryForm");
  if (!inquiryForm) return;

  inquiryForm.addEventListener("submit", async function (e) {
    e.preventDefault();

    // Double check token existence on submit
    const liveToken = localStorage.getItem("token");
    if (!liveToken) {
      alert("Security Error: No active session found. Redirecting to login...");
      window.location.href = "login.html";
      return;
    }

    const messageInput = document.getElementById("userMessage");
    const message = messageInput ? messageInput.value.trim() : "";

    const targetPetEl = document.getElementById("targetPetName");
    const petNameText = targetPetEl
      ? targetPetEl.innerText.split("(")[0].trim()
      : "Selected Companion";

    try {
      let response = await fetch("http://127.0.0.1:5000/adopt", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: "Bearer " + liveToken,
        },
        body: JSON.stringify({
          pet_id: petID,
          pet_name: petNameText,
          message: message,
        }),
      });

      let data = await response.json();

      if (response.status === 401 || response.status === 403) {
        alert("Your session expired. Please log in to submit your inquiry.");
        localStorage.removeItem("token");
        window.location.href = "login.html";
        return;
      }

      if (data.success) {
        localStorage.removeItem("pendingPet");
        window.location.href =
          "success.html?request=" +
          (data.request || data.request_id || "CONFIRMED");
      } else {
        alert(
          "Error processing inquiry: " + (data.message || "Please try again."),
        );
      }
    } catch (error) {
      console.error("Inquiry submission failure:", error);
      alert("Connection refused. Verify that your Flask app server is active.");
    }
  });
});

// Run session verification & summary fetch immediately
enforceAuthGuard();
fetchPetSummary();
