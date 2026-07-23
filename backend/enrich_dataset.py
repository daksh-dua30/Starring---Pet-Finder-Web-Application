import pandas as pd
import random
import os

BASE_DIR = os.path.dirname(__file__)
csv_path = os.path.join(BASE_DIR, "../data/pets.csv")

# Load current dataset
pets = pd.read_csv(csv_path)

# --- Lifestyle Attributes Setup ---
pets["EnergyLevel"] = "Medium"
pets["Grooming"] = "Medium"
pets["ApartmentFriendly"] = "Yes"
pets["BeginnerFriendly"] = "Yes"

# Assign structural parameters based on size and fur properties
pets.loc[pets["Size"].isin(["Large", "Extra Large"]),
         "ApartmentFriendly"] = "No"
pets.loc[pets["FurLength"].isin(["Long", "Long Hair"]), "Grooming"] = "High"

# Force variety by specific breeds to guarantee all 'Low', 'Medium', and 'High' classes exist
high_energy_breeds = ["Labrador Retriever",
                      "Golden Retriever", "German Shepherd", "Border Collie"]
low_energy_breeds = ["Persian", "British Shorthair", "Pug"]

pets.loc[pets["Breed"].isin(high_energy_breeds), "EnergyLevel"] = "High"
pets.loc[pets["Breed"].isin(low_energy_breeds), "EnergyLevel"] = "Low"
pets.loc[pets["EnergyLevel"] == "High", "BeginnerFriendly"] = "No"

# Ensure variation across low grooming requirements
pets.loc[pets["FurLength"] == "Short", "Grooming"] = "Low"

# --- Behavioral / Personality Traits Setup ---
random.seed(42)  # Keeps it reproducible
pets["Friendliness"] = [random.choice(
    ["High", "Medium", "Low"]) for _ in range(len(pets))]
pets["KidFriendly"] = [random.choice(["Yes", "No"]) for _ in range(len(pets))]
pets["PetFriendly"] = [random.choice(["Yes", "No"]) for _ in range(len(pets))]
pets["NoiseLevel"] = [random.choice(
    ["Low", "Medium", "High"]) for _ in range(len(pets))]
pets["Shedding"] = [random.choice(["Low", "Medium", "High"])
                    for _ in range(len(pets))]

# Calculate Age Groups explicitly from AgeMonths


def calculate_age_group(months):
    if months <= 12:
        return "Puppy / Kitten"
    elif months <= 60:
        return "Adult"
    else:
        return "Senior"


pets["AgeGroup"] = pets["AgeMonths"].apply(calculate_age_group)

# Save the unified dataset
pets.to_csv(csv_path, index=False)
print("Dataset enriched successfully with all categorical labels!")
