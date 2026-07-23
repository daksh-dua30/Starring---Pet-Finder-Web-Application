// results.js - Render Recommendations with Fallback Image Protection
let pets = JSON.parse(localStorage.getItem("recommendations"));
let resultsGrid = document.getElementById("resultsGrid");

if (!pets || pets.length === 0) {
  if (resultsGrid)
    resultsGrid.innerHTML =
      "<h2>No recommendations found matching your profile.</h2>";
} else {
  let html = "";

  const resultsCountEl = document.getElementById("resultsCount");
  if (resultsCountEl) {
    resultsCountEl.innerHTML = `${pets.length} Optimal Pets Matched`;
  }

  pets.forEach(function (pet) {
    let image = pet.ImagePath || "";
    let pType = (pet.Type || "").toLowerCase().trim();

    // Establish type-specific fallbacks
    let fallbackImage = "assets/no-image.jpg";
    if (pType === "dog") {
      fallbackImage = "assets/no-dog.jpg";
    } else if (pType === "cat") {
      fallbackImage = "assets/no-cat.jpg";
    }

    if (!image || image.trim() === "" || image.toLowerCase() === "nan") {
      image = fallbackImage;
    } else if (image.startsWith("assets/")) {
      // Path structure correct
    } else if (image.startsWith("train_images/")) {
      image = "assets/" + image;
    } else {
      image = "assets/train_images/" + image;
    }

    // Dynamic type-fallback bound directly inside onerror context
    html += `
        <div class="pet-card">
            <img src="${image}" alt="📷 Photo of ${pet.Name || "Pet"} (${pet.Breed || pet.Type})" onerror="this.onerror=null; this.src='${fallbackImage}';">
            
            <div class="pet-info">
                <h3>${pet.Name || "Unnamed Companion"}</h3>
                
                <div class="compatibility-box">
                    ❤️ ${pet.Compatibility}% Match
                </div>

                <div class="reason-list">
                    ${pet.Reasons.map((r) => `<p>• ${r}</p>`).join("")}
                </div>

                <p><strong>Type:</strong> ${pet.Type}</p>
                <p><strong>Breed:</strong> ${pet.Breed}</p>
                <p><strong>Gender:</strong> ${pet.Gender}</p>
                <p><strong>Adoption Fee:</strong> ₹${pet.AdoptionFee}</p>

                <button onclick="window.location.href='pet-detail.html?id=${pet.PetID}'">
                    View Details
                </button>
            </div>
        </div>
        `;
  });

  if (resultsGrid) resultsGrid.innerHTML = html;
}
