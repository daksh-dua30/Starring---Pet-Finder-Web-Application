import os
import joblib
import pandas as pd
from sklearn.preprocessing import LabelEncoder
from sklearn.neighbors import NearestNeighbors

BASE_DIR = os.path.dirname(__file__)
DATA_PATH = os.path.abspath(os.path.join(BASE_DIR, "../data/pets.csv"))

data = pd.read_csv(DATA_PATH)
original_data = data.copy()

# The 13 core ML features including Friendliness
feature_columns = [
    "Type",
    "Size",
    "Gender",
    "AgeGroup",
    "EnergyLevel",
    "Grooming",
    "ApartmentFriendly",
    "BeginnerFriendly",
    "Friendliness",
    "KidFriendly",
    "PetFriendly",
    "NoiseLevel",
    "Shedding"
]

encoders = {}

# Clean data and fit LabelEncoders
for column in feature_columns:
    encoder = LabelEncoder()
    if column in data.columns:
        data[column] = data[column].fillna(
            "No Preference").astype(str).str.strip()
    else:
        data[column] = "No Preference"

    data[column] = encoder.fit_transform(data[column])
    encoders[column] = encoder

X = data[feature_columns]

# Fit NearestNeighbors model using Cosine distance metric
model = NearestNeighbors(n_neighbors=50, metric="cosine")
model.fit(X)

# Save binary artifacts
joblib.dump(model, os.path.join(BASE_DIR, "../model.pkl"))
joblib.dump(encoders, os.path.join(BASE_DIR, "../encoders.pkl"))
joblib.dump(original_data, os.path.join(BASE_DIR, "../original_data.pkl"))
joblib.dump(feature_columns, os.path.join(BASE_DIR, "../feature_columns.pkl"))

print("✅ Model trained successfully across 13 features (including Friendliness) using Cosine Metric!")
