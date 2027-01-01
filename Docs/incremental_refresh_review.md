# Incremental refresh: design review

Status: proposed learning exercise. The v2 notebook explores bounded pages by `created_date` and `unique_key`; [PR #2](https://github.com/hs1692/nyc311-heat-report/pull/2) proposes reusable extraction but is unmerged. Neither proves a consistent live snapshot. This review follows bounded validation (#3) and staging type decisions (#5); it does not implement refresh or change the database.

## Decisions before implementation

- Use the complaint's `unique_key` as the candidate identity, preserving its source representation. Confirm source uniqueness and what to do with invalid keys.
- A creation-date-only cursor misses older complaints whose status or closure date later changes. Investigate whether `resolution_action_updated_date` is populated and changes for every relevant correction; do not assume it is a reliable row-modification timestamp.
- Compare three options: bounded re-read of recent creation windows, a verified modification-watermark feed with overlap, and periodic reconciliation of older/open records. If the source lacks a reliable change signal, explicitly document what each option can miss, including records no longer matching HPD Heat/Hot Water.
- Sketch a staged batch with its exact scope, retrieval time, cap/exhaustion state, distinct ID count and proposed checkpoint. Applying a complete batch twice should not duplicate complaints. Do not advance a committed checkpoint on incomplete or failed processing. Resolve conflicting versions via a verified freshness rule, not arbitrary input order.

## Paper exercise with synthetic records

| Scenario | Expected review result |
| --- | --- |
| Same complete batch containing IDs A and B is replayed | Two distinct complaint identities remain; no duplicate counts. |
| A was open last week; a later verified record shows it closed | One identity, with the updated status and closure fields, not a new complaint. |
| B appears in an overlapping refresh window | Reconcile by ID and validated freshness; do not increment the new-complaint count twice. |
| Batch stops at its page cap, or fails midway | Mark incomplete/failed; keep the last successful checkpoint. |
| Older open A is absent from the latest filtered batch | Absence alone is not evidence of closure or deletion; reconcile against a separately verified source. |
| Two records have the same ID but conflicting values and no reliable ordering | Flag ambiguity for review rather than silently pick a winner. |

Owner next step: select a candidate window/checkpoint strategy and work through these examples by hand after the staging contract is agreed. Record which source-time semantics and change-coverage assumptions need live validation. No live API calls, SQL migration, or production refresh are part of this note.
