# Verification ledger

| Check | Status | Meaning |
|---|---|---|
| Python rule scenarios | 10 passed locally | Separate reference model with synthetic fixtures |
| Source consistency | 12 passed locally | XML identities, project membership, labels, indexes and custom references, navigation, form and entity fields, embedded report XML, X++ references, element order, menu button types, retry state and deleted-line filter |
| Metadata structure review | Done by reading, not by loading | Compared with about 500 metadata files from public F&O repositories. This is not a build. |
| GitHub-hosted checks | [Live run history](https://github.com/faizalam70806/D365FO-Vendor-Delivery-Management/actions/workflows/offline.yml) | Same offline commands on Linux |
| Metadata deserialization, best practice checks and X++ compiler | Pending | Requires matching Microsoft development tools |
| Database sync, package and report deployment | Pending | Requires authorized environment |
| Seven SysTest methods | Authored, not run | Requires X++ runtime and Test Explorer |
| Procurement, roles, concurrency, reporting and API | Pending | Requires sandbox users and data |

Run the commands in the [README](README.md#run-the-demo) to reproduce the offline results. XML parsing cannot verify the F&O metadata schema, validate every standard reference, resolve X++ types or guarantee that the Visual Studio designers load these objects. Hosted compilation also has [runtime limitations](https://learn.microsoft.com/en-us/dynamics365/fin-ops-core/dev-itpro/dev-tools/hosted-build-automation).

## Confirm first in Visual Studio

A source review could not settle these points without the Microsoft tools. None is known to be broken.

| Where | Why it is uncertain | What to check |
|---|---|---|
| AxFormExtension/PurchTable | The button group is placed under the General action pane tab, a name taken from published extensions | The extension opens without a missing-parent error and the button appears on the purchase order |
| Both model descriptors | PurchLine and PurchTable may need packages that are not referenced yet | If the compiler names an unreferenced module, such as SourceDocumentation, SourceDocumentationTypes, UnitOfMeasure or Dimensions, add it in Model Management |
| FAZDeliveryRulesTest, testResolutionClosureAndAudit | Microsoft documents explicit ttsbegin and ttsabort for LegacyRollback, while the default is AutoRollback. The test also relies on RecVersion being set right after insert | The method passes and leaves no row. If it reports a transaction level error, remove the explicit pair |
| FAZDeliveryService, event notes | System notes are label literals saved to the history table | EventNote shows readable text, not a label ID. It is expected in the language of the scan user |
| PurchLine.LineNumber | The standard field is a whole number and the case stores a real | No conversion error. The grid may show decimals |
| FAZDeliveryCaseEntity | The key is a record ID | The entity builds and $metadata lists dataAreaId and SourceLine as keys |
| PurchLine.IsDeleted | Lines flagged as deleted are treated as gone | Delete a line on a confirmed order under change management, rescan and confirm its case resolves |
| Three custom forms | No form pattern is applied | Best practice warnings only. Apply Simple List if your team requires it |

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

Use the [evidence template](docs/EVIDENCE_TEMPLATE.md). Record the commit SHA, environment type, app/platform versions, date, company, anonymized roles, build log, sync outcome, SysTest export and expected versus observed results by ID. Redact hosts, credentials and personal information. Capture the PO, batch log, worklist, event history and SSRS output for a short portfolio walkthrough. Report failures explicitly. Do not promote the simulator output as an F&O screenshot.
