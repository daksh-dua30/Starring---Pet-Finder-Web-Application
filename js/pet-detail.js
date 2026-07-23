const params = new URLSearchParams(window.location.search);
const petID = params.get("id");

// Retrieve saved JWT token
const authToken = localStorage.getItem("token");

async function loadPet() {
  if (!petID) {
    document.querySelector(".pet-details").innerHTML =
      "<h2>No pet selected. Please browse pets first.</h2>";
    return;
  }

  try {
    // SECURE: Attach Authorization header if user is logged in
    const headers = { "Content-Type": "application/json" };
    if (authToken) {
      headers["Authorization"] = "Bearer " + authToken;
    }

    let response = await fetch(`http://127.0.0.1:5000/pets?all=true`, {
      method: "GET",
      headers: headers,
    });

    if (!response.ok) {
      throw new Error(`Server returned status ${response.status}`);
    }

    let pets = await response.json();
    let selectedPet = null;

    // Find the matching pet
    for (let i = 0; i < pets.length; i++) {
      if (pets[i].PetID == petID) {
        selectedPet = pets[i];
        break;
      }
    }

    if (!selectedPet) {
      document.querySelector(".pet-details").innerHTML =
        "<h2>Pet not found.</h2>";
      return;
    }

    let image = selectedPet.ImagePath || "";
    let pType = (selectedPet.Type || "").toLowerCase().trim();

    // Establish type-specific fallbacks
    let fallbackImage = "assets/no-image.jpg";
    if (pType === "dog") {
      fallbackImage = "assets/no-dog.jpg";
    } else if (pType === "cat") {
      fallbackImage = "assets/no-cat.jpg";
    }

    // Dynamic path checking & format standardization
    if (!image || image.trim() === "" || image.toLowerCase() === "nan") {
      image = fallbackImage;
    } else if (image.startsWith("assets/")) {
      // Path correct
    } else if (image.startsWith("train_images/")) {
      image = "assets/" + image;
    } else {
      image = "assets/train_images/" + image;
    }

    const petImgEl = document.getElementById("petImage");
    if (petImgEl) {
      petImgEl.onerror = function () {
        this.onerror = null;
        this.src = fallbackImage;
      };
      petImgEl.src = image;
      petImgEl.alt = `Photo of ${selectedPet.Name || "Pet"} (${selectedPet.Breed})`;
    }

    document.getElementById("petName").innerHTML =
      selectedPet.Name || "Unnamed Pet";
    document.getElementById("petBreed").innerHTML = selectedPet.Breed || "N/A";
    document.getElementById("petType").innerHTML = selectedPet.Type || "N/A";
    document.getElementById("petAge").innerHTML =
      (selectedPet.AgeMonths || "N/A") + " Months";
    document.getElementById("petGender").innerHTML =
      selectedPet.Gender || "N/A";
    document.getElementById("petSize").innerHTML = selectedPet.Size || "N/A";
    document.getElementById("petVaccinated").innerHTML =
      selectedPet.Vaccinated || "N/A";
    document.getElementById("petHealth").innerHTML =
      selectedPet.Health || "N/A";
    document.getElementById("petFee").innerHTML =
      "$" + (selectedPet.AdoptionFee || "0");
    document.getElementById("petDescription").innerHTML =
      selectedPet.Description || "No additional description available.";

    // Initialize button behavior or disable it if already adopted
    if (selectedPet.hasAdopted === true) {
      disableAdoptionButton();
    } else {
      initializeAdoptionGuard();
    }
  } catch (error) {
    console.error("Error loading pet details:", error);
  }
}

function disableAdoptionButton() {
  const adoptBtn = document.getElementById("adoptBtn");
  if (!adoptBtn) return;

  adoptBtn.innerHTML = "✓ Inquiry Submitted";
  adoptBtn.disabled = true;

  adoptBtn.style.backgroundColor = "#cccccc";
  adoptBtn.style.color = "#666666";
  adoptBtn.style.cursor = "not-allowed";
  adoptBtn.style.border = "none";
}

function initializeAdoptionGuard() {
  const oldAdoptBtn = document.getElementById("adoptBtn");
  if (!oldAdoptBtn) return;

  const secureAdoptBtn = oldAdoptBtn.cloneNode(true);
  oldAdoptBtn.parentNode.replaceChild(secureAdoptBtn, oldAdoptBtn);

  secureAdoptBtn.addEventListener("click", function (e) {
    e.preventDefault();

    // Re-check live token status right when the button is clicked
    const currentToken = localStorage.getItem("token");

    if (
      !currentToken ||
      currentToken === "null" ||
      currentToken === "undefined" ||
      currentToken.trim() === ""
    ) {
      localStorage.setItem("pendingPet", petID);
      alert(
        "🔒 Authentication Required: Please log in or register to submit an adoption inquiry.",
      );
      window.location.href = "login.html";
      return;
    }

    // Only proceed to inquiry page if token actually exists
    executeSecureAdoption();
  });
}

function executeSecureAdoption() {
  window.location.href = "inquiry.html?id=" + petID;
}

loadPet();
