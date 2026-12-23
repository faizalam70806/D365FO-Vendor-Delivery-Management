"""Source consistency only. This module does not deserialize Microsoft metadata."""
import re
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
META = ROOT / "Metadata"


def parse(path):
    root = ET.parse(path).getroot()
    for e in root.iter():
        e.tag = e.tag.split("}")[-1]
    return root


class SourceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.docs = {p: parse(p) for p in META.rglob("*.xml")}
        cls.objects = {(r.tag, r.findtext("Name")): r for r in cls.docs.values()}

    def test_identity(self):
        self.assertEqual(len(self.docs), len(self.objects))
        for path, root in self.docs.items():
            self.assertEqual(path.stem, root.findtext("Name"))
            self.assertEqual(root.tag, "AxModelInfo" if path.parent.name == "Descriptor" else path.parent.name)

    def test_project_contents(self):
        projects = list(ROOT.glob("Projects/*/*.rnrproj"))
        self.assertEqual(len(projects), 2)
        for p in projects:
            root = parse(p)
            model = root.findtext("PropertyGroup/Model")
            items = {e.get("Include").replace(chr(92), "/") for e in root.findall(".//Content")}
            expected = {f"{x.parent.name}/{x.stem}" for x in (META / model / model).glob("Ax*/*.xml")}
            self.assertTrue(expected)
            self.assertEqual(items, expected)

    def test_label_references(self):
        labels = next(META.rglob("*.label.txt")).read_text().splitlines()
        keys = {line.split("=")[0] for line in labels}
        self.assertEqual(len(labels), len(keys))
        for path in self.docs:
            self.assertFalse(set(re.findall(r"@FAZ:(\w+)", path.read_text())) - keys, path)

    def test_table_references(self):
        for (kind, name), table in self.objects.items():
            if kind != "AxTable":
                continue
            fields = {f.findtext("Name") for f in table.find("Fields")}
            for idx in table.findall(".//AxTableIndexField"):
                self.assertIn(idx.findtext("DataField"), fields | {"CreatedDateTime"})
            for rel in table.findall(".//AxTableRelationConstraint"):
                self.assertIn(rel.findtext("Field"), fields)
            for tag, target in [("EnumType","AxEnum"), ("ExtendedDataType","AxEdt")]:
                for ref in table.iter(tag):
                    if ref.text.startswith("FAZ"):
                        self.assertIn((target, ref.text), self.objects)
        case = self.objects["AxTable", "FAZDeliveryCase"]
        self.assertEqual(case.findtext(".//AxTableIndex/AllowDuplicates"), "No")
        self.assertEqual(case.findtext(".//AxTableIndexField/DataField"), "SourceLine")

    def test_navigation_and_roles(self):
        for (kind, name), root in self.objects.items():
            if kind.startswith("AxMenuItem"):
                target = {"Form":"AxForm", "Class":"AxClass", "SSRSReport":"AxReport"}[root.findtext("ObjectType")]
                self.assertIn((target, root.findtext("Object")), self.objects)
            for control in root.iter():
                item = control.findtext("MenuItemName")
                if item:
                    self.assertIn(("AxMenuItem" + control.findtext("MenuItemType", "Display"), item), self.objects)
            for point in root.iter("AxSecurityEntryPointReference"):
                self.assertIn(("Ax"+point.findtext("ObjectType"), point.findtext("ObjectName")), self.objects)
            for ref in ("AxSecurityDuty", "AxSecurityPrivilege"):
                for entry in root.iter(ref+"Reference"):
                    self.assertIn((ref, entry.findtext("Name")), self.objects)
        officer = self.objects["AxSecurityPrivilege", "FAZDeliveryOfficerPrivilege"]
        self.assertNotIn("FAZDeliveryClose", [e.text for e in officer.iter("ObjectName")])

    def test_entity_and_form_fields(self):
        for (kind, name), root in self.objects.items():
            if kind not in {"AxForm", "AxDataEntityView"}:
                continue
            if kind == "AxDataEntityView":
                self.assertEqual(root.findtext("IsReadOnly"), "Yes")
            for field in root.iter():
                ds, f = field.findtext("DataSource"), field.findtext("DataField")
                if ds and f:
                    table = self.objects["AxTable", ds]
                    self.assertIn(f, {e.findtext("Name") for e in table.find("Fields")} |
                                  {"CreatedBy", "CreatedDateTime", "DataAreaId"})

    def test_report_dataset(self):
        report = self.objects["AxReport", "FAZDeliveryReport"]
        rdl = ET.fromstring(report.findtext(".//Text"))
        cols = {e.get("Name") for e in rdl.findall(".//{*}Field")}
        self.assertTrue(cols)
        self.assertEqual(cols, {e.text for e in report.findall(".//AxReportDataSetField/Name")})
        tmp = self.objects["AxTable", "FAZDeliveryReportTmp"]
        self.assertEqual(cols, {e.findtext("Name") for e in tmp.find("Fields")})
        self.assertEqual(report.findtext(".//Query"), rdl.findtext(".//{*}CommandText"))

    def test_xpp_references(self):
        for root in self.docs.values():
            for method in root.iter("Method"):
                text = method.findtext("Source")
                self.assertEqual(text.count("{"), text.count("}"))
                self.assertIn(method.findtext("Name") if method.findtext("Name") != "classDeclaration" else "class ", text)
                for name, value in re.findall(r"(FAZ\w+)::(\w+)", text):
                    if ("AxEnum", name) in self.objects:
                        members = self.objects["AxEnum", name].findall(".//AxEnumValue/Name")
                    else:
                        members = self.objects["AxClass", name].findall(".//Method/Name")
                    self.assertIn(value, [m.text for m in members])

    def test_serialized_element_order(self):
        """F&O metadata files list these elements in a fixed order. A misplaced one can be ignored on load."""
        order = {
            "AxTable": ["Name", "SourceCode", "Label", "SubscriberAccessLevel", "CreatedBy", "CreatedDateTime",
                        "TableType", "DeleteActions", "FieldGroups", "Fields", "FullTextIndexes", "Indexes",
                        "Mappings", "Relations", "StateMachines"],
            "AxDataEntityView": ["Name", "SourceCode", "Label", "SubscriberAccessLevel", "EntityCategory", "IsPublic",
                                 "IsReadOnly", "PrimaryCompanyContext", "PrimaryKey", "PublicCollectionName",
                                 "PublicEntityName", "DeleteActions", "FieldGroups", "Fields", "Keys", "Mappings",
                                 "Ranges", "Relations", "StateMachines", "ViewMetadata"],
            "Grant": ["Correct", "Create", "Delete", "Read", "Update"],
        }
        for path, root in self.docs.items():
            for e in root.iter():
                if e.tag in order:
                    tags = [c.tag for c in e]
                    self.assertEqual(tags, [t for t in order[e.tag] if t in tags], path.name)

    def test_menu_buttons_and_extension_parent(self):
        kind = "{http://www.w3.org/2001/XMLSchema-instance}type"
        found = 0
        for path, root in self.docs.items():
            for e in root.iter():
                if e.tag in {"AxFormControl", "FormControl"} and e.find("MenuItemName") is not None:
                    found += 1
                    self.assertEqual(e.get(kind), "AxFormMenuFunctionButtonControl", path.name)
                    self.assertEqual(e.findtext("Type"), "MenuFunctionButton", path.name)
        self.assertEqual(found, 4)
        ext = self.objects["AxFormExtension", "PurchTable.FAZDeliveryManagement"]
        # Action pane tabs that published PurchTable extensions already use as a button group parent.
        self.assertIn(ext.findtext(".//AxFormExtensionControl/Parent"), {"General", "Manage", "PurchOrder"})

    def test_entity_leaves_company_to_the_platform(self):
        entity = self.objects["AxDataEntityView", "FAZDeliveryCaseEntity"]
        self.assertEqual(entity.findtext("PrimaryCompanyContext"), "DataAreaId")
        self.assertNotIn("DataAreaId", [f.findtext("Name") for f in entity.find("Fields")])

    def test_retry_and_deleted_lines(self):
        def source(cls, method):
            return next(m.findtext("Source") for m in self.objects["AxClass", cls].iter("Method")
                        if m.findtext("Name") == method)
        evaluate = source("FAZDeliveryService", "evaluate")
        # Locals survive X++ retry, so a stale note would log a second detection event.
        self.assertRegex(evaluate, r"try\s*\{\s*ttsbegin;\s*note = '';")
        for text in (evaluate, source("FAZDeliveryBatchService", "runScan")):
            self.assertIn("line.IsDeleted == NoYes::No", text)
