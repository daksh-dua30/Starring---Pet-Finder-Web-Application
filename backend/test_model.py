import os
import joblib
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

BASE_DIR = os.path.dirname(__file__)

# Load trained artifacts and raw dataset from the parent directory
MODEL_PATH = os.path.abspath(os.path.join(BASE_DIR, "../model.pkl"))
ENCODERS_PATH = os.path.abspath(os.path.join(BASE_DIR, "../encoders.pkl"))
DATA_PATH = os.path.abspath(os.path.join(BASE_DIR, "../original_data.pkl"))
FEATURES_PATH = os.path.abspath(
    os.path.join(BASE_DIR, "../feature_columns.pkl"))

if not os.path.exists(MODEL_PATH):
    print("[-] model.pkl not found in parent directory. Make sure to run train_model.py first!")
    exit()

model = joblib.load(MODEL_PATH)
encoders = joblib.load(ENCODERS_PATH)
pets_df = joblib.load(DATA_PATH)

# Load feature columns or fallback if missing
if os.path.exists(FEATURES_PATH):
    feature_columns = joblib.load(FEATURES_PATH)
elif hasattr(model, "feature_names_in_"):
    feature_columns = list(model.feature_names_in_)
else:
    feature_columns = [
        "Type", "Size", "Gender", "AgeGroup", "EnergyLevel",
        "Grooming", "ApartmentFriendly", "BeginnerFriendly",
        "Friendliness", "KidFriendly", "PetFriendly", "NoiseLevel", "Shedding"
    ]

print(
    f"[+] Loaded model expecting {len(feature_columns)} features: {feature_columns}")

# Comprehensive test queries providing full 13-feature preferences
test_queries = [
    {
        "Type": "Dog", "Size": "Small", "Gender": "Male", "AgeGroup": "Young",
        "EnergyLevel": "High", "Grooming": "Low", "ApartmentFriendly": "Yes",
        "BeginnerFriendly": "Yes", "Friendliness": "High", "KidFriendly": "Yes",
        "PetFriendly": "Yes", "NoiseLevel": "Low", "Shedding": "Low"
    },
    {
        "Type": "Cat", "Size": "Medium", "Gender": "Female", "AgeGroup": "Adult",
        "EnergyLevel": "Low", "Grooming": "Medium", "ApartmentFriendly": "Yes",
        "BeginnerFriendly": "Yes", "Friendliness": "Medium", "KidFriendly": "Yes",
        "PetFriendly": "Yes", "NoiseLevel": "Quiet", "Shedding": "Medium"
    },
    {
        "Type": "Dog", "Size": "Large", "Gender": "Male", "AgeGroup": "Adult",
        "EnergyLevel": "Medium", "Grooming": "High", "ApartmentFriendly": "No",
        "BeginnerFriendly": "No", "Friendliness": "High", "KidFriendly": "Yes",
        "PetFriendly": "No", "NoiseLevel": "Medium", "Shedding": "High"
    },
    {
        "Type": "Cat", "Size": "Small", "Gender": "Female", "AgeGroup": "Young",
        "EnergyLevel": "Medium", "Grooming": "Low", "ApartmentFriendly": "Yes",
        "BeginnerFriendly": "Yes", "Friendliness": "High", "KidFriendly": "Yes",
        "PetFriendly": "Yes", "NoiseLevel": "Quiet", "Shedding": "Low"
    },
    {
        "Type": "Dog", "Size": "Medium", "Gender": "Male", "AgeGroup": "Young",
        "EnergyLevel": "Low", "Grooming": "Medium", "ApartmentFriendly": "Yes",
        "BeginnerFriendly": "Yes", "Friendliness": "Medium", "KidFriendly": "No",
        "PetFriendly": "Yes", "NoiseLevel": "Low", "Shedding": "Medium"
    }
]


def evaluate_precision_at_k(k=5):
    results = []

    for q_idx, query in enumerate(test_queries, 1):
        # Encode features into a dictionary using safely checked LabelEncoders
        encoded_dict = {}
        for col in feature_columns:
            val = str(query.get(col, "No Preference")).strip()
            if col in encoders:
                classes = list(encoders[col].classes_)
                if val in classes:
                    enc_val = encoders[col].transform([val])[0]
                elif "No Preference" in classes:
                    enc_val = encoders[col].transform(["No Preference"])[0]
                else:
                    enc_val = 0
            else:
                enc_val = 0
            encoded_dict[col] = enc_val

        # Convert dictionary to DataFrame to preserve feature names and suppress warnings
        query_df = pd.DataFrame([encoded_dict])

        # Query K Nearest Neighbors
        distances, indices = model.kneighbors(query_df, n_neighbors=k)

        pet_matches = []
        for idx in indices[0]:
            pet = pets_df.iloc[idx]
            matched_features = sum([
                str(pet[col]).strip().lower() == str(
                    query.get(col, "")).strip().lower()
                for col in feature_columns if col in pet
            ])
            match_percentage = (matched_features / len(feature_columns)) * 100
            pet_matches.append(match_percentage)

        query_precision = np.mean(pet_matches)
        results.append({
            "Scenario": f"Q{q_idx} ({query.get('Type', 'Pet')})",
            "Precision_At_K": round(query_precision, 2),
            "Top1_Match": round(pet_matches[0], 2)
        })

    return pd.DataFrame(results)


# Run evaluation
results_df = evaluate_precision_at_k(k=5)

print("\n=================== MODEL EVALUATION REPORT ===================")
print(results_df.to_string(index=False))
mean_p = results_df["Precision_At_K"].mean()
print(f"\nOverall Mean Precision @ K=5: {mean_p:.2f}%")
print("===============================================================\n")

# Generate and display evaluation chart
plt.figure(figsize=(7, 4))
bars = plt.bar(results_df["Scenario"],
               results_df["Precision_At_K"], color="#d65a31", width=0.45)
plt.axhline(mean_p, color="#333333", linestyle="--",
            label=f"Mean Precision: {mean_p:.2f}%")
plt.title("Constraint Satisfaction Rate (Precision @ K=5)")
plt.xlabel("Test Scenarios")
plt.ylabel("Match Rate (%)")
plt.ylim(0, 110)
plt.grid(axis="y", linestyle=":", alpha=0.7)

for bar in bars:
    yval = bar.get_height()
    plt.text(bar.get_x() + bar.get_width() / 2.0, yval + 2,
             f"{yval:.1f}%", ha="center", va="bottom", fontweight="bold")

plt.legend()
plt.tight_layout()

# Save chart to backend directory
plt.savefig(os.path.join(BASE_DIR, "precision_at_k.png"), dpi=300)

# Display interactive chart
plt.show()
