import sqlite3

DB_PATH = "data/jobs.db"

connection = sqlite3.connect(DB_PATH)
cursor = connection.cursor()

tables = [
    "companies",
    "jobs",
    "job_skills",
    "job_events"
]

print("\n--- DATABASE CHECK ---")

for table in tables:

    cursor.execute(
        f"SELECT COUNT(*) FROM {table}"
    )

    count = cursor.fetchone()[0]

    print(f"{table}: {count} rows")


print("\n--- SAMPLE JOBS ---")

cursor.execute("""
SELECT
    job_id,
    job_title,
    company_id,
    location,
    status
FROM jobs
LIMIT 5
""")

for row in cursor.fetchall():
    print(row)


print("\n--- SAMPLE SKILLS ---")

cursor.execute("""
SELECT
    job_id,
    skill_name
FROM job_skills
LIMIT 15
""")

for row in cursor.fetchall():
    print(row)


connection.close()