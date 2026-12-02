"""Offline behavior checks with fictional records."""

import csv
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


SKILL = Path(__file__).resolve().parents[1] / "skills/genealogy-evidence-research"
CEMETERY_COLS = [
    "Кладбище", "Фамилия", "Имя", "Отчество",
    "РоД", "РоМ", "РоГ", "Возраст", "СмД", "СмМ", "СмГ", "Фото",
]
SYNTHETIC_GEDCOM = """0 HEAD
1 SOUR EXAMPLE
1 SUBM @SUB1@
1 GEDC
2 VERS 5.5.1
2 FORM LINEAGE-LINKED
1 CHAR UTF-8
0 @SUB1@ SUBM
1 NAME Fictional Researcher
0 @I1@ INDI
1 NAME Jan /Nowak/
1 FAMS @F1@
0 @I2@ INDI
1 NAME Анна /Новак/
1 BIRT
2 DATE ABT 1901
2 SOUR @S1@
3 PAGE Folio 7, act 2
1 FAMC @F1@
0 @F1@ FAM
1 HUSB @I1@
1 CHIL @I2@
0 @S1@ SOUR
1 TITL Synthetic birth register
0 TRLR
"""


class Workflows(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.directory = Path(temporary.name)

    def cli(self, name, *args, exit_code=0):
        result = subprocess.run(
            [sys.executable, "-B", str(SKILL / "scripts" / name), *map(str, args)],
            text=True,
            encoding="utf-8",
            capture_output=True,
        )
        self.assertEqual(result.returncode, exit_code, result.stdout + result.stderr)
        return result.stdout

    def cemetery(self, rows):
        path = self.directory / "cemetery.csv"
        with path.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(CEMETERY_COLS)
            writer.writerows(rows)
        return path

    def append_register(self, path, **row):
        with path.open(encoding="utf-8", newline="") as stream:
            headers = next(csv.reader(stream))
        with path.open("a", encoding="utf-8", newline="") as stream:
            csv.DictWriter(stream, headers).writerow(row)

    def create_case(self):
        case = self.directory / "test-case"
        self.cli("init_case.py", "--case-dir", case, "--research-question", "Who was named in act 2?")
        return case

    def test_shared_stone_and_repeat_angles(self):
        path = self.cemetery([
            ["Example", "Новак", "Ян", "", "", "", 1901, "", "", "", 1970, "a.jpg, b.jpg"],
            ["Example", "Новак", "Анна", "", 29, 2, 1904, "", "", "", 1980, "a.jpg"],
            ["Example", "Новак", "Иван", "", "", "", "", 63, "", "", "", "b.jpg"],
        ])
        manifest = self.directory / "photos.txt"
        manifest.write_text("a.jpg\nb.jpg\ncontext.jpg\n", encoding="utf-8")
        original = path.read_bytes()
        out = json.loads(self.cli("check_cemetery_csv.py", path, "--manifest", manifest))
        self.assertEqual(out["rows"], 3)
        self.assertEqual(out["distinct_linked_photo_names"], 2)
        self.assertEqual(out["manifest"]["unlinked_names"], ["context.jpg"])
        self.assertEqual(out["issues"], [])
        self.assertEqual(path.read_bytes(), original)

    def test_csv_flags_possible_duplicate_and_impossible_dates(self):
        row = ["Example", "Nowak", "Jan", "", "", "", 1901, "", "", "", 1970, "a.jpg"]
        path = self.cemetery([
            row,
            [*row[:-1], "b.jpg, b.jpg"],
            ["Example", "Nowak", "Jan", "", "", "", 1905, "", "", "", 1973, "c.jpg"],
            ["Example", "Nowak", "Anna", "", "", "", 1980, "", "", "", 1970, "d.jpg"],
            ["Example", "Nowak", "Piotr", "", 29, 2, 1901, "", "", "", 1970, "e.jpg"],
        ])
        out = json.loads(self.cli("check_cemetery_csv.py", path, exit_code=1))
        issues = out["issues"]
        self.assertEqual({issue["kind"] for issue in issues}, {
            "possible_duplicate", "repeated_photo_in_row", "invalid_date_component", "birth_after_death",
        })
        duplicates = [issue["rows"] for issue in issues if issue["kind"] == "possible_duplicate"]
        self.assertEqual(duplicates, [[2, 3]])

    def test_case_initialization_preserves_existing_work(self):
        case = self.create_case()
        state = case / "research-state.md"
        state.write_text("Reviewed folios 7–8. Continue at 9.\n", encoding="utf-8")
        self.cli("init_case.py", "--case-dir", case, "--research-question", "Another question", exit_code=2)
        self.assertEqual(state.read_text(encoding="utf-8"), "Reviewed folios 7–8. Continue at 9.\n")

    def test_derivative_sources_are_one_chain(self):
        case = self.create_case()
        for artifact, originality in [("A-0001", "image-of-original"), ("A-0002", "index")]:
            self.append_register(
                case / "artifact-register.csv", artifact_id=artifact, originality=originality,
                independence_group="birth-act-2", archival_reference="Fictional register, act 2",
            )
        self.append_register(
            case / "claims-register.csv", claim_id="C-0001", claim_text="Birth in 1901",
            artifact_ids="A-0001;A-0002", status="corroborated", rationale="Scan and its index",
        )
        audit = json.loads(self.cli("audit_evidence.py", "--case-dir", case, "--strict", "--json", exit_code=1))
        self.assertEqual(audit["errors"], [])
        self.assertTrue(any("C-0001" in warning and "corroborated" in warning for warning in audit["warnings"]))

    def test_gedcom_links_and_source_citation(self):
        path = self.directory / "tree.ged"
        path.write_text(SYNTHETIC_GEDCOM, encoding="utf-8")
        out = json.loads(self.cli("check_gedcom.py", path, "--json"))
        self.assertEqual(out["version"], "5.5.1")
        self.assertEqual(out["counts"], {"INDI": 2, "FAM": 1, "SOUR": 1})
        self.assertEqual(out["errors"], [])

        path.write_text(SYNTHETIC_GEDCOM.replace("1 CHIL @I2@", "1 CHIL @I99@"), encoding="utf-8")
        out = json.loads(self.cli("check_gedcom.py", path, "--json", exit_code=1))
        self.assertTrue(any("@I99@" in error for error in out["errors"]))

    def test_report_and_artifact_are_checked_locally(self):
        report = self.directory / "report.html"
        report.write_text(
            "<!doctype html><html><head><title>Example</title></head>"
            "<body><h1>Fictional family</h1><p>Birth register, folio 7.</p></body></html>",
            encoding="utf-8",
        )
        self.cli("build_pdf.py", "--html", report, "--check-only")
        self.assertFalse(report.with_suffix(".pdf").exists())

        fingerprint = json.loads(self.cli("hash_artifact.py", report, "--json"))
        self.assertEqual(fingerprint["sha256"], hashlib.sha256(report.read_bytes()).hexdigest())


if __name__ == "__main__":
    unittest.main()
