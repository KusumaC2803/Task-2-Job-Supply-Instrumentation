import pandas as pd
import os

INPUT_FILE = "data/raw/Indian_Job_Market_Dataset_2025.csv"
OUTPUT_DIR = "data/processed"
OUTPUT_FILE = f"{OUTPUT_DIR}/jobs_cleaned.csv"


def clean_data():

    print("Reading dataset...")

    df = pd.read_csv(INPUT_FILE)

    original_rows = len(df)

    print(f"Original rows: {original_rows}")

    # Remove exact duplicate rows
    exact_duplicates = df.duplicated().sum()
    df = df.drop_duplicates()

    print(f"Exact duplicates removed: {exact_duplicates}")

    # Check duplicate job IDs
    duplicate_job_ids = df["jobId"].duplicated().sum()

    print(f"Duplicate job IDs found: {duplicate_job_ids}")

    # Keep the first record for each job ID
    df = df.drop_duplicates(subset="jobId", keep="first")

    # Clean company names
    df["companyName"] = df["companyName"].fillna("Unknown Company")
    df["companyName"] = df["companyName"].astype(str).str.strip()

    # Clean job titles
    df["title"] = df["title"].astype(str).str.strip()

    # Clean locations
    df["location"] = df["location"].astype(str).str.strip()

    # Clean skills
    df["tagsAndSkills"] = df["tagsAndSkills"].fillna("")
    df["tagsAndSkills"] = (
        df["tagsAndSkills"]
        .astype(str)
        .str.strip()
    )

    # Remove unnecessary HTML from job descriptions
    df["jobDescription"] = (
        df["jobDescription"]
        .fillna("")
        .astype(str)
        .str.replace(r"<[^>]+>", " ", regex=True)
        .str.replace(r"\s+", " ", regex=True)
        .str.strip()
    )

    # Convert numeric columns
    numeric_columns = [
        "minimumSalary",
        "maximumSalary",
        "minimumExperience",
        "maximumExperience",
        "ReviewsCount",
        "AggregateRating"
    ]

    for column in numeric_columns:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    # Create processed folder
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # Save cleaned dataset
    df.to_csv(
        OUTPUT_FILE,
        index=False,
        encoding="utf-8-sig"
    )

    print("\n--- CLEANING SUMMARY ---")
    print(f"Original rows: {original_rows}")
    print(f"Final rows: {len(df)}")
    print(f"Rows removed: {original_rows - len(df)}")
    print(f"Unique job IDs: {df['jobId'].nunique()}")
    print(f"Unique companies: {df['companyName'].nunique()}")
    print(f"Jobs with skills: {(df['tagsAndSkills'] != '').sum()}")
    print(f"Jobs without skills: {(df['tagsAndSkills'] == '').sum()}")

    print(f"\nCleaned dataset saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    clean_data()