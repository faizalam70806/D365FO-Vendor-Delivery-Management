# Verification ledger

| Check | Status | Meaning |
|---|---|---|
| Python rule scenarios | 10 passed locally | Separate reference model with synthetic fixtures |
| Source consistency | 8 passed locally | XML identities, project membership, labels, indexes and custom references, navigation, form and entity fields, embedded report XML and X++ references |
| GitHub-hosted checks | [Live run history](https://github.com/faizalam70806/D365FO-Vendor-Delivery-Management/actions/workflows/offline.yml) | Same offline commands on Linux |
| Metadata deserialization, best practice checks and X++ compiler | Pending | Requires matching Microsoft development tools |
| Database sync, package and report deployment | Pending | Requires authorized environment |
| Seven SysTest methods | Authored, not run | Requires X++ runtime and Test Explorer |
| Procurement, roles, concurrency, reporting and API | Pending | Requires sandbox users and data |

Run the commands in the [README](README.md#run-the-demo) to reproduce the offline results. XML parsing cannot verify the F&O metadata schema, validate every standard reference, resolve X++ types or guarantee that the Visual Studio designers load these objects. Hosted compilation also has [runtime limitations](https://learn.microsoft.com/en-us/dynamics365/fin-ops-core/dev-itpro/dev-tools/hosted-build-automation).

## Native acceptance matrix

Every row below is **unexecuted**. First complete the [installation steps](docs/INSTALL.md). Use dates relative to the session date, not fixed fixture dates.

| ID | Action | Expected evidence |
|---|---|---|
| 01 | Run the seven SysTest methods as an authorized tester | Test Explorer results. Transactional test leaves no negative-key row. |
| 02 | Scan an order with one received line and another 8 days overdue with 60 remaining | Only the second line has a High case. |
| 03 | Test ages 0, 1, 3, 4, 7, 8, 14 and 15 | None, Low, Low, Medium, Medium, High, High, Critical. |
| 04 | Test future confirmed date over past requested date, then clear confirmed date | First excluded, then requested date used. Missing both dates never creates a case. |
| 05 | Scan twice, then start two concurrent scans against a fresh eligible line | One case per source and no duplicate detection events. Inspect unique index and logs. |
| 06 | Record a promise for today. Leave open through the next daily scan | No early escalation. Next day shows missed-promise history in the escalation queue. |
| 07 | Close an active case, then fully receive and rescan | Early close rejected. Resolved case accepts a supervisor note and closure. |
| 08 | Move due date forward, then return to overdue | Same case reopens with cleared owner and promise. Older history remains. |
| 09 | Cancel remaining delivery on an active line | Active case resolves and leaves the report. Confirm standard purchase state. |
| 10 | Repeat matching PO numbers in two companies | Case counts and history stay within each legal entity. |
| 11 | Attempt close and policy edit as buyer, then use supervisor | Buyer denied. Supervisor can act. Invalid thresholds blocked. |
| 12 | Submit two different follow-ups from stale copies of one row | Stale submission rejected. Refresh before retry. |
| 13 | Print report for one vendor and all vendors | Only active rows. No combined totals across units. |
| 14 | Check OData as unauthorized and authorized users | Unauthorized access denied. Authorized reads only. No owner, notes or writes. |
| 15 | Temporarily trigger a controlled validation error in an isolated test build | Failed job, traceable line, successful earlier transactions retained, safe rerun after fix. |
| 16 | Run recurring scan across a date boundary and capture duration | Correct company and session date, next recurrence visible. Record real row count and elapsed time. |

## Evidence required before calling a release verified

Record the commit SHA, environment type, app/platform versions, date, company, anonymized roles, build log, sync outcome, SysTest export and expected versus observed results by ID. Redact hosts, credentials and personal information. Capture the PO, batch log, worklist, event history and SSRS output for a short portfolio walkthrough. Report failures explicitly. Do not promote the simulator output as an F&O screenshot.
