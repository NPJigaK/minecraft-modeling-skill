import copy
import json
import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from check_scan import (
    BASELINE, INSTALL_ANALYZERS, INSTALL_COUNT, INSTALL_EXCLUSIONS, INSTALL_EXECUTABLES,
    INSTALL_MESSAGE, INSTALL_PATHS, INSTALL_REFERENCES,
    check_install, compare, signature,
)


class ScanReviewTest(unittest.TestCase):
    def setUp(self):
        self.today = date(2026, 12, 12)
        self.issue = {
            "id": "E2", "severity": "HIGH", "location": {"file": "check.py", "start_line": 8},
            "match_fingerprint": "fixed", "message": "Environment access", "evidence": {},
            "code_snippet": "read_environment()", "occurrences": [{}],
        }
        self.coverage = {
            "execution_successful": True, "coverage_percent": 98.0, "scanned_components": 98,
            "total_components": 100, "findings_before_filtering": 1, "findings_after_filtering": 1,
            "ledger_exceptions": [], "limitations": [],
            "analyzer_statuses": [{"analyzer_id": "artifact_integrity", "status": "completed"}],
            "references": [{"status": "resolved", "disposition": "analyzed", "target_path": "README.md"}],
        }
        self.report = {
            "skill": {"name": "minecraft-modeling-skill"}, "execution_successful": True,
            "metadata": {"skillspector_version": "2.13.9", "llm_requested": False},
            "issues": [self.issue], "analysis_completeness": self.coverage, "suppressed": [], "suppressed_count": 0,
        }
        self.summary = {
            "reports": [self.report], "scanned_count": 1, "findings_count": 1,
            "findings": self.report["issues"], "suppressed_count": 0, "suppressed_findings": [],
        }
        self.baseline = {
            "version": "2.13.9", "reviewed": "2026-12-12", "expires": "2027-06-12",
            "coverage_percent": 98.0, "scanned_components": 98, "references": {"README.md": 1},
            "completed_analyzers": ["artifact_integrity"], "limitations": [],
            "exceptions": [], "out_of_scope": [],
            "findings": [{"rule": "E2", "file": "check.py", "severity": "HIGH",
                          "signatures": [signature(self.issue)], "reason": "Git reads", "trigger": "New child"}],
        }

    def check(self):
        return compare(self.summary, self.baseline, self.today)

    def test_line_number_alone_does_not_reopen_a_review(self):
        self.issue["location"]["start_line"] = 90
        self.assertEqual(self.check(), ([], []))

    def test_new_high_blocks_and_new_medium_warns(self):
        self.issue["location"]["file"] = "other.py"
        self.assertIn("New HIGH", self.check()[0][0])
        self.issue["severity"] = "MEDIUM"
        errors, warnings = self.check()
        self.assertFalse(errors)
        self.assertIn("New MEDIUM", warnings[0])
        self.assertIn("no longer present", warnings[1])

    def test_evidence_changes_block_even_when_fingerprint_repeats(self):
        for key, value in (("code_snippet", "changed()"), ("evidence", {"source": "other"}),
                           ("occurrences", [{}, {}]), ("severity", "CRITICAL")):
            with self.subTest(key=key):
                original = self.issue[key]
                self.issue[key] = value
                self.assertIn("Changed", self.check()[0][0])
                self.issue[key] = original

    def test_one_review_does_not_cover_two_matches(self):
        self.report["issues"].append(copy.deepcopy(self.issue))
        self.summary["findings_count"] = 2
        self.coverage["findings_before_filtering"] = self.coverage["findings_after_filtering"] = 2
        self.assertEqual(len(self.check()[0]), 1)

    def test_review_expires_at_start_of_expiry_day(self):
        self.today = date(2027, 6, 12)
        self.assertIn("expired", self.check()[0][0])

    def test_coverage_loss_and_new_limitations_warn(self):
        self.coverage.update(coverage_percent=97.0, scanned_components=97)
        self.coverage["ledger_exceptions"].append({"path": "icon.png", "reason_code": "opaque_content"})
        self.coverage["references"][0]["status"] = "unresolved"
        errors, warnings = self.check()
        self.assertFalse(errors)
        self.assertEqual(len(warnings), 3)

    def test_incomplete_or_incomparable_report_blocks(self):
        for item, key, value in (
            (self.summary, "scanned_count", 0), (self.summary, "findings_count", 0),
            (self.summary, "suppressed_count", 1), (self.report, "execution_successful", False),
            (self.summary, "findings", [self.issue, self.issue]), (self.report, "suppressed", [self.issue]),
            (self.report, "suppressed_count", 1), (self.coverage, "findings_before_filtering", 2),
            (self.report["metadata"], "skillspector_version", "other"), (self.coverage, "coverage_percent", 100),
        ):
            with self.subTest(key=key), self.assertRaises(ValueError):
                original = item[key]
                item[key] = value
                try:
                    self.check()
                finally:
                    item[key] = original

    def test_replaced_reference_and_degraded_analyzer_warn_even_at_same_percentage(self):
        self.baseline["references"]["LICENSE"] = 1
        self.coverage["references"].append(self.coverage["references"][0].copy())
        self.coverage["analyzer_statuses"][0]["status"] = "degraded"
        self.coverage["limitations"].append("Partial inspection")
        errors, warnings = self.check()
        self.assertFalse(errors)
        for expected in ("LICENSE", "artifact_integrity", "Partial inspection"):
            self.assertIn(expected, " ".join(warnings))

    def test_checked_in_reviews_have_evidence_and_a_renewal_condition(self):
        baseline = json.loads(BASELINE.read_text(encoding="utf-8"))
        self.assertLess(date.fromisoformat(baseline["reviewed"]), date.fromisoformat(baseline["expires"]))
        for row in baseline["findings"]:
            self.assertNotEqual(row["rule"], "E2", "Full environment inheritance must fail on recurrence")
            for key in ("rule", "file", "severity", "reason", "trigger", "signatures"):
                self.assertTrue(row[key])
            for digest in row["signatures"]:
                self.assertRegex(digest, "^[0-9a-f]{64}$")

    def install_report(self):
        self.issue.update(id="LP3", severity="MEDIUM", location={"file": "SKILL.md"}, message=INSTALL_MESSAGE)
        self.report["metadata"]["has_executable_scripts"] = True
        self.report["components"] = [{"path": path, "executable": path in INSTALL_EXECUTABLES}
                                     for path in sorted(INSTALL_PATHS)]
        self.coverage.update(
            coverage_percent=100.0, is_complete=True, fully_inspected_files=INSTALL_COUNT,
            scanned_components=INSTALL_COUNT, total_components=INSTALL_COUNT,
            partially_inspected_files=0, entirely_uninspected_files=0,
            analyzer_statuses=[{"analyzer_id": name, "status": "completed"} for name in INSTALL_ANALYZERS],
            scope_exclusions=[{"path": path, "reason_code": reason} for path, reason in INSTALL_EXCLUSIONS.items()],
            references=[{"status": "resolved", "disposition": "analyzed", "target_path": path}
                        for path, count in INSTALL_REFERENCES.items() for _ in range(count)],
        )
        self.report["risk_assessment"] = {"recommendation": "SAFE", "severity": "LOW", "score": 7}
        return self.summary

    def test_installation_has_its_own_gate(self):
        self.assertEqual((len(INSTALL_PATHS), len(INSTALL_EXCLUSIONS), INSTALL_COUNT), (149, 70, 79))
        self.assertEqual(len(INSTALL_EXECUTABLES), 5)
        self.assertEqual(sum(INSTALL_REFERENCES.values()), 40)
        summary = self.install_report()
        errors, warnings = check_install(summary, "2.13.9")
        self.assertFalse(errors)
        self.assertIn("LP3", warnings[0])
        self.report["issues"].clear()
        self.summary["findings_count"] = 0
        self.coverage["findings_before_filtering"] = self.coverage["findings_after_filtering"] = 0
        self.report["risk_assessment"]["score"] = 0
        self.assertEqual(check_install(summary, "2.13.9"), ([], []))

    def test_installation_fails_on_risk_coverage_or_scope_changes(self):
        summary = self.install_report()
        risk = self.report["risk_assessment"]
        for data, key, value in (
            (risk, "recommendation", "DO_NOT_INSTALL"), (risk, "score", 8), (risk, "severity", "CRITICAL"),
            (self.issue, "severity", "HIGH"), (self.issue, "id", "E2"),
            (self.issue, "message", "Capabilities detected: file_read, file_write, shell."),
            (self.coverage, "is_complete", False), (self.coverage, "scanned_components", 9),
            (self.report, "components", []), (self.report["components"][0], "path", "another-file"),
            (self.report["metadata"], "has_executable_scripts", False),
            (self.report["components"][0], "executable", True),
            (self.coverage["scope_exclusions"][0], "reason_code", "unreviewed"),
            (self.coverage, "analyzer_statuses", []), (self.coverage["analyzer_statuses"][0], "status", "degraded"),
            (self.coverage, "limitations", ["timeout"]), (self.coverage, "ledger_exceptions", [{}]),
            (self.coverage, "scope_exclusions", []), (self.coverage, "references", []),
            (self.coverage["references"][0], "status", "rejected"), (self.report, "suppressed_count", 1),
            (self.report["metadata"], "llm_requested", True), (summary, "scanned_count", 2),
        ):
            with self.subTest(field=key):
                original = data[key]
                data[key] = value
                with self.assertRaises(ValueError):
                    check_install(summary, "2.13.9")
                data[key] = original


if __name__ == "__main__":
    unittest.main()
