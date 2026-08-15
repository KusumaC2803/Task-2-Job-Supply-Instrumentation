import sqlite3
import pandas as pd
import re

DB_PATH = "data/jobs.db"
INPUT_FILE = "data/processed/jobs_cleaned.csv"


def clean_skill(skill):
    """
    Clean and standardize a skill name.
    """

    skill = str(skill).strip()

    # Remove extra spaces
    skill = re.sub(r"\s+", " ", skill)

    # Convert skill names to lowercase
    skill = skill.lower()

    return skill


def load_data():

    print("Reading cleaned dataset...")

    df = pd.read_csv(INPUT_FILE)

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    # --------------------------------
    # Load companies
    # --------------------------------

    print("Loading companies...")

    companies = df[
        ["companyId", "companyName"]
    ].drop_duplicates()

    company_count = 0

    for _, row in companies.iterrows():

        if pd.isna(row["companyId"]):
            continue

        company_id = str(row["companyId"]).strip()

        company_name = str(
            row["companyName"]
        ).strip()

        if not company_name:
            company_name = "Unknown Company"

        cursor.execute("""
        INSERT OR IGNORE INTO companies
        (
            company_id,
            company_name
        )
        VALUES (?, ?)
        """, (
            company_id,
            company_name
        ))

        company_count += 1

    # --------------------------------
    # Load jobs
    # --------------------------------

    print("Loading jobs...")

    job_count = 0

    for _, row in df.iterrows():

        if pd.isna(row["jobId"]):
            continue

        if pd.isna(row["companyId"]):
            continue

        job_id = str(row["jobId"]).strip()
        company_id = str(row["companyId"]).strip()

        job_title = str(
            row["title"]
        ).strip()

        location = str(
            row["location"]
        ).strip()

        description = str(
            row["jobDescription"]
        ).strip()

        posted_at = str(
            row["jobUploaded"]
        ).strip()

        cursor.execute("""
        INSERT OR IGNORE INTO jobs
        (
            job_id,
            company_id,
            job_title,
            description,
            location,
            status,
            posted_at,
            source
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            job_id,
            company_id,
            job_title,
            description,
            location,
            "active",
            posted_at,
            "Indian Job Market Dataset"
        ))

        job_count += 1

    connection.commit()

    # --------------------------------
    # Load skills
    # --------------------------------

    print("Loading and normalizing skills...")

    skill_count = 0

    for _, row in df.iterrows():

        if pd.isna(row["jobId"]):
            continue

        if pd.isna(row["tagsAndSkills"]):
            continue

        job_id = str(
            row["jobId"]
        ).strip()

        skills = str(
            row["tagsAndSkills"]
        ).split(",")

        # Prevent duplicate skills within one job
        seen_skills = set()

        for skill in skills:

            skill_name = clean_skill(skill)

            if not skill_name:
                continue

            if skill_name in seen_skills:
                continue

            seen_skills.add(skill_name)

            cursor.execute("""
            INSERT INTO job_skills
            (
                job_id,
                skill_name,
                skill_level,
                source
            )
            VALUES (?, ?, ?, ?)
            """, (
                job_id,
                skill_name,
                None,
                "Indian Job Market Dataset"
            ))

            skill_count += 1

    connection.commit()
    connection.close()

    # --------------------------------
    # Summary
    # --------------------------------

    print("\n==============================")
    print("DATA LOADING COMPLETED")
    print("==============================")

    print(
        f"Companies processed : {company_count}"
    )

    print(
        f"Jobs processed      : {job_count}"
    )

    print(
        f"Skills processed    : {skill_count}"
    )

    print("==============================")


if __name__ == "__main__":
    load_data()