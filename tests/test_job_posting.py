import sqlite3


DB_PATH = "data/jobs.db"


def test_database_connection():

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("""
    SELECT name
    FROM sqlite_master
    WHERE type = 'table'
    """)

    tables = {
        row[0]
        for row in cursor.fetchall()
    }

    required_tables = {
        "companies",
        "jobs",
        "job_skills",
        "job_events"
    }

    assert required_tables.issubset(tables)

    connection.close()


def test_job_ids_are_unique():

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("""
    SELECT job_id, COUNT(*)
    FROM jobs
    GROUP BY job_id
    HAVING COUNT(*) > 1
    """)

    duplicates = cursor.fetchall()

    assert len(duplicates) == 0

    connection.close()


def test_skill_thresholds_are_valid():

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("""
    SELECT COUNT(*)
    FROM job_skills
    WHERE skill_level IS NOT NULL
      AND (
          skill_level < 1
          OR skill_level > 100
      )
    """)

    invalid_count = cursor.fetchone()[0]

    assert invalid_count == 0

    connection.close()


def test_successful_job_events_have_job_ids():

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("""
    SELECT COUNT(*)
    FROM job_events
    WHERE event_name = 'job_posted'
      AND status = 'success'
      AND (
          job_id IS NULL
          OR job_id = ''
      )
    """)

    invalid_events = cursor.fetchone()[0]

    assert invalid_events == 0

    connection.close()


def test_successful_events_match_jobs():

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("""
    SELECT COUNT(*)
    FROM job_events e
    LEFT JOIN jobs j
        ON e.job_id = j.job_id
    WHERE e.event_name = 'job_posted'
      AND e.status = 'success'
      AND j.job_id IS NULL
    """)

    unmatched_events = cursor.fetchone()[0]

    assert unmatched_events == 0

    connection.close()