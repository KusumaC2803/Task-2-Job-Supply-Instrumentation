# Job Supply Instrumentation — Metric Dictionary

## Task 3 — Company Funnel

### Company Activation Rate

Definition:
Percentage of companies that have at least one job.

Source:
companies.company_id and jobs.company_id

Calculation:
Companies with jobs / Total companies × 100

Decision:
Shows whether registered companies are contributing job supply.

### Job Event Coverage

Definition:
Percentage of jobs represented by a successful job_posted event.

Source:
jobs.job_id and job_events.job_id

Calculation:
Successful instrumented job posts / Total jobs × 100

Decision:
Shows how much of the current job supply is covered by marketplace event instrumentation.

### Event Freshness

Definition:
Most recent event_time available in job_events.

Source:
job_events.event_time

Decision:
Helps identify whether marketplace event data is arriving as expected.

### Company Supply Funnel

Stages:
1. Companies
2. Companies With Jobs
3. Total Jobs
4. Active Jobs
5. Instrumented Job Posts

Note:
The current Marketplace dataset contains job_posted events only. Student search, job-view, application and candidate-fit events are not currently available, so those metrics are not included in the funnel.