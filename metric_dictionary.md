# Job Supply Instrumentation — Metric Dictionary

## Purpose

This document defines the metrics used in the Job Supply dashboard,
their source, calculation and business purpose.

The goal is to make every dashboard number traceable to the database
and understandable during the live demo.

---

## 1. Job Records

### Metric

Job Records

### Definition

Number of unique job records stored in the `jobs` table.

### Source

Database table:

`jobs`

### SQL

```sql
SELECT COUNT(DISTINCT job_id)
FROM jobs;