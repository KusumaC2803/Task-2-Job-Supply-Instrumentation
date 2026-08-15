SELECT
    skill_name,
    COUNT(DISTINCT job_id) AS job_count
FROM job_skills
GROUP BY skill_name
ORDER BY job_count DESC;