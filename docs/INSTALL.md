# Sandbox setup and first execution

Use a dedicated, authorized development environment with procurement sample data. Do not copy these files into production or replace any existing model. This is uncompiled model source. A standard application trial cannot build X++.

## 1. Prepare the workstation

1. Record the application build, platform build, VS version, developer environment type and test company. Confirm permission to build, synchronize, deploy reports, create batch jobs and administer test users.
2. Follow [Microsoft's development tools setup](https://learn.microsoft.com/en-us/power-platform/developer/unified-experience/finance-operations-install-config-tools). For a unified environment, use Windows and VS 2022, Power Platform Tools, the matching F&O extension and matching reference metadata. For a development VM, use its installed tooling and configured package root.
3. Clone the source into a clean directory.

```powershell
git clone https://github.com/faizalam70806/D365FO-Vendor-Delivery-Management.git
cd D365FO-Vendor-Delivery-Management
git rev-parse HEAD
```

## 2. Load and build

1. Confirm the package names FAZDeliveryManagement and FAZDeliveryManagementTests, model IDs 978641521 and 978641522 and label ID FAZ do not collide. Stop on a conflict. Use Model Management to generate compatible descriptors with unique IDs on a separate branch if required.
2. For unified development, use the cloned Metadata directory as the custom metadata root in an isolated configuration. Retain the existing Microsoft reference paths. On a dedicated development VM, copy only the two new package directories inside Metadata into the active PackagesLocalDirectory. The Descriptor folder must be immediately inside each package. Do not nest Metadata under that folder.
3. Refresh models from the Dynamics 365 menu. Confirm both models appear in Application Explorer. Open Projects/FAZDeliveryManagement/FAZDeliveryManagement.rnrproj and add the test project to the solution. If the installed tools use different targets, create a matching Finance and Operations project per model and add the existing elements from Application Explorer.
4. Check the model references against the installed packages and work through the [points to confirm first](../VALIDATION.md#confirm-first-in-visual-studio). Confirm PurchTable form, PurchTable data source, General action pane tab and ProcurementAndSourcing menu in the designer. If your build differs, select the actual purchase-order action pane or tab and procurement menu in the extension designer. Check the form control types, labels, table relations and company property. Verify the unique SourceIdx is company scoped.
5. Build FAZDeliveryManagement first using **Dynamics 365 → Build models**. Resolve metadata and compiler errors before synchronization. Inspect best practice warnings, especially form patterns and security. Build FAZDeliveryManagementTests next. Check that the installed SysTestCase framework resolves. Include the test package only in development.
6. On a VM, synchronize the development database after a successful model build. In unified development use the connected environment's F&O deploy and synchronization commands after build. The project files disable automatic deployment and sync. Verify successful synchronization and deployment logs before opening forms. See [Microsoft's unified developer guidance](https://learn.microsoft.com/en-us/power-platform/developer/unified-experience/finance-operations-debug).
7. Open FAZDeliveryReport in the report designer. Refresh the Cases dataset against FAZDeliveryReportDP and FAZDeliveryReportTmp, confirm the Vendor contract binding and environment-generated AX parameters, then build and deploy the report to the development report server. Verify the Report design opens from the output menu item.

## 3. Exercise the application

1. Choose a test company, for example USMF. Assign FAZDeliveryOfficer to a test buyer and FAZDeliverySupervisor to a test lead in addition to their usual procurement access. Test the roles without System Administrator. The account scheduling the scan needs access to the target company, PO data and batch framework.
2. Open **Procurement and sourcing → Vendor delivery management → Delivery thresholds**. Start with defaults or create the single DEFAULT row with 4, 8 and 15 days. A blank table uses those defaults automatically.
3. In standard procurement, create a PO with an eligible stocked item for 100 units. Set the confirmed receipt date eight calendar days before the session date. Confirm and receive 40 units. Use a separate order with a confirmed date 16 days back. The CSV is a reference fixture, not a DMF import file.
4. Open **Evaluate vendor deliveries**, execute once interactively, then inspect **Vendor delivery exceptions**. From the PO, check that the extension filters by the selected header. Use **Take ownership and follow up** to enter a note and promise date. Review **Delivery history**.
5. As supervisor, check **Escalated deliveries**, then rerun the scan. Verify no duplicates. Receive the remaining units on the first line, rescan and close the resolved case with a reason.
6. Reopen **Evaluate vendor deliveries**. Enable batch processing, choose a test batch group and daily recurrence. Verify company, run-as user, time zone, infolog and next run under **System administration → Inquiries → Batch jobs**. Configure each legal entity separately. Remove the recurrence after testing.

## 4. Check integration and reporting

- Run **Open vendor delivery exceptions** with a blank vendor, then a single account. Reconcile the active rows and units with the worklist.
- Add FAZDeliveryExport to a dedicated sandbox integration duty/role only. Check the effective read-only grants. Use an authorized signed-in client or tenant-approved OAuth identity mapped to the restricted F&O user. Never commit tokens.
- Inspect **/data/$metadata** and confirm FAZDeliveryCases, its company field, keys and types. Request **/data/FAZDeliveryCases?$top=5** on the sandbox host. Verify the default company, denied unauthorized access, absence of follow-up notes and rejection of writes. See [Microsoft OData guidance](https://learn.microsoft.com/en-us/dynamics365/fin-ops-core/dev-itpro/data-entities/odata).
- Open **Test → Test Explorer**, discover FAZDeliveryRulesTest and run all seven methods in the isolated environment with adequate test permissions. Complete the [acceptance matrix](../VALIDATION.md) and record results in a copy of the [evidence template](EVIDENCE_TEMPLATE.md).

## Recovery

Start with a recoverable sandbox. Disable recurrence and remove test assignments before reverting. Keep any required test evidence. Roll back through the environment's supported deployment or restore process. Removing source files alone does not undo synchronized schema changes. Never delete shared tables or unrelated packages to resolve a build failure.
