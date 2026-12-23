# Technical decisions

## State transitions

```mermaid
stateDiagram-v2
    [*] --> New: Eligible overdue line
    New --> Assigned: First follow-up without promise
    New --> InFollowUp: Promise recorded
    Assigned --> InFollowUp: Next contact
    New --> Escalated: Critical delay
    Assigned --> Escalated: Critical delay
    InFollowUp --> Escalated: Critical or promise missed
    New --> Resolved: No longer eligible
    Assigned --> Resolved: No longer eligible
    InFollowUp --> Resolved: No longer eligible
    Escalated --> Resolved: No longer eligible
    Resolved --> Closed: Supervisor review
    Resolved --> New: Overdue again
    Closed --> New: Overdue again
```

New or reopened critical lines can enter Escalated on their first scan. Escalation stays in effect until eligibility clears. Follow-up claims the case for the current user, including a handover from another buyer. A blank promise clears it. A revised commitment is internal and never changes the actual PO date. History stores the state, quantity, date, owner, promise and note. CreatedBy records the actor, which may differ from the owner.

## Data model and invariants

| Record | Identity and purpose |
|---|---|
| FAZDeliveryCase | Company-scoped unique SourceLine index references PurchLine.RecId. One case per line throughout its lifetime. |
| FAZDeliveryHistory | CaseRef points to the case RecId. The service appends history in the same transaction. The UI offers no update or delete path. |
| FAZDeliveryPolicy | One DEFAULT row per company. If absent, initValue supplies 4, 8 and 15. |
| FAZDeliveryReportTmp | TempDB projection of active cases. Different units are never totalled together. |

RecId is an internal identifier for one environment. External consumers should retain company, PO and line for reconciliation and refresh source IDs after migrations. An order number alone cannot identify a delivery line.

## Scan algorithm

1. Capture the session date once and load the company policy. Reject nonpositive or unordered cutoffs.
2. Revisit existing active cases, including those whose source has vanished. A query limited to overdue lines would miss completed receipts.
3. Discover open standard purchase orders with positive RemainPurchPhysical. Skip lines flagged IsDeleted, which can remain in the table after a user deletes them. ConfirmedDlv takes precedence over DeliveryDate. Missing, current and future dates do not create cases.
4. Re-read each source in its own transaction. Set low for days 1–3, medium for 4–7, high for 8–14 and critical from 15 under defaults. A promise expires the day after its date.
5. Update a single case. Reopening clears owner and promise, preserving history. Deletion, cancellation, revised dates and full receipts can all resolve a case. Resolution is evidence of ineligibility, not proof of receipt. A resolved row retains its last risk for reference.
6. Repeated identical scans add no history. A new day refreshes age, while quantity, due date, severity and escalation changes generate events. User actions require a note and compare the selected RecVersion with the current row.

## Failure handling and scale

- A unique index protects first creation. Duplicate-key and update-conflict retries are bounded to three retries when outside an enclosing transaction. Each retry clears the pending event note, so a lost race does not log a second detection. Database enforcement remains unverified until synchronization.
- Ordinary X++ errors identify the source line and cause a failed run after processing other lines. Other exceptions can terminate the scan earlier. Already committed lines survive. Correct the cause and rerun.
- A receipt may occur between discovery and persistence. This is a periodic snapshot. The next run reconciles changes. Avoid overlapping schedules and monitor duration, lock contention and query plans before increasing volume.
- Purchase-line detail schedules, deleted records, split lines and replacement lines require business review. A recreated line with a different RecId starts a separate case. Historical records do not follow a database migration automatically.
- The application history is not an immutable compliance ledger. Limit table access. Keep comments free of personal or confidential information.

## Architectural review questions

**Why use a batch scan?** A line can become overdue without any user edit. A write event alone cannot detect that transition.

**Why extend the PO form without wrapping posting?** The requirement is navigation and monitoring. Intercepting standard receipts would introduce transaction risk and still miss time-based changes.

**Why a queue instead of workflow approval?** No PO decision is being approved. The supervisor records closure after resolution. A formal approver hierarchy, delegation, SLA timers and workflow work items would require a separate native workflow design.

**How do we limit export?** The public entity excludes free-text history and owner. Public visibility publishes a schema. The FAZDeliveryExport privilege is separate from the operational roles. Verify the effective grants of the integration user and restrict its company access.
