import streamlit as st
import sqlite3
from datetime import datetime
import uuid
import pandas as pd


DB_PATH = "data/deploy_jobs.db"


# ---------------------------------
# Database connection
# ---------------------------------

def get_connection():
    return sqlite3.connect(DB_PATH)


# ---------------------------------
# Get companies from database
# ---------------------------------

def get_companies():

    connection = get_connection()

    companies = pd.read_sql_query("""
        SELECT
            company_id,
            company_name
        FROM companies
        WHERE company_name IS NOT NULL
          AND TRIM(company_name) != ''
        ORDER BY company_name
    """, connection)

    connection.close()

    return companies


# ---------------------------------
# Save a new job
# ---------------------------------

def save_job(
    company_id,
    job_title,
    location,
    selected_skills,
    thresholds
):

    connection = get_connection()
    cursor = connection.cursor()

    # Generate a unique application job ID
    job_id = f"APP-{uuid.uuid4().hex[:8]}"

    current_time = datetime.now().isoformat()

    # Save the job
    cursor.execute("""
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
    """, (
        job_id,
        company_id,
        job_title,
        "",
        location,
        "active",
        current_time,
        "application"
    ))

    # Save required skills and thresholds
    for skill in selected_skills:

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
            skill.lower(),
            thresholds[skill],
            "application"
        ))

    # Create job_posted event
    cursor.execute("""
    INSERT INTO job_events
    (
        event_name,
        job_id,
        company_id,
        event_time,
        status,
        source
    )
    VALUES (?, ?, ?, ?, ?, ?)
    """, (
        "job_posted",
        job_id,
        company_id,
        current_time,
        "success",
        "application"
    ))

    connection.commit()
    connection.close()

    return job_id


# ---------------------------------
# Dashboard data
# ---------------------------------

def get_dashboard_data():

    connection = get_connection()

    total_jobs = pd.read_sql_query("""
        SELECT COUNT(DISTINCT job_id) AS value
        FROM jobs
    """, connection).iloc[0]["value"]

    active_jobs = pd.read_sql_query("""
        SELECT COUNT(DISTINCT job_id) AS value
        FROM jobs
        WHERE status = 'active'
    """, connection).iloc[0]["value"]

    instrumented_jobs = pd.read_sql_query("""
        SELECT COUNT(DISTINCT job_id) AS value
        FROM job_events
        WHERE event_name = 'job_posted'
          AND status = 'success'
          AND event_time >= datetime('now', '-7 days')
    """, connection).iloc[0]["value"]

    company_count = pd.read_sql_query("""
        SELECT COUNT(DISTINCT company_id) AS value
        FROM companies
    """, connection).iloc[0]["value"]

    top_skills = pd.read_sql_query("""
        SELECT
            skill_name,
            COUNT(DISTINCT job_id) AS job_count
        FROM job_skills
        GROUP BY skill_name
        ORDER BY job_count DESC
        LIMIT 10
    """, connection)

    top_companies = pd.read_sql_query("""
        SELECT
            c.company_name,
            COUNT(DISTINCT j.job_id) AS job_count
        FROM companies c
        JOIN jobs j
            ON c.company_id = j.company_id
        GROUP BY c.company_id, c.company_name
        ORDER BY job_count DESC
        LIMIT 10
    """, connection)

    thresholds = pd.read_sql_query("""
        SELECT
            CASE
                WHEN skill_level BETWEEN 1 AND 20 THEN 'L1-L20'
                WHEN skill_level BETWEEN 21 AND 40 THEN 'L21-L40'
                WHEN skill_level BETWEEN 41 AND 60 THEN 'L41-L60'
                WHEN skill_level BETWEEN 61 AND 80 THEN 'L61-L80'
                WHEN skill_level BETWEEN 81 AND 100 THEN 'L81-L100'
            END AS threshold_range,
            COUNT(*) AS requirement_count
        FROM job_skills
        WHERE skill_level IS NOT NULL
        GROUP BY threshold_range
        ORDER BY
            CASE
                WHEN threshold_range = 'L1-L20' THEN 1
                WHEN threshold_range = 'L21-L40' THEN 2
                WHEN threshold_range = 'L41-L60' THEN 3
                WHEN threshold_range = 'L61-L80' THEN 4
                WHEN threshold_range = 'L81-L100' THEN 5
            END
    """, connection)

    # Data quality checks

    duplicate_jobs = pd.read_sql_query("""
        SELECT COUNT(*) AS value
        FROM (
            SELECT job_id
            FROM jobs
            GROUP BY job_id
            HAVING COUNT(*) > 1
        )
    """, connection).iloc[0]["value"]

    missing_job_ids = pd.read_sql_query("""
        SELECT COUNT(*) AS value
        FROM jobs
        WHERE job_id IS NULL
           OR TRIM(job_id) = ''
    """, connection).iloc[0]["value"]

    latest_event = pd.read_sql_query("""
        SELECT MAX(event_time) AS latest_event
        FROM job_events
        WHERE event_name = 'job_posted'
          AND status = 'success'
    """, connection).iloc[0]["latest_event"]

    connection.close()

    return (
        total_jobs,
        active_jobs,
        instrumented_jobs,
        company_count,
        top_skills,
        top_companies,
        thresholds,
        duplicate_jobs,
        missing_job_ids,
        latest_event
    )


# ---------------------------------
# Streamlit settings
# ---------------------------------

st.set_page_config(
    page_title="PlaceMux Job Supply",
    page_icon="💼",
    layout="wide"
)


# ---------------------------------
# Page title
# ---------------------------------

st.title("💼 PlaceMux — Job Supply")

st.caption(
    "Job posting, skill thresholds and supply-side instrumentation"
)


# ---------------------------------
# Tabs
# ---------------------------------

post_tab, dashboard_tab = st.tabs([
    "Post a Job",
    "Job Supply Dashboard"
])


# =================================
# POST JOB TAB
# =================================

with post_tab:

    st.header("Post a Job")

    st.write(
        "Select a company and define the minimum skill "
        "level required for each skill from L1 to L100."
    )

    # ---------------------------------
    # Company selection
    # ---------------------------------

    companies = get_companies()

    if companies.empty:

        st.error(
            "No companies are available in the database."
        )

        st.stop()

    company_options = {
        f"{row['company_name']} ({row['company_id']})":
        row["company_id"]
        for _, row in companies.iterrows()
    }

    selected_company = st.selectbox(
        "Company",
        list(company_options.keys())
    )

    company_id = company_options[selected_company]

    # ---------------------------------
    # Job details
    # ---------------------------------

    job_title = st.text_input(
        "Job Title",
        placeholder="Example: Data Analyst"
    )

    location = st.text_input(
        "Location",
        placeholder="Example: Bengaluru"
    )

    # ---------------------------------
    # Skills
    # ---------------------------------

    available_skills = [
        "Python",
        "SQL",
        "Excel",
        "Power BI",
        "Tableau",
        "Java",
        "JavaScript",
        "React",
        "Django",
        "Machine Learning",
        "Statistics"
    ]

    selected_skills = st.multiselect(
        "Required Skills",
        available_skills
    )

    # ---------------------------------
    # Skill thresholds
    # ---------------------------------

    thresholds = {}

    if selected_skills:

        st.subheader("Skill Thresholds")

        for skill in selected_skills:

            thresholds[skill] = st.slider(
                f"{skill} minimum level",
                min_value=1,
                max_value=100,
                value=50
            )

    # ---------------------------------
    # Post job
    # ---------------------------------

    if st.button("Post Job"):

        if not job_title.strip():

            st.error(
                "Please enter a job title."
            )

        elif not location.strip():

            st.error(
                "Please enter a location."
            )

        elif not selected_skills:

            st.error(
                "Please select at least one skill."
            )

        else:

            job_id = save_job(
                company_id,
                job_title,
                location,
                selected_skills,
                thresholds
            )

            st.success(
                f"Job posted successfully — {job_id}"
            )

            st.write("### Posted Job")

            st.write(
                f"**Company:** {selected_company}"
            )

            st.write(
                f"**Job Title:** {job_title}"
            )

            st.write(
                f"**Location:** {location}"
            )

            st.write("**Skill Requirements:**")

            for skill in selected_skills:

                st.write(
                    f"- {skill}: L{thresholds[skill]}"
                )

            st.info(
                "job_posted event recorded successfully."
            )


# =================================
# DASHBOARD TAB
# =================================

with dashboard_tab:

    st.header("Job Supply Dashboard")

    (
        total_jobs,
        active_jobs,
        instrumented_jobs,
        company_count,
        top_skills,
        top_companies,
        thresholds,
        duplicate_jobs,
        missing_job_ids,
        latest_event
    ) = get_dashboard_data()

    # ---------------------------------
    # KPI cards
    # ---------------------------------

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Job Records",
        f"{int(total_jobs):,}"
    )

    col2.metric(
        "Active Records",
        f"{int(active_jobs):,}"
    )

    col3.metric(
        "Instrumented Jobs — 7 Days",
        f"{int(instrumented_jobs):,}"
    )

    col4.metric(
        "Companies",
        f"{int(company_count):,}"
    )

    st.divider()

    # ---------------------------------
    # Top skills
    # ---------------------------------

    st.subheader("Top Required Skills")

    if not top_skills.empty:

        st.bar_chart(
            top_skills.set_index(
                "skill_name"
            )["job_count"]
        )

    else:

        st.info(
            "No skill data available."
        )

    # ---------------------------------
    # Top companies
    # ---------------------------------

    st.subheader(
        "Top Companies by Job Supply"
    )

    if not top_companies.empty:

        st.dataframe(
            top_companies,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info(
            "No company data available."
        )

    # ---------------------------------
    # Skill threshold distribution
    # ---------------------------------

    st.subheader(
        "Skill Threshold Distribution"
    )

    if not thresholds.empty:

        st.bar_chart(
            thresholds.set_index(
                "threshold_range"
            )["requirement_count"]
        )

    else:

        st.info(
            "No L1-L100 threshold data available yet."
        )

    # ---------------------------------
    # Data quality
    # ---------------------------------

    st.subheader("Data Quality")

    quality_col1, quality_col2, quality_col3 = st.columns(3)

    if duplicate_jobs == 0:

        quality_col1.success(
            "✓ Duplicate job IDs: 0"
        )

    else:

        quality_col1.warning(
            f"Duplicate job IDs: {duplicate_jobs}"
        )

    if missing_job_ids == 0:

        quality_col2.success(
            "✓ Missing job IDs: 0"
        )

    else:

        quality_col2.warning(
            f"Missing job IDs: {missing_job_ids}"
        )

    if latest_event:

        quality_col3.success(
            f"✓ Latest event: {latest_event}"
        )

    else:

        quality_col3.info(
            "No job events recorded yet."
        )

    st.caption(
        "Historical job records come from the Indian Job Market Dataset. "
        "Application-posted jobs generate persisted job_posted events "
        "and L1-L100 skill thresholds."
    )