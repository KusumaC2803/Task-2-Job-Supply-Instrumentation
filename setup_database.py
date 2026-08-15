import sqlite3
import os

DB_PATH = "data/jobs.db"


def create_database():

    os.makedirs("data", exist_ok=True)

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    # Companies table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS companies (
        company_id TEXT PRIMARY KEY,
        company_name TEXT NOT NULL,
        created_at TEXT
    )
    """)

    # Jobs table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS jobs (
        job_id TEXT PRIMARY KEY,
        company_id TEXT NOT NULL,
        job_title TEXT NOT NULL,
        description TEXT,
        location TEXT,
        status TEXT NOT NULL,
        posted_at TEXT,
        source TEXT,
        FOREIGN KEY (company_id) REFERENCES companies(company_id)
    )
    """)

    # Skills required for each job
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS job_skills (
        job_skill_id INTEGER PRIMARY KEY AUTOINCREMENT,
        job_id TEXT NOT NULL,
        skill_name TEXT NOT NULL,
        skill_level INTEGER,
        source TEXT,
        FOREIGN KEY (job_id) REFERENCES jobs(job_id)
    )
    """)

    # Job events for analytics
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS job_events (
        event_id INTEGER PRIMARY KEY AUTOINCREMENT,
        event_name TEXT NOT NULL,
        job_id TEXT NOT NULL,
        company_id TEXT NOT NULL,
        event_time TEXT NOT NULL,
        status TEXT NOT NULL,
        source TEXT,
        FOREIGN KEY (job_id) REFERENCES jobs(job_id),
        FOREIGN KEY (company_id) REFERENCES companies(company_id)
    )
    """)

    connection.commit()
    connection.close()

    print("Database tables created successfully.")


if __name__ == "__main__":
    create_database()