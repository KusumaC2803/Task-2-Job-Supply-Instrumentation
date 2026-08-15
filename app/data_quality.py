import sqlite3
from datetime import datetime


DB_PATH = "data/jobs.db"


def run_quality_checks():

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    print("\n==============================")
    print("DATA QUALITY CHECK")
    print("==============================")

    # ---------------------------------
    # 1. Total jobs
    # ---------------------------------

    cursor.execute("""
    SELECT COUNT(*)
    FROM jobs
    """)

    total_jobs = cursor.fetchone()[0]

    print(f"\nTotal jobs: {total_jobs}")


    # ---------------------------------
    # 2. Missing job IDs
    # ---------------------------------

    cursor.execute("""
    SELECT COUNT(*)
    FROM jobs
    WHERE job_id IS NULL
       OR TRIM(job_id) = ''
    """)

    missing_job_ids = cursor.fetchone()[0]

    print(
        f"Missing job IDs: {missing_job_ids}"
    )


    # ---------------------------------
    # 3. Duplicate job IDs
    # ---------------------------------

    cursor.execute("""
    SELECT COUNT(*)
    FROM (
        SELECT job_id
        FROM jobs
        GROUP BY job_id
        HAVING COUNT(*) > 1
    )
    """)

    duplicate_job_ids = cursor.fetchone()[0]

    print(
        f"Duplicate job IDs: {duplicate_job_ids}"
    )


    # ---------------------------------
    # 4. Jobs without company
    # ---------------------------------

    cursor.execute("""
    SELECT COUNT(*)
    FROM jobs j
    LEFT JOIN companies c
        ON j.company_id = c.company_id
    WHERE c.company_id IS NULL
    """)

    jobs_without_company = cursor.fetchone()[0]

    print(
        f"Jobs without matching company: "
        f"{jobs_without_company}"
    )


    # ---------------------------------
    # 5. Invalid skill thresholds
    # ---------------------------------

    cursor.execute("""
    SELECT COUNT(*)
    FROM job_skills
    WHERE skill_level IS NOT NULL
      AND (
          skill_level < 1
          OR skill_level > 100
      )
    """)

    invalid_thresholds = cursor.fetchone()[0]

    print(
        f"Invalid skill thresholds: "
        f"{invalid_thresholds}"
    )


    # ---------------------------------
    # 6. Jobs without skills
    # ---------------------------------

    cursor.execute("""
    SELECT COUNT(*)
    FROM jobs j
    LEFT JOIN job_skills js
        ON j.job_id = js.job_id
    WHERE js.job_id IS NULL
    """)

    jobs_without_skills = cursor.fetchone()[0]

    print(
        f"Jobs without skills: "
        f"{jobs_without_skills}"
    )


    # ---------------------------------
    # 7. Job events
    # ---------------------------------

    cursor.execute("""
    SELECT COUNT(*)
    FROM job_events
    WHERE event_name = 'job_posted'
    AND status = 'success'
    """)

    successful_events = cursor.fetchone()[0]

    print(
        f"Successful job_posted events: "
        f"{successful_events}"
    )


    # ---------------------------------
    # 8. Latest event
    # ---------------------------------

    cursor.execute("""
    SELECT MAX(event_time)
    FROM job_events
    WHERE event_name = 'job_posted'
    AND status = 'success'
    """)

    latest_event = cursor.fetchone()[0]

    print(
        f"Latest successful event: "
        f"{latest_event}"
    )


    # ---------------------------------
    # 9. Event freshness
    # ---------------------------------

    if latest_event:

        try:

            latest_time = datetime.fromisoformat(
                latest_event
            )

            now = datetime.now()

            age_minutes = (
                now - latest_time
            ).total_seconds() / 60

            print(
                f"Event age: "
                f"{age_minutes:.1f} minutes"
            )

            if age_minutes <= 60:

                print(
                    "Freshness status: HEALTHY"
                )

            elif age_minutes <= 1440:

                print(
                    "Freshness status: WARNING"
                )

            else:

                print(
                    "Freshness status: STALE"
                )

        except ValueError:

            print(
                "Freshness status: "
                "Could not parse event time"
            )

    else:

        print(
            "Freshness status: "
            "NO EVENTS"
        )


    # ---------------------------------
    # Final summary
    # ---------------------------------

    print("\n--- SUMMARY ---")

    problems = 0

    if missing_job_ids > 0:
        problems += 1

    if duplicate_job_ids > 0:
        problems += 1

    if jobs_without_company > 0:
        problems += 1

    if invalid_thresholds > 0:
        problems += 1

    print(
        f"Quality issues found: {problems}"
    )

    if problems == 0:

        print(
            "Overall status: HEALTHY"
        )

    else:

        print(
            "Overall status: CHECK REQUIRED"
        )

    print("\n==============================")

    connection.close()


if __name__ == "__main__":
    run_quality_checks()