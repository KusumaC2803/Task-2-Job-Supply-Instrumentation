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
ORDER BY threshold_range;