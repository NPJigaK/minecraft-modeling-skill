#!/usr/bin/env python3
"""Compare a static SkillSpector checkout report with the reviewed findings."""

import argparse
import hashlib
import json
import math
import sys
from collections import Counter
from datetime import date, datetime, timezone
from pathlib import Path

from install_scope import COMPARISON, DESTINATIONS


BASELINE = Path(__file__).resolve().parents[1] / "docs" / "scan-baseline.json"
SEVERITIES = {"CRITICAL", "HIGH", "MEDIUM", "LOW", "INFO"}


def signature(issue):
    """Bind a decision to evidence, including context when a fingerprint repeats."""
    data = [issue[key] for key in ("match_fingerprint", "message", "evidence", "code_snippet")]
    # Line numbers vary when the enclosing document is edited.
    data.append(len(issue["occurrences"]))
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()


def validated_report(summary, version):
    if summary["scanned_count"] != 1 or len(summary["reports"]) != 1:
        raise ValueError("Expected exactly one scanned Skill.")
    report = summary["reports"][0]
    coverage = report["analysis_completeness"]
    metadata = report["metadata"]
    if (report["execution_successful"] is not True or coverage["execution_successful"] is not True
            or report["skill"]["name"] != "minecraft-modeling-skill"
            or metadata["skillspector_version"] != version or metadata["llm_requested"] is not False):
        raise ValueError("Expected a successful static scan of this Skill with the reviewed scanner version.")
    issues = report["issues"]
    if (not isinstance(issues, list) or issues != summary["findings"]
            or len(issues) != summary["findings_count"]
            or len(issues) != coverage["findings_before_filtering"]
            or len(issues) != coverage["findings_after_filtering"]
            or summary["suppressed_count"] != 0 or summary["suppressed_findings"] != []
            or report["suppressed_count"] != 0 or report["suppressed"] != []):
        raise ValueError("Incomplete or suppressed findings.")
    return report


INSTALL_REFERENCES = {
    "README.md": 1, "LICENSE": 1, "scripts/check_model.py": 1, "docs/examples.md": 8,
    "references/finish-quality.md": 4, "references/modeling-decisions.md": 11,
    "references/use-cases.md": 8, "assets/examples/field-satchel/satchel.bbmodel": 1,
    "assets/examples/rx78-shield/rx78-shield.bbmodel": 1,
    "assets/examples/rx78-hammer-shockwave/README.md": 1,
    "assets/examples/grassland-creature-two-clients/README.md": 2, COMPARISON + "README.md": 1,
}
# SkillSpector also reports each member of the two example resource packs.
PACK_MEMBERS = {
    COMPARISON + variant + "/RX-78-2_Java_1.21.1.zip!/" + member
    for variant in ("astra", "finished")
    for member in (
        "assets/minecraft/models/item/stick.json", "assets/rx78/models/item/base_stick.json",
        "assets/rx78/models/item/beam_rifle.json", "assets/rx78/textures/item/beam_rifle.png", "pack.mcmeta",
    )
}
INSTALL_PATHS = set(DESTINATIONS.values()) | PACK_MEMBERS
INSTALL_EXECUTABLES = {
    "scripts/check_model.py", "assets/examples/java-1.21.1/wing-mech-fabric/generate.py",
    "assets/examples/rx78-hammer-shockwave/paint.py", "assets/examples/rx78-hammer-shockwave/player.js",
    "assets/examples/rx78-hammer-shockwave/shockwave.js",
}
INSTALL_EXCLUSIONS = {
    path: "binary_text_projection" if path.endswith(".gif") else "binary_content"
    for path in INSTALL_PATHS if path.endswith((".png", ".mp4", ".gif"))
}
INSTALL_COUNT = len(INSTALL_PATHS) - len(INSTALL_EXCLUSIONS)
INSTALL_ANALYZERS = {
    "artifact_integrity", "behavioral_ast", "behavioral_taint_tracking", "mcp_least_privilege",
    "mcp_rug_pull", "mcp_tool_poisoning", "static_yara", "static_patterns_data_exfiltration",
    "static_patterns_prompt_injection", "static_patterns_tool_misuse", "static_patterns_supply_chain",
}
INSTALL_MESSAGE = ("Skill declares no tool scope ('permissions' or 'allowed-tools') but code capabilities "
                   "were detected: file_read, file_write.")


def check_install(summary, version):
    """Check the installed files independently of the full checkout's reviewed findings."""
    report = validated_report(summary, version)
    assessment = report["risk_assessment"]
    if (assessment["recommendation"] != "SAFE" or assessment["severity"] not in {"LOW", "NONE"}
            or not 0 <= assessment["score"] <= 7):
        raise ValueError("Installation assessment changed. Review the recommendation and risk score.")
    issues = report["issues"]
    if len(issues) > 1 or any(
        issue["id"] != "LP3" or issue["severity"] != "MEDIUM" or issue["location"]["file"] != "SKILL.md"
        or issue["message"] != INSTALL_MESSAGE for issue in issues
    ):
        raise ValueError("Unexpected finding in the installation package.")

    components = report["components"]
    if (Counter(item["path"] for item in components) != Counter(INSTALL_PATHS)
            or report["metadata"]["has_executable_scripts"] is not True
            or {item["path"] for item in components if item["executable"]} != INSTALL_EXECUTABLES):
        raise ValueError("Unexpected installation files or executable content.")
    coverage = report["analysis_completeness"]
    completed = {item["analyzer_id"] for item in coverage["analyzer_statuses"] if item["status"] == "completed"}
    if not INSTALL_ANALYZERS.issubset(completed):
        raise ValueError("Required installation analyzers did not complete.")
    if (coverage["is_complete"] is not True or coverage["coverage_percent"] != 100
            or coverage["scanned_components"] != INSTALL_COUNT or coverage["total_components"] != INSTALL_COUNT
            or coverage["fully_inspected_files"] != INSTALL_COUNT or coverage["partially_inspected_files"] != 0
            or coverage["entirely_uninspected_files"] != 0 or coverage["ledger_exceptions"] != []
            or coverage["limitations"] != []):
        raise ValueError("Incomplete installation scan or unexpected component count.")
    excluded = Counter((item["path"], item["reason_code"]) for item in coverage["scope_exclusions"])
    if excluded != Counter(INSTALL_EXCLUSIONS.items()):
        raise ValueError("Installation scan exclusions changed.")
    refs = coverage["references"]
    if (any(r["status"] != "resolved" or r["disposition"] != "analyzed" for r in refs)
            or Counter(r["target_path"] for r in refs) != INSTALL_REFERENCES):
        raise ValueError("Installation reference coverage changed.")
    return [], ["LP3 remains visible. Review file access before running scripts."] if issues else []


def compare(summary, baseline, today):
    report = validated_report(summary, baseline["version"])
    coverage = report["analysis_completeness"]
    issues = report["issues"]

    reviewed = date.fromisoformat(baseline["reviewed"])
    expires = date.fromisoformat(baseline["expires"])
    if reviewed > today or reviewed >= expires or not baseline["findings"]:
        raise ValueError("Invalid review period or empty baseline.")
    remaining = Counter()
    for row in baseline["findings"]:
        if not row["reason"].strip() or not row["trigger"].strip() or not row["signatures"]:
            raise ValueError("Missing review evidence, reason or trigger.")
        for digest in row["signatures"]:
            remaining[row["rule"], row["file"], row["severity"], digest] += 1

    errors, warnings = [], []
    if today >= expires:
        errors.append(f"Review expired on {expires}. Reassess the findings before renewal.")
    known = {(rule, path) for rule, path, _, _ in remaining}
    for issue in issues:
        rule, path, severity = issue["id"], issue["location"]["file"], issue["severity"]
        if severity not in SEVERITIES:
            raise ValueError("Unknown finding severity.")
        digest = signature(issue)
        key = rule, path, severity, digest
        if remaining[key] and severity != "CRITICAL":
            remaining[key] -= 1
            continue
        kind = "Changed or repeated" if (rule, path) in known else "New"
        messages = errors if severity in {"HIGH", "CRITICAL"} else warnings
        messages.append(f"{kind} {severity} {rule} in {path} (evidence {digest})")
    for (rule, path, _, _), count in remaining.items():
        if count:
            warnings.append(f"Reviewed {rule} evidence no longer present in {path}. Check scope before removal.")

    warnings.extend(coverage_warnings(coverage, baseline))
    return errors, warnings


def coverage_warnings(coverage, baseline):
    warnings = []
    percent = coverage["coverage_percent"]
    scanned, total = coverage["scanned_components"], coverage["total_components"]
    if (not math.isfinite(percent) or not 0 < scanned <= total
            or not 0 <= percent <= 100 or abs(percent - 100 * scanned / total) > 0.051):
        raise ValueError("Inconsistent component coverage.")
    if percent < baseline["coverage_percent"] or scanned < baseline["scanned_components"]:
        warnings.append(f"Coverage fell to {percent}% ({scanned}/{total} components).")
    exceptions = {(e["path"], e["reason_code"]) for e in coverage["ledger_exceptions"]}
    for path, reason in sorted(exceptions - {tuple(pair) for pair in baseline["exceptions"]}):
        warnings.append(f"New analysis limitation in {path} ({reason}).")
    completed = {a["analyzer_id"] for a in coverage["analyzer_statuses"] if a["status"] == "completed"}
    for name in sorted(set(baseline["completed_analyzers"]) - completed):
        warnings.append(f"Analyzer no longer completed its work ({name}).")
    for limit in sorted(set(coverage["limitations"]) - set(baseline["limitations"])):
        warnings.append(f"New scan limitation ({limit}).")

    targets = Counter()
    for ref in coverage["references"]:
        path = ref["target_path"]
        known_exclusion = ref["disposition"] == "out_of_scope" and path in baseline["out_of_scope"]
        if ref["status"] != "resolved" or (ref["disposition"] != "analyzed" and not known_exclusion):
            warnings.append(f"Unresolved or excluded reference to {path}.")
        targets[path] += 1
    for path in Counter(baseline["references"]) - targets:
        warnings.append(f"Fewer references to {path}. Review the change in scope.")
    return warnings


def annotate(level, text):
    # Keep each diagnostic on one line even for an unusual path in a pull request.
    safe = text.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")
    print(f"::{level}::{safe}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path, help="SkillSpector results.json")
    parser.add_argument("--install", action="store_true", help="require a complete SAFE installation scan")
    args = parser.parse_args()
    try:
        summary = json.loads(args.report.read_text(encoding="utf-8"))
        baseline = json.loads(BASELINE.read_text(encoding="utf-8"))
        if args.install:
            errors, warnings = check_install(summary, baseline["version"])
        else:
            errors, warnings = compare(summary, baseline, datetime.now(timezone.utc).date())
        report = summary["reports"][0]
        coverage = report["analysis_completeness"]
        print(f"Compared {len(report['issues'])} findings. Coverage {coverage['coverage_percent']}% "
              f"({len(coverage['ledger_exceptions'])} limitations). "
              f"Scanner recommendation {report['risk_assessment']['recommendation']!r}.")
    except (OSError, KeyError, ValueError, TypeError, AttributeError) as exc:
        annotate("error", f"Cannot compare SkillSpector reports. {exc}")
        return 2
    for warning in warnings:
        annotate("warning", warning)
    for error in errors:
        annotate("error", error)
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
