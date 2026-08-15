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
# Company Funnel - Task 3
# ---------------------------------

def get_company_funnel():

    connection = get_connection()

    funnel = pd.read_sql_query("""
        WITH company_metrics AS (
            SELECT
                COUNT(DISTINCT c.company_id) AS total_companies,
                COUNT(DISTINCT j.company_id) AS companies_with_jobs
            FROM companies c
            LEFT JOIN jobs j
                ON c.company_id = j.company_id
        ),

        job_metrics AS (
            SELECT
                COUNT(DISTINCT job_id) AS total_jobs,
                COUNT(DISTINCT CASE
                    WHEN status = 'active' THEN job_id
                END) AS active_jobs
            FROM jobs
        ),

        event_metrics AS (
            SELECT
                COUNT(DISTINCT CASE
                    WHEN event_name = 'job_posted'
                     AND status = 'success'
                    THEN job_id
                END) AS instrumented_job_posts
            FROM job_events
        )

        SELECT
            cm.total_companies,
            cm.companies_with_jobs,
            jm.total_jobs,
            jm.active_jobs,
            em.instrumented_job_posts,

            ROUND(
                100.0 * cm.companies_with_jobs
                / NULLIF(cm.total_companies, 0),
                2
            ) AS company_activation_rate,

            ROUND(
                100.0 * em.instrumented_job_posts
                / NULLIF(jm.total_jobs, 0),
                2
            ) AS job_event_coverage

        FROM company_metrics cm
        CROSS JOIN job_metrics jm
        CROSS JOIN event_metrics em
    """, connection)

    # Marketplace event quality
    quality = pd.read_sql_query("""
        SELECT
            COUNT(*) AS total_events,

            SUM(
                CASE
                    WHEN event_name = 'job_posted'
                     AND status = 'success'
                    THEN 1
                    ELSE 0
                END
            ) AS successful_events,

            SUM(
                CASE
                    WHEN event_name = 'job_posted'
                     AND status != 'success'
                    THEN 1
                    ELSE 0
                END
            ) AS failed_events,

            COUNT(DISTINCT job_id) AS event_jobs,

            MAX(event_time) AS latest_event

        FROM job_events
    """, connection)

    # Check for events that do not have a matching job
    orphan_events = pd.read_sql_query("""
        SELECT COUNT(*) AS value
        FROM job_events e
        LEFT JOIN jobs j
            ON e.job_id = j.job_id
        WHERE j.job_id IS NULL
    """, connection).iloc[0]["value"]

    # Check for jobs without a company
    jobs_without_company = pd.read_sql_query("""
        SELECT COUNT(*) AS value
        FROM jobs j
        LEFT JOIN companies c
            ON j.company_id = c.company_id
        WHERE c.company_id IS NULL
    """, connection).iloc[0]["value"]

    # Check for jobs without posted date
    missing_posted_at = pd.read_sql_query("""
        SELECT COUNT(*) AS value
        FROM jobs
        WHERE posted_at IS NULL
           OR TRIM(posted_at) = ''
    """, connection).iloc[0]["value"]

    connection.close()

    return (
        funnel.iloc[0],
        quality.iloc[0],
        orphan_events,
        jobs_without_company,
        missing_posted_at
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
    "Job posting, company funnel, skill thresholds and supply-side instrumentation"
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
    # Task 3 - Company Funnel
    # ---------------------------------

    (
        funnel,
        funnel_quality,
        orphan_events,
        jobs_without_company,
        missing_posted_at
    ) = get_company_funnel()

    st.divider()

    st.header("Company Supply Funnel")

    st.caption(
        "Tracks company participation and job supply using "
        "persisted marketplace data."
    )

    # ---------------------------------
    # Company Funnel KPI cards
    # ---------------------------------

    funnel_col1, funnel_col2, funnel_col3, funnel_col4 = st.columns(4)

    funnel_col1.metric(
        "Companies",
        f"{int(funnel['total_companies']):,}"
    )

    funnel_col2.metric(
        "Companies With Jobs",
        f"{int(funnel['companies_with_jobs']):,}"
    )

    funnel_col3.metric(
        "Total Jobs",
        f"{int(funnel['total_jobs']):,}"
    )

    funnel_col4.metric(
        "Active Jobs",
        f"{int(funnel['active_jobs']):,}"
    )

    # ---------------------------------
    # Conversion metrics
    # ---------------------------------

    st.subheader("Funnel Conversion")

    conversion_col1, conversion_col2 = st.columns(2)

    conversion_col1.metric(
        "Company Activation Rate",
        f"{funnel['company_activation_rate']:.2f}%"
    )

    conversion_col2.metric(
        "Job Event Coverage",
        f"{funnel['job_event_coverage']:.2f}%"
    )

    # ---------------------------------
    # Funnel chart
    # ---------------------------------

    funnel_data = pd.DataFrame({
        "Stage": [
            "Companies",
            "Companies With Jobs",
            "Total Jobs",
            "Active Jobs",
            "Instrumented Job Posts"
        ],
        "Count": [
            int(funnel["total_companies"]),
            int(funnel["companies_with_jobs"]),
            int(funnel["total_jobs"]),
            int(funnel["active_jobs"]),
            int(funnel["instrumented_job_posts"])
        ]
    })

    st.subheader("Company Supply Funnel")

    st.bar_chart(
        funnel_data.set_index("Stage")["Count"]
    )

    # ---------------------------------
    # Marketplace event coverage
    # ---------------------------------

    st.subheader("Marketplace Event Coverage")

    event_col1, event_col2, event_col3 = st.columns(3)

    event_col1.metric(
        "Successful job_posted Events",
        f"{int(funnel_quality['successful_events']):,}"
    )

    event_col2.metric(
        "Failed Events",
        f"{int(funnel_quality['failed_events']):,}"
    )

    event_col3.metric(
        "Orphan Events",
        f"{int(orphan_events):,}"
    )

    if funnel_quality["latest_event"]:

        st.info(
            f"Latest available marketplace event: "
            f"{funnel_quality['latest_event']}"
        )

    else:

        st.warning(
            "No marketplace events are currently available."
        )

    st.caption(
        "Current event coverage is limited to job_posted events. "
        "Student search, job-view, application and candidate-fit "
        "events are not available in the current dataset."
    )

    # ---------------------------------
    # Task 3 data quality
    # ---------------------------------

    st.subheader("Company Funnel Data Quality")

    quality_col1, quality_col2, quality_col3, quality_col4 = st.columns(4)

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

    if jobs_without_company == 0:

        quality_col3.success(
            "✓ Jobs without company: 0"
        )

    else:

        quality_col3.warning(
            f"Jobs without company: {jobs_without_company}"
        )

    if missing_posted_at == 0:

        quality_col4.success(
            "✓ Missing posted dates: 0"
        )

    else:

        quality_col4.warning(
            f"Missing posted dates: {missing_posted_at}"
        )

    # ---------------------------------
    # Business interpretation
    # ---------------------------------

    st.subheader("Business Interpretation")

    if funnel["company_activation_rate"] >= 70:

        st.success(
            "Company supply is well established: most companies "
            "currently have at least one job."
        )

    else:

        st.warning(
            "Company activation is below 70%. The onboarding or "
            "job-posting journey may need investigation."
        )

    if funnel["job_event_coverage"] < 1:

        st.warning(
            "Event coverage is very low. The current database "
            "contains job inventory, but only a small number of "
            "jobs have persisted job_posted events."
        )

    st.write(
        "Decision: improve Marketplace event coverage before "
        "drawing conclusions about student search, job views, "
        "applications or candidate fit."
    )

    # ---------------------------------
    # Existing Task 2 KPI cards
    # ---------------------------------

    st.divider()

    st.subheader("Overall Job Supply")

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
    # Existing data quality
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