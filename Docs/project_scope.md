# Project Scope

## Project Name

NYC HPD Heat/Hot Water Operational Analytics Pipeline

---

## Project Objective

Develop an automated analytics pipeline that retrieves NYC 311 Heat/Hot Water complaints from the NYC Open Data API, stores them in PostgreSQL, transforms the data with SQL, and delivers operational dashboards through Power BI.

The goal is to replace a manually downloaded CSV workflow with a repeatable and automated reporting solution.

---

## Business Problem

The original project analyzed a historical CSV export of NYC 311 complaints.

Although useful for one-time analysis, the process required manually downloading updated data whenever new complaints became available.

This project modernizes that workflow by creating a pipeline capable of automatically retrieving and processing current complaint data.

---

## Business Users

- HPD Operations Analysts
- HPD Supervisors
- HPD Managers
- NYC Data Analysts
- Business Intelligence Analysts

---

## Data Source

NYC Open Data

Dataset:

311 Service Requests (2020–Present)

---

## Project Scope

This project focuses exclusively on:

Agency:
- HPD

Complaint Type:
- Heat/Hot Water

The project intentionally excludes unrelated complaint categories such as Noise, Rodents, Illegal Parking, Taxi, Parks, and Transportation requests.

---

## Data Pipeline

NYC Open Data API

↓

Python

↓

PostgreSQL

↓

SQL

↓

Power BI

↓

Azure Automation

---

## API Validation Status

The initial API notebook validated connectivity and HPD Heat/Hot Water filtering. The response was normalized to the 23 selected fields, including optional fields absent from the JSON response.

Pagination was tested using two 100-record batches ordered by creation date and unique key. The batches had no overlapping complaint IDs in the recorded test.

This is an exploratory validation, not a production extraction guarantee. Offset pagination against a changing dataset can shift records between pages. Reusable extraction, automated regression tests and incremental refresh remain pending.

A bounded extractor and nine offline regression tests are proposed in [PR #2](https://github.com/hs1692/nyc311-heat-report/pull/2), which remains unmerged. The notebook's saved outputs are historical evidence, not a fresh reproducibility or live completeness test.

### Notebook reproducibility and output review (before promoting v2)

The following is a review checklist, not a completed test run. It addresses the notebook and environment review outstanding in [draft PR #1](https://github.com/hs1692/nyc311-heat-report/pull/1).

- Record the Python version and platform used; select the project environment as the Jupyter kernel. The current `requirements.txt` includes a Windows-specific package (`pywinpty`), so verify installation on the intended platform rather than assuming the frozen list is portable.
- Open `notebooks/01_api_test.ipynb` from a clean checkout and check that all imports and relative paths resolve without relying on the original computer's absolute paths. Do not download or commit raw CSV files to satisfy this check.
- Review saved cell outputs before publication: the notebook currently includes a local interpreter path and individual API response records. Keep public evidence to scope, query parameters without secrets, row/field counts and duplicate counts; clear row-level outputs and machine-specific paths. Check source and outputs for credentials. Clearing outputs does not remove prior Git history.
- For the eventual bounded validation, restart the kernel and execute only the agreed small historical-window exercise in [issue #3](https://github.com/hs1692/nyc311-heat-report/issues/3). Record the date, Python version, 23 normalized fields, distinct ID count and termination reason. Do not treat a page cap as completeness.
- Review the final diff for raw records, generated notebooks/checkpoints, data exports or machine-specific configuration. Preserve the legacy SQL/Tableau workflow and keep staging, retries and production refresh out of this review.

Acceptance: a reviewer can identify the environment and reach the notebook without personal paths; the saved notebook contains no row-level/credential outputs; the bounded exercise and any failing checks are explicitly recorded before requesting a merge. The checklist itself does not execute code, modify notebook outputs, or contact the API.

---

## Expected Business Questions

Examples include:

- How many new Heat/Hot Water complaints were received today?
- How many complaints remain open?
- What is the average resolution time?
- Which ZIP Codes generate the highest complaint volume?
- Which buildings repeatedly generate complaints?
- Which boroughs experience the largest backlog?
- Which complaints are overdue?

---

## Future Scope

The pipeline will be designed to support future expansion into additional HPD complaint categories, such as:

- Water Leak
- Plumbing
- Electrical
- Mold

without requiring significant architectural changes.