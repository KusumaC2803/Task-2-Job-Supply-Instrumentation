SELECT
    'Total companies' AS check_name,
    COUNT(*) AS value
FROM companies

UNION ALL

SELECT
    'Total jobs',
    COUNT(*)
FROM jobs

UNION ALL

SELECT
    'Duplicate job IDs',
    COUNT(*) - COUNT(DISTINCT job_id)
FROM jobs

UNION ALL

SELECT
    'Jobs missing company ID',
    COUNT(*)
FROM jobs
WHERE company_id IS NULL OR company_id = ''

UNION ALL

SELECT
    'Jobs missing posted_at',
    COUNT(*)
FROM jobs
WHERE posted_at IS NULL OR posted_at = ''

UNION ALL

SELECT
    'Orphan job events',
    COUNT(*)
FROM job_events e
LEFT JOIN jobs j
    ON e.job_id = j.job_id
WHERE j.job_id IS NULL

UNION ALL

SELECT
    'Failed job_posted events',
    COUNT(*)
FROM job_events
WHERE event_name = 'job_posted'
  AND status != 'success'

UNION ALL

SELECT
    'Successful job_posted events',
    COUNT(*)
FROM job_events
WHERE event_name = 'job_posted'
  AND status = 'success';