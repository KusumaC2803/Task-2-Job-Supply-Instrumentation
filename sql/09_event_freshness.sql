SELECT
    COUNT(*) AS total_events,
    MAX(event_time) AS latest_event_time,
    MIN(event_time) AS first_event_time
FROM job_events;