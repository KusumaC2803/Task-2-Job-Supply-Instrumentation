import sqlite3
import pandas as pd

DB_PATH = "data/jobs.db"


def run_query(query):
    connection = sqlite3.connect(DB_PATH)
    result = pd.read_sql_query(query, connection)
    connection.close()
    return result


print("\n--- TOTAL JOBS ---")

query = """
SELECT COUNT(DISTINCT job_id) AS total_jobs
FROM jobs;
"""

print(run_query(query))


print("\n--- ACTIVE JOBS ---")

query = """
SELECT COUNT(DISTINCT job_id) AS active_jobs
FROM jobs
WHERE status = 'active';
"""

print(run_query(query))


print("\n--- JOBS POSTED THIS WEEK ---")

query = """
SELECT COUNT(DISTINCT job_id) AS jobs_posted_this_week
FROM job_events
WHERE event_name = 'job_posted'
AND status = 'success'
AND event_time >= datetime('now', '-7 days');
"""

print(run_query(query))


print("\n--- TOP SKILLS ---")

query = """
SELECT
    skill_name,
    COUNT(DISTINCT job_id) AS job_count
FROM job_skills
GROUP BY skill_name
ORDER BY job_count DESC
LIMIT 10;
"""

print(run_query(query))


print("\n--- TOP COMPANIES ---")

query = """
SELECT
    c.company_name,
    COUNT(DISTINCT j.job_id) AS job_count
FROM companies c
JOIN jobs j
    ON c.company_id = j.company_id
GROUP BY c.company_id, c.company_name
ORDER BY job_count DESC
LIMIT 10;
"""

print(run_query(query))


print("\n--- SKILL THRESHOLDS ---")

query = """
SELECT
    skill_name,
    skill_level,
    COUNT(*) AS requirement_count
FROM job_skills
WHERE skill_level IS NOT NULL
GROUP BY skill_name, skill_level
ORDER BY skill_level DESC;
"""

print(run_query(query))