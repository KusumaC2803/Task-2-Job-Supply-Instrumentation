SELECT COUNT(DISTINCT job_id) AS jobs_posted_this_week
FROM job_events
WHERE event_name = 'job_posted'
  AND status = 'success'
  AND event_time >= datetime('now', '-7 days');