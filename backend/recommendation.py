import os
import joblib
import pandas as pd
import numpy as np

BASE_DIR = os.path.dirname(__file__)

# Safe startup artifact loading to prevent Flask crashes during live reloads
try:
    model = joblib.load(os.path.join(BASE_DIR, "../model.pkl"))
    encoders = joblib.load(os.path.join(BASE_DIR, "../encoders.pkl"))
    pets_df = joblib.load(os.path.join(BASE_DIR, "../original_data.pkl"))
    feature_columns = joblib.load(
        os.path.join(BASE_DIR, "../feature_columns.pkl"))
except Exception as e:
    print(
        f"[-] Warning: Couldn't read model files during initialization/reload ({e}). Run train_model.py if missing.")
    model, encoders, pets_df, feature_columns = None, {}, None, []


def map_quiz_to_features(quiz_answers):
    """Maps raw HTML form inputs directly to the 13 ML feature columns."""
    mapped = {}

    mapped["Type"] = quiz_answers.get("Type", "No Preference")
    mapped["Size"] = quiz_answers.get("Size", "No Preference")
    mapped["Gender"] = quiz_answers.get("Gender", "No Preference")

    raw_age = quiz_answers.get("AgeGroup", "No Preference")
    if "Young" in raw_age or "Puppy" in raw_age:
        mapped["AgeGroup"] = "Young"
    elif "Adult" in raw_age:
        mapped["AgeGroup"] = "Adult"
    else:
        mapped["AgeGroup"] = "No Preference"

    env = quiz_answers.get("Environment", "")
    if "Apartment" in env:
        mapped["ApartmentFriendly"] = "Yes"
        mapped["NoiseLevel"] = "Quiet"
    elif "House" in env:
        mapped["ApartmentFriendly"] = "Yes"
        mapped["NoiseLevel"] = "Moderate"
    elif "Open" in env:
        mapped["ApartmentFriendly"] = "No"
        mapped["NoiseLevel"] = "High"
    else:
        mapped["ApartmentFriendly"] = "No Preference"
        mapped["NoiseLevel"] = "No Preference"

    mapped["EnergyLevel"] = quiz_answers.get("EnergyLevel", "No Preference")

    maint = quiz_answers.get("Maintenance", "No Preference")
    mapped["Grooming"] = maint
    mapped["Shedding"] = maint

    mapped["BeginnerFriendly"] = quiz_answers.get(
        "BeginnerFriendly", "No Preference")

    social = quiz_answers.get("SocialMix", "")
    if "Family-Kids" in social or "Social-Any" in social:
        mapped["Friendliness"] = "High"
        mapped["KidFriendly"] = "Yes"
        mapped["PetFriendly"] = "Yes"
    elif "Adults-Only" in social:
        mapped["Friendliness"] = "Medium"
        mapped["KidFriendly"] = "No Preference"
        mapped["PetFriendly"] = "No Preference"
    else:
        mapped["Friendliness"] = "No Preference"
        mapped["KidFriendly"] = "No Preference"
        mapped["PetFriendly"] = "No Preference"

    return mapped


def recommend(user_quiz_answers):
    # Guard against uninitialized model state
    if model is None or pets_df is None:
        raise RuntimeError(
            "Model artifacts are not loaded. Please ensure train_model.py has been executed.")

    mapped_answers = map_quiz_to_features(user_quiz_answers)

    sample = {}
    for col in feature_columns:
        val = str(mapped_answers.get(col, "No Preference")).strip()
        if col in encoders:
            classes = list(encoders[col].classes_)
            if val in classes:
                sample[col] = encoders[col].transform([val])[0]
            elif "No Preference" in classes:
                sample[col] = encoders[col].transform(["No Preference"])[0]
            else:
                sample[col] = 0
        else:
            sample[col] = 0

    user_df = pd.DataFrame([sample])
    distances, indices = model.kneighbors(user_df, n_neighbors=50)

    recommendations = []
    for dist, index in zip(distances[0], indices[0]):
        pet = pets_df.iloc[index].copy()
        pet_dict = pet.to_dict()

        similarity = 1.0 - dist
        comp_score = int(np.clip(similarity * 100, 55, 98))

        reasons = []

        # 1. Animal Type Match
        u_type = mapped_answers.get("Type", "No Preference")
        p_type = str(pet_dict.get("Type", "")).strip()
        if u_type != "No Preference" and u_type.lower() == p_type.lower():
            reasons.append(
                f"🐶 Matches preferred animal type ({p_type})"
                if p_type.lower() == "dog"
                else f"🐱 Matches preferred animal type ({p_type})"
            )

        # 2. Size Match
        u_size = mapped_answers.get("Size", "No Preference")
        p_size = str(pet_dict.get("Size", "")).strip()
        if u_size != "No Preference" and u_size.lower() == p_size.lower():
            reasons.append(f"📏 Matches preferred size ({p_size})")

        # 3. Apartment Suitability Match
        u_apt = mapped_answers.get("ApartmentFriendly", "No Preference")
        p_apt = str(pet_dict.get("ApartmentFriendly", "")).strip()
        if u_apt != "No Preference" and u_apt.lower() == p_apt.lower():
            if p_apt.lower() == "yes":
                reasons.append("🏠 Suited for apartment living")
            else:
                reasons.append("🏡 Suited for spacious/outdoor living")

        # 4. Beginner Friendly Match
        u_beg = mapped_answers.get("BeginnerFriendly", "No Preference")
        p_beg = str(pet_dict.get("BeginnerFriendly", "")).strip()
        if u_beg != "No Preference" and u_beg.lower() == p_beg.lower():
            if p_beg.lower() == "yes":
                reasons.append("🐾 Ideal choice for first-time owners")
            else:
                reasons.append("🎓 Matches requirement for experienced owners")

        # 5. Friendliness Match
        u_frn = mapped_answers.get("Friendliness", "No Preference")
        p_frn = str(pet_dict.get("Friendliness", "")).strip()
        if u_frn != "No Preference" and u_frn.lower() == p_frn.lower():
            reasons.append(
                f"❤️ Highly social & friendly personality ({p_frn.capitalize()})")

        # 6. Energy Level Match
        u_eng = mapped_answers.get("EnergyLevel", "No Preference")
        p_eng = str(pet_dict.get("EnergyLevel", "")).strip()
        if u_eng != "No Preference" and u_eng.lower() == p_eng.lower():
            reasons.append(
                f"⚡ Aligns with household pace ({p_eng.capitalize()} Energy)")

        # 7. Grooming Maintenance Match
        u_grm = mapped_answers.get("Grooming", "No Preference")
        p_grm = str(pet_dict.get("Grooming", "")).strip()
        if u_grm != "No Preference" and u_grm.lower() == p_grm.lower():
            reasons.append(
                f"✂️ Matches grooming preference ({p_grm.capitalize()})")

        if not reasons:
            reasons = ["⭐ High overall vector compatibility"]

        pet_dict["Compatibility"] = comp_score
        pet_dict["Reasons"] = reasons

        raw_name = pet_dict.get("Name")
        if pd.isna(raw_name) or raw_name == "NaN" or not str(raw_name).strip():
            pet_dict["Name"] = "Unnamed Companion"
        else:
            pet_dict["Name"] = str(raw_name)

        pet_dict["PetID"] = str(pet_dict.get("PetID", "0"))
        pet_dict["AdoptionFee"] = str(pet_dict.get("AdoptionFee", "0"))
        pet_dict["AgeMonths"] = str(pet_dict.get("AgeMonths", "0"))
        pet_dict["ImagePath"] = str(pet_dict.get("ImagePath", ""))

        recommendations.append(pet_dict)

    recommendations.sort(key=lambda x: x["Compatibility"], reverse=True)
    return recommendations
