import sqlite3
import os
import pandas as pd

BASE_DIR = os.path.dirname(__file__)
CSV_PATH = os.path.abspath(os.path.join(BASE_DIR, "../data/pets.csv"))
DB_PATH = os.path.abspath(os.path.join(BASE_DIR, "../database/users.db"))

print(f"[+] Reading production records from: {CSV_PATH}")
print(f"[+] Connecting to master database file at: {DB_PATH}")

if not os.path.exists(CSV_PATH):
    print(f"[-] CRITICAL error: {CSV_PATH} not found. Clean data first!")
    exit(1)

# Read clean data
df = pd.read_csv(CSV_PATH)

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# 1. Re-create structured pets schema table matching all properties cleanly
cursor.execute('DROP TABLE IF EXISTS pets')
cursor.execute('''
CREATE TABLE pets (
    PetID TEXT PRIMARY KEY,
    Name TEXT,
    Type TEXT,
    Breed TEXT,
    Gender TEXT,
    AgeMonths TEXT,
    ApartmentFriendly TEXT,
    NoiseLevel TEXT,
    EnergyLevel TEXT,
    Shedding TEXT,
    Grooming TEXT,
    BeginnerFriendly TEXT,
    KidFriendly TEXT,
    Friendliness TEXT,
    Vaccinated TEXT,
    Dewormed TEXT,
    Health TEXT,
    AdoptionFee TEXT,
    ImagePath TEXT,
    Description TEXT,
    AgeGroup TEXT
)
''')

# Fill NaN descriptions or empty properties cleanly
df['Name'] = df['Name'].fillna('Unnamed Companion')
df['Breed'] = df['Breed'].fillna('Mixed Breed')
df['Description'] = df['Description'].fillna('No description provided yet.')
df['AdoptionFee'] = df['AdoptionFee'].fillna(0).astype(str)

# 2. Iterate and pipe into SQLite framework
records = []
for _, row in df.iterrows():
    records.append((
        str(row.get('PetID', '')),
        str(row.get('Name', 'Unnamed Companion')),
        str(row.get('Type', 'Dog')),
        str(row.get('Breed', 'Mixed Breed')),
        str(row.get('Gender', 'Male')),
        str(row.get('AgeMonths', '0')),
        str(row.get('ApartmentFriendly', 'Yes')),
        str(row.get('NoiseLevel', 'Medium')),
        str(row.get('EnergyLevel', 'Medium')),
        str(row.get('Shedding', 'Medium')),
        str(row.get('Grooming', 'Medium')),
        str(row.get('BeginnerFriendly', 'Yes')),
        str(row.get('KidFriendly', 'Yes')),
        str(row.get('Friendliness', 'Medium')),
        str(row.get('Vaccinated', 'Yes')),
        str(row.get('Dewormed', 'Yes')),
        str(row.get('Health', 'Healthy')),
        str(row.get('AdoptionFee', '0')),
        str(row.get('ImagePath', '')),
        str(row.get('Description', '')),
        str(row.get('AgeGroup', 'Adult'))
    ))

cursor.executemany('''
INSERT OR REPLACE INTO pets VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
''', records)

conn.commit()
print(
    f"[+] Success! Populated database table 'pets' with {len(records)} active entries.")
conn.close()
