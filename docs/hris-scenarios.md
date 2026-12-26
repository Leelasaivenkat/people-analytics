# HRIS change scenarios and acceptance criteria

This document describes a realistic HR Operations/HRIS design review for the next iteration. The current application consumes one episode per employee with a fixed department; the transfer and rehire workflows below are **proposed**, not implemented or tested against an employer's HRIS.

## Current coverage and proposed extensions

| Scenario | Current behavior | Next version |
|---|---|---|
| New hire on month end | Counts one hire and closing headcount | Retain effective-date semantics |
| Termination on month start | Counts opening headcount and one exit; absent from closing | Retain effective-date semantics |
| Hire and exit same date | Counts both, zero net change | Retain effective-date semantics |
| Duplicate employee episode ID | Input rejected | Quarantine invalid row, route to HRIS owner, reprocess after correction |
| Transfer between departments | Not supported in this episode model | Add effective-dated assignment history |
| Rehire after break in service | Not supported in this episode model | Separate stable person ID and employment episode ID |
| Backdated HRIS correction | Rebuild entire report from corrected input | Require approval, audit history and published snapshot version |

## Proposed workflow

```mermaid
flowchart TD
    A[HR request: transfer or rehire] --> B[HRIS analyst verifies effective date and employee ID]
    B --> C{Valid and approved?}
    C -- No --> D[Quarantine and return for correction]
    C -- Yes --> E[Write effective-dated episode or assignment]
    E --> F[Recalculate movements and closing headcount]
    F --> G{Department and company reconciliations pass?}
    G -- No --> D
    G -- Yes --> H[Publish versioned workforce report]
```

### Design: transfer

For a transfer effective 15 August, close the old department assignment on 15 August (exclusive end date), start the new one on 15 August, retain the employment episode and person ID. Report transfer-out and transfer-in separately from hires and exits.

**Department equation:** opening + hires − exits + transfers in − transfers out = closing.  
**Company equation:** opening + external hires − external exits = closing (internal transfers cancel).

### Design: rehire

Link stability comes from a persistent person ID; each separate employment episode has its own ID. A terminated episode must never be reopened or overwritten. A later rehire creates a new episode and counts as a hire. Define whether tenure starts over or is recognized from prior service with HR policy owners, before implementing the measure.

### UAT acceptance checklist (proposed fixtures, not executed for missing features)

| Test | Starting conditions and event | Expected |
|---|---|---|
| UAT-01 | Operations 100, Sales 50; one Ops-to-Sales transfer | Ops 99, Sales 51; company 150; hires 0, exits 0; transfer ledger balances |
| UAT-02 | Employee active, terminated 10 Aug | One Aug exit, company headcount −1, no closing assignment |
| UAT-03 | Same person rehired 20 Sep after Aug exit | New episode; one Sep hire, company headcount +1, Aug exit remains |
| UAT-04 | Transfer effective 31 Aug | New department closing assignment; no duplicate company headcount |
| UAT-05 | Same effective date duplicated as assignment history | Rejected for overlapping assignment; report blocked until resolved |
| UAT-06 | Report already published, termination corrected from Aug to Sep | Recompute both months; historical and current values labelled with report versions |
| UAT-07 | New hire date 1 Jan; report as-of 31 Mar (non-leap year) | Include hire only after 90 elapsed calendar days, avoid right-censoring |
| UAT-08 | Unknown department in imported record | Quarantine / fail validation; do not drop record silently |

Current implementation verifies same-day hire and exit, termination-date boundaries, duplicate detection, invalid dates, 90-day observation boundaries and department rollups in automated tests. Transfer, rehire, correction audit/versioning and workflow approval remain future enhancements.

## Control owners

- HR Operations: define effective dates, departure categories and exceptions; own source correction.
- HRIS: approve data-model change; enforce non-overlapping assignments and episode integrity.
- Analytics: own reconciliation equations, cohort eligibility and report-version lineage.
- HR leadership: review aggregate patterns and approve actions; avoid individual risk scoring from this descriptive report.
