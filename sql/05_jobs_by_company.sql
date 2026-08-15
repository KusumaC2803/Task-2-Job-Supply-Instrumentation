SELECT
    c.company_name,
    COUNT(DISTINCT j.job_id) AS job_count
FROM companies c
JOIN jobs j
    ON c.company_id = j.company_id
GROUP BY c.company_id, c.company_name
ORDER BY job_count DESC;