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
CROSS JOIN event_metrics em;