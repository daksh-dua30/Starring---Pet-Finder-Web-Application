import pandas as pd
# Read the Kaggle dataset
pets = pd.read_csv("data/train.csv")

# Read breed labels
breeds = pd.read_csv("data/BreedLabels.csv")


pets["Type"] = pets["Type"].replace({

    1: "Dog",
    2: "Cat"

})

pets["Gender"] = pets["Gender"].replace({

    1: "Male",
    2: "Female",
    3: "Mixed"

})

# Convert Vaccinated
pets["Vaccinated"] = pets["Vaccinated"].replace({
    1: "Yes",
    2: "No",
    3: "Not Sure"
})

# Convert Sterilized
pets["Sterilized"] = pets["Sterilized"].replace({
    1: "Yes",
    2: "No",
    3: "Not Sure"
})

# Convert Health
pets["Health"] = pets["Health"].replace({
    1: "Healthy",
    2: "Minor Injury",
    3: "Serious Injury",
    0: "Unknown"
})

# Convert Size
pets["MaturitySize"] = pets["MaturitySize"].replace({
    1: "Small",
    2: "Medium",
    3: "Large",
    4: "Extra Large",
    0: "Unknown"
})

# Convert Fur Length
pets["FurLength"] = pets["FurLength"].replace({
    1: "Short",
    2: "Medium",
    3: "Long",
    0: "Unknown"
})

breed_dict = dict(

    zip(

        breeds["BreedID"],

        breeds["BreedName"]

    )

)
pets["Breed1"] = pets["Breed1"].map(breed_dict)
print(

    pets[["Type", "Breed1", "Gender"]].head()

)

# print(pets.columns.tolist())

columns_to_remove = [

    "Breed2",
    "Color2",
    "Color3",
    "Quantity",
    "RescuerID",
    "VideoAmt",
    "AdoptionSpeed"

]

pets = pets.drop(columns=columns_to_remove)


pets = pets.rename(columns={

    "Breed1": "Breed",
    "Age": "AgeMonths",
    "Fee": "AdoptionFee",
    "MaturitySize": "Size"

})
print(pets.columns.tolist())


pets["ImagePath"] = "assets/train_images/" + pets["PetID"] + "-1.jpg"
print(pets[["PetID", "ImagePath"]].head())

pets.to_csv("data/pets.csv", index=False)

print("Cleaned dataset saved successfully!")
