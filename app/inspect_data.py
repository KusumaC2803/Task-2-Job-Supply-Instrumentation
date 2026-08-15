import pandas as pd

file_path = "data/raw/Indian_Job_Market_Dataset_2025.csv"

df = pd.read_csv(file_path)

print("\n--- DATASET SHAPE ---")
print(df.shape)

print("\n--- COLUMNS ---")
for column in df.columns:
    print(column)

print("\n--- FIRST 5 ROWS ---")
print(df.head())

print("\n--- MISSING VALUES ---")
print(df.isnull().sum())

print("\n--- DUPLICATE ROWS ---")
print(df.duplicated().sum())

print("\n--- DUPLICATE JOB IDs ---")
print(df["jobId"].duplicated().sum())

print("\n--- UNIQUE COMPANIES ---")
print(df["companyName"].nunique())

print("\n--- UNIQUE JOB TITLES ---")
print(df["title"].nunique())

print("\n--- SAMPLE SKILLS ---")
print(df["tagsAndSkills"].dropna().head(10).to_string(index=False))