let pets = [];
let currentPage = 1;
let totalPages = 1;

async function loadPets() {
  const searchEl = document.getElementById("searchBox");
  const typeEl = document.getElementById("petType");

  let search = searchEl ? searchEl.value : "";
  let type = typeEl ? typeEl.value : "All";

  let url = `http://127.0.0.1:5000/pets?page=${currentPage}&search=${encodeURIComponent(search)}`;
  if (type !== "All") {
    url += "&type=" + type;
  }

  try {
    let response = await fetch(url);
    let data = await response.json();

    pets = data.pets || [];
    totalPages = data.total_pages || 1;

    displayPets();

    const pageNumEl = document.getElementById("pageNumber");
    if (pageNumEl) {
      pageNumEl.innerHTML = `Page ${currentPage} of ${totalPages}`;
    }
  } catch (error) {
    console.error("Error fetching pet dataset:", error);
  }
}

function displayPets() {
  let grid = document.getElementById("petGrid");
  if (!grid) return;

  let cards = "";

  if (pets.length === 0) {
    grid.innerHTML = "<h2>No pets found matching those parameters.</h2>";
    return;
  }

  for (let i = 0; i < pets.length; i++) {
    let pet = pets[i];

    let image = pet.ImagePath || "";
    let pType = (pet.Type || "").toLowerCase().trim();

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
      // Already includes valid parent assets directory context path
    } else if (image.startsWith("train_images/")) {
      image = "assets/" + image;
    } else {
      image = "assets/train_images/" + image;
    }

    cards += `
        <div class="pet-card">
            <img src="${image}" alt="📷 Photo of ${pet.Name || "Pet"} (${pet.Breed || pet.Type})" onerror="this.onerror=null; this.src='${fallbackImage}';">
            <h2>${pet.Name || "Unnamed Pet"}</h2>
            <p><strong>Type:</strong> ${pet.Type}</p>
            <p><strong>Breed:</strong> ${pet.Breed}</p>
            <p><strong>Age:</strong> ${pet.AgeMonths} Months</p>
            <div style="display: flex; gap: 8px; margin-top: 10px;">
                <button onclick="checkPetMatch('${pet.PetID}')" style="background-color: #28a745; color: white;">🎯 Match %</button>
                <button onclick="viewPet('${pet.PetID}')">View Details</button>
            </div>
        </div>
        `;
  }
  grid.innerHTML = cards;
}

function checkPetMatch(petId) {
  const savedAnswers = JSON.parse(localStorage.getItem("quizAnswers")) || {};

  if (Object.keys(savedAnswers).length === 0) {
    // Redirect to quiz with targetPet parameter
    window.location.href = `quiz.html?targetPet=${petId}`;
    return;
  }

  // Go straight to the single pet match breakdown page
  window.location.href = `match-detail.html?id=${petId}`;
}

function searchPets() {
  currentPage = 1;
  loadPets();
}
function filterPets() {
  currentPage = 1;
  loadPets();
}

function previousPage() {
  if (currentPage > 1) {
    currentPage--;
    loadPets();
  }
}
function nextPage() {
  if (currentPage < totalPages) {
    currentPage++;
    loadPets();
  }
}
function viewPet(id) {
  window.location.href = "pet-detail.html?id=" + id;
}

// Secure runtime binding initialization hooks
document.addEventListener("DOMContentLoaded", function () {
  const searchBox = document.getElementById("searchBox");
  const petType = document.getElementById("petType");
  const prevBtn = document.getElementById("prevBtn");
  const nextBtn = document.getElementById("nextBtn");

  if (searchBox) searchBox.addEventListener("keyup", searchPets);
  if (petType) petType.addEventListener("change", filterPets);
  if (prevBtn) prevBtn.addEventListener("click", previousPage);
  if (nextBtn) nextBtn.addEventListener("click", nextPage);

  loadPets();
});
