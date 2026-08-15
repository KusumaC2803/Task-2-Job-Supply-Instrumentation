import sqlite3
import os

SOURCE_DB = "data/jobs.db"
DEPLOY_DB = "data/deploy_jobs.db"

if not os.path.exists(SOURCE_DB):
    print("Local jobs.db was not found.")
    raise SystemExit(1)

# Remove old deployment database
if os.path.exists(DEPLOY_DB):
    os.remove(DEPLOY_DB)

source = sqlite3.connect(SOURCE_DB)
target = sqlite3.connect(DEPLOY_DB)

source_cursor = source.cursor()
target_cursor = target.cursor()

# ---------------------------------
# Create tables
# ---------------------------------

target_cursor.executescript("""
CREATE TABLE companies (
    company_id TEXT PRIMARY KEY,
    company_name TEXT,
    created_at TEXT
);

CREATE TABLE jobs (
    job_id TEXT PRIMARY KEY,
    company_id TEXT,
    job_title TEXT,
    description TEXT,
    location TEXT,
    status TEXT,
    posted_at TEXT,
    source TEXT
);

CREATE TABLE job_skills (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    job_id TEXT,
    skill_name TEXT,
    skill_level INTEGER,
    source TEXT
);

CREATE TABLE job_events (
    event_id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_name TEXT,
    job_id TEXT,
    company_id TEXT,
    event_time TEXT,
    status TEXT,
    source TEXT
);
""")

# ---------------------------------
# Copy companies
# ---------------------------------

source_cursor.execute("""
SELECT company_id, company_name, created_at
FROM companies
ORDER BY company_name
LIMIT 1000
""")

companies = source_cursor.fetchall()

target_cursor.executemany("""
INSERT INTO companies
(company_id, company_name, created_at)
VALUES (?, ?, ?)
""", companies)

# ---------------------------------
# Copy jobs belonging to companies
# ---------------------------------

company_ids = [row[0] for row in companies]

placeholders = ",".join("?" * len(company_ids))

query = f"""
SELECT
    job_id,
    company_id,
    job_title,
    description,
    location,
    status,
    posted_at,
    source
FROM jobs
WHERE company_id IN ({placeholders})
LIMIT 5000
"""

source_cursor.execute(query, company_ids)

jobs = source_cursor.fetchall()

target_cursor.executemany("""
INSERT INTO jobs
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
""", jobs)

# ---------------------------------
# Copy skills belonging to selected jobs
# ---------------------------------

job_ids = [row[0] for row in jobs]

if job_ids:

    placeholders = ",".join("?" * len(job_ids))

    query = f"""
    SELECT
        job_id,
        skill_name,
        skill_level,
        source
    FROM job_skills
    WHERE job_id IN ({placeholders})
    """

    source_cursor.execute(query, job_ids)

    skills = source_cursor.fetchall()

    target_cursor.executemany("""
    INSERT INTO job_skills
    (
        job_id,
        skill_name,
        skill_level,
        source
    )
    VALUES (?, ?, ?, ?)
    """, skills)

# ---------------------------------
# Add one demonstration event
# ---------------------------------

target_cursor.execute("""
SELECT
    job_id,
    company_id
FROM jobs
LIMIT 1
""")

sample_job = target_cursor.fetchone()

if sample_job:

    target_cursor.execute("""
    INSERT INTO job_events
    (
        event_name,
        job_id,
        company_id,
        event_time,
        status,
        source
    )
    VALUES (?, ?, ?, datetime('now'), ?, ?)
    """, (
        "job_posted",
        sample_job[0],
        sample_job[1],
        "success",
        "deployment_demo"
    ))

target.commit()

source.close()
target.close()

print("Deployment database created successfully.")

print(f"Companies copied: {len(companies)}")
print(f"Jobs copied: {len(jobs)}")

if job_ids:
    print(f"Skills copied: {len(skills)}")

print(f"Created: {DEPLOY_DB}")