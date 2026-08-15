# PlaceMux — Job Supply Instrumentation

## Phase 2 — Job Posting with Skill Thresholds

A small data and application pipeline that tracks job supply, supports
company job posting with L1-L100 skill thresholds, records job posting
events, and exposes decision-oriented metrics through a Streamlit dashboard.

---

## 1. Project Objective

The objective of this task is to provide visibility into job supply and
demonstrate that a company can post a job with minimum skill thresholds
from L1 to L100.

The pipeline follows:

Real Data
    ↓
Data Cleaning
    ↓
SQLite Database
    ↓
Job Posting
    ↓
Skill Thresholds
    ↓
job_posted Event
    ↓
SQL Metrics
    ↓
Streamlit Dashboard

---

## 2. What Has Been Built

### Data Pipeline

- Imported a real Indian job-market dataset.
- Cleaned and processed job records.
- Removed duplicate job IDs.
- Normalized skill names.
- Stored companies, jobs and skills in SQLite.
- Added source information to distinguish historical and application data.

### Job Posting

A company can:

1. Select a company.
2. Enter a job title.
3. Enter a location.
4. Select required skills.
5. Set a minimum threshold from L1 to L100.
6. Post the job.

### Instrumentation

After a successful job posting:

- The job is persisted.
- Required skills are persisted.
- Skill thresholds are persisted.
- A `job_posted` event is created.
- The event contains the job ID, company ID, timestamp, status and source.

### Analytics

The dashboard provides:

- Job Records
- Active Records
- Instrumented Jobs — Last 7 Days
- Company count
- Top required skills
- Top companies by job supply
- Skill threshold distribution
- Data-quality indicators

---

## 3. Technology Used

- Python
- Pandas
- SQLite
- SQL
- Streamlit
- Pytest

---

## 4. Dataset

The project uses the Indian Job Market Dataset 2025 as the historical
source dataset.

The historical data is used for:

- Job supply analysis
- Company analysis
- Skill demand analysis

Application-generated records are kept separate using:

```text
source = application