# Native test evidence

Copy this file once per test run, for example to `docs/evidence/2027-01-15.md`, and fill in the copy. Keep this template blank. Only results observed in a Dynamics 365 F&O environment belong here. Offline simulator output is not evidence.

Redact hosts, credentials and personal information before committing.

## Run details

| Field | Value |
|---|---|
| Commit SHA | |
| Environment type | |
| Application version | |
| Platform version | |
| Visual Studio and F&O tools version | |
| Date and session date | |
| Company | |
| Roles used (anonymized) | |

## Build and deployment

| Step | Result | Log or screenshot |
|---|---|---|
| FAZDeliveryManagement build | Not run | |
| FAZDeliveryManagementTests build | Not run | |
| Best practice warnings reviewed | Not run | |
| Database synchronization | Not run | |
| Report deployment | Not run | |
| SysTest export (seven methods) | Not run | |

## Scenarios

Set Result to Pass, Fail or Blocked. Actions are described in the [acceptance matrix](../VALIDATION.md#native-acceptance-matrix).

| ID | Expected | Observed | Result | Evidence |
|---|---|---|---|---|
| 01 | Test Explorer results. Transactional test leaves no negative-key row. | | Not run | |
| 02 | Only the second line has a High case. | | Not run | |
| 03 | None, Low, Low, Medium, Medium, High, High, Critical. | | Not run | |
| 04 | First excluded, then requested date used. Missing both dates never creates a case. | | Not run | |
| 05 | One case per source and no duplicate detection events. Inspect unique index and logs. | | Not run | |
| 06 | No early escalation. Next day shows missed-promise history in the escalation queue. | | Not run | |
| 07 | Early close rejected. Resolved case accepts a supervisor note and closure. | | Not run | |
| 08 | Same case reopens with cleared owner and promise. Older history remains. | | Not run | |
| 09 | Active case resolves and leaves the report. Confirm standard purchase state. | | Not run | |
| 10 | Case counts and history stay within each legal entity. | | Not run | |
| 11 | Buyer denied. Supervisor can act. Invalid thresholds blocked. | | Not run | |
| 12 | Stale submission rejected. Refresh before retry. | | Not run | |
| 13 | Only active rows. No combined totals across units. | | Not run | |
| 14 | Unauthorized access denied. Authorized reads only. No owner, notes or writes. | | Not run | |
| 15 | Failed job, traceable line, successful earlier transactions retained, safe rerun after fix. | | Not run | |
| 16 | Correct company and session date, next recurrence visible. Record real row count and elapsed time. | | Not run | |

Scenario 16 also needs numbers:

| Rows scanned | Active cases | Elapsed time | Next recurrence |
|---|---|---|---|
| | | | |

## Failures and follow-up

| ID | What happened | Cause | Fix commit | Retest result |
|---|---|---|---|---|
| | | | | |

## Portfolio captures

- [ ] Purchase order with the overdue line
- [ ] Batch job log
- [ ] Worklist
- [ ] Event history
- [ ] SSRS output
