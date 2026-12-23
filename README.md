# Vendor delivery exceptions for Dynamics 365 F&O

[![Offline checks](https://github.com/faizalam70806/D365FO-Vendor-Delivery-Management/actions/workflows/offline.yml/badge.svg)](https://github.com/faizalam70806/D365FO-Vendor-Delivery-Management/actions/workflows/offline.yml)

An X++ extension that tracks each overdue purchase line through follow-up, escalation, receipt and review, so a procurement team knows what is late, who contacted the supplier and which commitments were missed.

![Five late purchase lines ranked critical, high, medium and low, and one line going from New to In follow-up, Escalated, Resolved and Closed. Output of the offline simulation with synthetic orders](docs/late-lines.png)

**Result:** all 22 offline checks pass, 10 for the rules and 12 for the consistency of the source. The X++ has not been compiled or run in Dynamics 365 yet.

```sh
python3 offline/demo.py
```

The extension leaves purchase orders and inventory posting unchanged.

**Verification boundary** — This repository contains authored F&O model source and two Visual Studio projects. The badge covers XML consistency and an independent Python simulation. Microsoft compilation, database synchronization, deployment, SysTest and UI verification are pending. No installable binary is supplied.

[Run the demo](#run-the-demo) · [Install in a sandbox](docs/INSTALL.md) · [Review the design](docs/DESIGN.md) · [Execute acceptance tests](VALIDATION.md)

## A supplier misses a promise

On 18 December 2026, order PO-51001 has one fully received line and a second line with 60 of 100 seals still outstanding. The supplier confirmed 10 December. The second line is eight days late and **High** risk. A buyer records a promise for today. Tomorrow's scan escalates the line if it remains open, even though the delay has not reached the critical threshold. Receipt resolves the case. A supervisor closes it with a reason.

| Synthetic example | Condition | Expected decision |
|---|---|---|
| USMF PO-51001 / 1 | Received all 100 | Skip |
| USMF PO-51001 / 2 | 60 ea outstanding, 8 days late | High |
| USMF PO-51003 / 1 | Confirmed date moved into the future | Skip |
| USMF PO-51004 / 1 | 16 days late | Escalate immediately |
| USMF PO-51006 / 1 | 0.25 kg outstanding, 4 days late | Medium |

## Architecture

```mermaid
flowchart TD
  PO["PurchTable and PurchLine"] --> Scan["SysOperation scan"]
  Policy["Company thresholds"] --> Scan
  Scan --> Rules["Due date, remaining quantity and severity"]
  Rules --> Service["Case service and transaction boundary"]
  Service --> Cases[("Company case register")]
  Service --> Events[("Follow-up history")]
  Cases --> Worklist["Worklist and escalation queue"]
  Worklist -->|Follow up or close| Service
  Ext["Purchase order form extension"] --> Worklist
  Cases --> DP["RDP and TempDB"] --> Report["SSRS open cases"]
  Cases --> Entity["Read-only OData entity"]
```

The vendor account comes from the purchase line. The scan does not require a vendor master lookup, an external API, a recurring cloud function or an additional approval server.

## Review the implementation

| Area | Source | What to look for |
|---|---|---|
| Decision rules | [FAZDeliveryRules](Metadata/FAZDeliveryManagement/FAZDeliveryManagement/AxClass/FAZDeliveryRules.xml) | Confirmed date precedence and configurable cutoffs |
| Scheduling | [Batch service](Metadata/FAZDeliveryManagement/FAZDeliveryManagement/AxClass/FAZDeliveryBatchService.xml) | Active cases are rechecked even when a PO disappears from the candidate query |
| Consistency | [Case service](Metadata/FAZDeliveryManagement/FAZDeliveryManagement/AxClass/FAZDeliveryService.xml) | Transactional history, bounded conflict retry and stale action rejection |
| Procurement UI | [Forms](Metadata/FAZDeliveryManagement/FAZDeliveryManagement/AxForm) · [PO extension](Metadata/FAZDeliveryManagement/FAZDeliveryManagement/AxFormExtension) | Follow-up, escalation queue, history and setup |
| Access | [Privileges](Metadata/FAZDeliveryManagement/FAZDeliveryManagement/AxSecurityPrivilege) | Officer, supervisor and separate export access |
| Roles | [Officer](Metadata/FAZDeliveryManagement/FAZDeliveryManagement/AxSecurityRole/FAZDeliveryOfficer.xml) · [Supervisor](Metadata/FAZDeliveryManagement/FAZDeliveryManagement/AxSecurityRole/FAZDeliverySupervisor.xml) | The supervisor gets the officer duty and one of its own |
| Reporting | [Report](Metadata/FAZDeliveryManagement/FAZDeliveryManagement/AxReport) · [Entity](Metadata/FAZDeliveryManagement/FAZDeliveryManagement/AxDataEntityView) | Vendor filter and company-scoped read model |
| Report data | [SSRS data provider](Metadata/FAZDeliveryManagement/FAZDeliveryManagement/AxClass/FAZDeliveryReportDP.xml) | Fills a temporary table for the report, filtered by vendor |
| Native tests | [SysTest class](Metadata/FAZDeliveryManagementTests/FAZDeliveryManagementTests/AxClass/FAZDeliveryRulesTest.xml) | Seven methods including a transactional lifecycle test |

## Run the demo

Use Python 3.10+ from the repository root. No dependencies, tenant credentials or network access are required.

```sh
python3 offline/demo.py
python3 -m unittest discover -s tests -v
```

The [ten input rows](offline/lines.csv) are synthetic. The simulation computes remaining quantity from ordered and received values. F&O uses its own remaining physical quantity. The printed trace for the seals is:

```text
USMF PO-51001 / 2: New -> InFollowUp -> Escalated -> Resolved -> Closed
```

The simulator does not read X++ or emulate transactions, authorization or the F&O client. The [CI workflow](.github/workflows/offline.yml) runs the same commands on Linux.

## Repository map

- [Metadata](Metadata) holds the application and test packages, model descriptors, labels and X++ source inside XML.
- [Projects](Projects) contains VS 2022 project manifests. Use matching Microsoft tools to build the models.
- [offline](offline) contains the independent example. [tests](tests) checks the example and source consistency.
- [Evidence template](docs/EVIDENCE_TEMPLATE.md) records native test results once an environment is available.
- [Technical notes](docs/DESIGN.md) explain trade-offs, operational limits and interview questions.

## Scope

The business workflow is implemented with X++ state transitions, a scheduled scan and an internal supervisor queue. There is no native Workflow Designer approval type, automatic email or change to PO confirmation. The policy measures calendar days. This version does not aggregate delivery schedules, interpret vendor calendars, post transactions or write back through OData.

**Before using the native source**, follow the [sandbox checklist](docs/INSTALL.md). Confirm standard object names, permissions and report bindings in your specific build. Use synthetic data and avoid publishing tenant details.
