SELECT COUNT(DISTINCT job_id) AS active_jobs
FROM jobs
WHERE status = 'active';