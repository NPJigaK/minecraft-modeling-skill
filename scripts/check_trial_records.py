#!/usr/bin/env python3
"""Check comparative trial receipts against a complete public Git checkout."""

import hashlib
import json
import re
import subprocess
import sys
from functools import cache
from pathlib import Path

from check_public_records import GIT_ENV


EXAMPLES = "assets/examples"
GLIDER = f"{EXAMPLES}/grassland-creature-two-clients"
RIFLE = f"{EXAMPLES}/rx78-beam-rifle-model-comparison"
SKILL_PREFIX = ".agents/skills/minecraft-modeling-skill/"
FIRST_REVISION = "a824700df08f602ba813d0689bc6f7a43cc0f28b"
FIXED_REVISION = "a50facef6b05006cac7d51ea430164fed34fa0f9"
RIFLE_REVISION = "a2297a9d8dee53ab34ee7cc3149c334be435defe"
SHA256 = re.compile(r"[0-9a-f]{64}")
SKILL_INPUT_PATHS = {
    "README.ja.md",
    "README.md",
    "SKILL.ja.md",
    "SKILL.md",
    "assets/examples/field-satchel/comparison.png",
    "assets/examples/field-satchel/satchel.bbmodel",
    "assets/examples/field-satchel/satchel.png",
    "assets/examples/java-1.21.1/lantern-placed.png",
    "assets/examples/java-1.21.1/mariner-pack/assets/mariner/models/item/soundings_glass.json",
    "assets/examples/java-1.21.1/mariner-pack/assets/mariner/textures/block/harbor_lantern.png",
    "assets/examples/java-1.21.1/mariner-pack/assets/mariner/textures/item/soundings_glass.png",
    "assets/examples/java-1.21.1/mariner-pack/assets/minecraft/models/block/lantern.json",
    "assets/examples/java-1.21.1/mariner-pack/assets/minecraft/models/item/spyglass.json",
    "assets/examples/java-1.21.1/mariner-pack/assets/minecraft/models/item/spyglass_in_hand.json",
    "assets/examples/java-1.21.1/mariner-pack/pack.mcmeta",
    "assets/examples/java-1.21.1/spyglass-first-person.png",
    "assets/examples/java-1.21.1/spyglass-third-person.png",
    "assets/examples/java-1.21.1/wing-mech-fabric/generate.py",
    "assets/examples/java-1.21.1/wing-mech-fabric/resources/assets/birdmechtrial/textures/entity/bird_mech.png",
    "assets/examples/java-1.21.1/wing-mech-fabric/resources/fabric.mod.json",
    "assets/examples/java-1.21.1/wing-mech-fabric/src/trial/birdmech/BirdMechClient.java",
    "assets/examples/java-1.21.1/wing-mech-fabric/src/trial/birdmech/BirdMechMesh.java",
    "assets/examples/java-1.21.1/wing-mech-fabric/src/trial/birdmech/BirdMechModel.java",
    "assets/examples/java-1.21.1/wing-mech-folded.png",
    "assets/examples/java-1.21.1/wing-mech-folding.png",
    "assets/examples/java-1.21.1/wing-mech-open.png",
    "assets/examples/wing-mech/bird-mech-preview.png",
    "assets/examples/wing-mech/bird-mech.bbmodel",
    "assets/examples/wing-mech/bird-mech.png",
    "assets/examples/wing-mech/bird.gltf",
    "references/finish-quality.ja.md",
    "references/finish-quality.md",
    "references/modeling-decisions.ja.md",
    "references/modeling-decisions.md",
    "references/use-cases.ja.md",
    "references/use-cases.md",
    "scripts/check_model.py",
}

GLIDER_HEADINGS = {"README.md": "## Initial release criteria", "README.ja.md": "## 初版の公開条件"}
RIFLE_HEADINGS = {"README.md": "## Choosing an AI model", "README.ja.md": "## 制作に使うAIモデルの選び方"}
README_HEADINGS = {FIRST_REVISION: GLIDER_HEADINGS, FIXED_REVISION: GLIDER_HEADINGS, RIFLE_REVISION: RIFLE_HEADINGS}
RIFLE_INPUTS_WITHOUT_PUBLIC_BYTES = {
    "reference.png": "6e2980390d530d301302293f4f023bb33e03069999226060ee1a40d0fef829a6",
    "comparisons/minecraft-machinery.png": "7d1081f29fb4390daef8806833e3282efa88e3bba2908875b4d49f76445dc0dc",
    "comparisons/SOURCES.txt": "f38aede48181b53ee3e9c8508768e5f17150a1e36fe318fe35a214960bb2b723",
}
RIFLE_CLI_SHA256 = "c1ef067ded4f73a84d01bef762949b2003e0d69a12d08397b362b343c199d20a"
GLIDER_CASES = {
    "codex": ("meadow_glider", "_preview"),
    "copilot": ("grassland_glider", "_preview"),
    "codex-edits-copilot": ("grassland_glider", "_preview"),
    "copilot-edits-codex": ("meadow_glider", "_preview"),
    "fixed-comparisons/codex": ("meadow-glider", "-preview"),
    "fixed-comparisons/copilot": ("dunewing", "-preview"),
}
HANDOFF_SOURCE = {"codex-edits-copilot": "copilot", "copilot-edits-codex": "codex"}
RIFLE_OUTPUTS = {
    "gpt-6.2-astra": {
        "beam_rifle.bbmodel", "beam_rifle.png", "beam_rifle_preview.png", "RX-78-2_Java_1.21.1.zip",
    },
    "gpt-6.2-sol": {
        "assets/gundam_prop/models/item/rx78_beam_rifle.json",
        "assets/gundam_prop/textures/item/rx78_beam_rifle.png",
        "preview.png",
        "rx78_beam_rifle.bbmodel",
    },
}
RIFLE_READBACK_MODELS = {
    "finished": "finished/beam_rifle.bbmodel",
    "astra": "astra/beam_rifle.bbmodel",
    "sol": "sol/rx78_beam_rifle.bbmodel",
}


class GitError(Exception):
    """A Git snapshot or blob could not be read."""


def trial_readme(data, revision, path):
    """Reproduce the two historical workspace packagers, independent of host OS."""
    heading = README_HEADINGS[revision][path]
    prefix, separator, _ = data.partition(heading.encode("utf-8"))
    if not separator:
        raise ValueError(f"Missing README cutoff {heading!r}")
    if revision in (FIRST_REVISION, FIXED_REVISION):
        # The packager wrote the LF Git prefix in Windows text mode.
        return prefix.decode("utf-8-sig").replace("\n", "\r\n").encode("utf-8")
    return prefix.rstrip() + b"\n"


def fingerprint(stream):
    digest = hashlib.sha256()
    size = 0
    for chunk in iter(lambda: stream.read(65536), b""):
        size += len(chunk)
        digest.update(chunk)
    return size, digest.hexdigest()


class GitFiles:
    def __init__(self, root):
        self.root = root

    def git(self, *args):
        result = subprocess.run(
            ["git", *args], cwd=self.root, env=GIT_ENV, capture_output=True,
        )
        if result.returncode:
            raise GitError(f"Git {args[0]} failed")
        return result.stdout

    @cache
    def tree(self, revision):
        files = {}
        for entry in self.git("ls-tree", "-rz", "--full-tree", revision).split(b"\0"):
            if entry:
                header, path = entry.split(b"\t", 1)
                mode, kind, oid = header.split()
                if kind == b"blob" and mode in {b"100644", b"100755"}:
                    files[path] = oid.decode("ascii")
        return files

    def oid(self, revision, path):
        return self.tree(revision).get(path.encode("utf-8"))

    @cache
    def fingerprint(self, oid):
        with subprocess.Popen(
            ["git", "cat-file", "blob", oid], cwd=self.root, env=GIT_ENV,
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
        ) as reader:
            result = fingerprint(reader.stdout)
        if reader.returncode:
            raise GitError("required Git blob unavailable")
        return result


def unique_object(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate JSON object key")
    return result


def is_sha256(value):
    return isinstance(value, str) and SHA256.fullmatch(value) is not None


class Check:
    def __init__(self, files, head):
        self.files = files
        self.head = head
        self.errors = 0
        self.excerpts = 0
        self.unpublished = 0
        self.matched = 0

    def report(self, kind, trial, path, expected, actual):
        print(f"{kind} [{trial}] {path}: expected {expected}, actual {actual}", file=sys.stderr)

    def fail(self, trial, path, expected, actual):
        self.errors += 1
        self.report("ERROR", trial, path, expected, actual)

    def outside_checkout(self, trial, path, expected):
        self.unpublished += 1
        self.report("UNPUBLISHED", trial, path, expected, "no public trial bytes")

    def record(self, trial, path):
        oid = self.files.oid(self.head, path)
        if oid is None:
            self.fail(trial, path, "public JSON record", "missing")
            return {}
        try:
            record = json.loads(self.files.git("cat-file", "blob", oid), object_pairs_hook=unique_object)
        except GitError:
            self.fail(trial, path, "public JSON record", "Git object unavailable")
            return {}
        except (UnicodeError, ValueError):
            self.fail(trial, path, "public JSON record", "invalid JSON")
            return {}
        if not isinstance(record, dict):
            self.fail(trial, path, "JSON object", "wrong JSON type")
            return {}
        return record

    def sha(self, trial, path, expected, *, revision=None, size=None, unpublished=False):
        if not is_sha256(expected):
            self.fail(trial, path, "recorded SHA-256", "missing or invalid digest")
            return
        try:
            oid = self.files.oid(revision or self.head, path)
            if oid is None:
                if unpublished:
                    self.outside_checkout(trial, path, expected)
                else:
                    self.fail(trial, path, expected, "missing from Git tree")
                return
            excerpt = path in README_HEADINGS.get(revision, {})
            if excerpt:
                content = trial_readme(self.files.git("cat-file", "blob", oid), revision, path)
                actual_size, actual = len(content), hashlib.sha256(content).hexdigest()
            else:
                actual_size, actual = self.files.fingerprint(oid)
        except GitError:
            self.fail(trial, path, expected, "required Git history or blob unavailable")
            return
        except ValueError as error:
            self.fail(trial, path, expected, str(error))
            return
        if size is not None and actual_size != size:
            self.fail(trial, path, f"{size} bytes and {expected}", f"{actual_size} bytes and {actual}")
        elif expected != actual:
            self.fail(trial, path, expected, actual)
        else:
            self.matched += 1
            if excerpt:
                self.excerpts += 1

    def skill(self, trial, revision, hashes):
        self.keys(trial, "Skill inputs", hashes, SKILL_INPUT_PATHS)
        try:
            self.files.git("merge-base", "--is-ancestor", revision, self.head)
        except GitError:
            self.fail(trial, "Skill revision", revision, "required Git history unavailable from HEAD")
            return
        for path in sorted(hashes.keys() & SKILL_INPUT_PATHS):
            self.sha(trial, path, hashes[path], revision=revision)

    def keys(self, trial, path, observed, required):
        missing = set(required) - observed.keys()
        for key in sorted(missing):
            self.fail(trial, f"{path}/{key}", "recorded entry", "missing")
        expected_count = len(required)
        if len(observed) != expected_count:
            self.fail(trial, path, f"{expected_count} entries", f"{len(observed)} entries")

    def cases(self, trial, path, entries, label, names):
        result = {}
        if isinstance(entries, list):
            for entry in entries:
                key = entry.get(label) if isinstance(entry, dict) else None
                if not isinstance(key, str) or key not in names or key in result:
                    self.fail(trial, path, "one row per documented case", "unexpected or duplicate case")
                    continue
                result[key] = entry
        self.keys(trial, path, result, names)
        return result


def mapping(value):
    return value if isinstance(value, dict) else {}


def verify_revision(check, trial, record_path, expected, actual):
    if actual != expected:
        public_actual = actual if isinstance(actual, str) and re.fullmatch(r"[0-9a-f]{40}", actual) else "missing or invalid revision"
        check.fail(trial, record_path, expected, public_actual)


def glider_filenames(case):
    stem, preview = GLIDER_CASES[case]
    return f"{stem}.bbmodel", f"{stem}.png", f"{stem}{preview}.png"


def check_glider_readbacks(check):
    trial = "Glider Blockbench readback"
    path = f"{GLIDER}/blockbench-readback.json"
    readbacks = check.record(trial, path)
    regular = {case: case for case in GLIDER_CASES if "/" not in case}
    fixed = {f"fixed-{case.split('/')[-1]}": case for case in GLIDER_CASES if "/" in case}
    for section, names in (("cases", regular), ("fixed_comparison_diagnostics", fixed)):
        rows = check.cases(trial, f"{path}/{section}", readbacks.get(section), "case", names)
        for label, row in rows.items():
            case = names[label]
            model, texture, _ = glider_filenames(case)
            model_record = mapping(row.get("model"))
            if model_record.get("filename") != model:
                check.fail(trial, f"{path}/{label}/model", model, "missing or unexpected filename")
            pngs = check.cases(trial, f"{path}/{label}/copied_pngs", row.get("copied_pngs"), "filename", {texture})
            check.sha(trial, f"{GLIDER}/{case}/{model}", model_record.get("sha256"))
            check.sha(trial, f"{GLIDER}/{case}/{texture}", pngs.get(texture, {}).get("sha256"))


def check_glider(check):
    runs_path = f"{GLIDER}/runs.json"
    poses_path = f"{GLIDER}/pose-evidence.json"
    runs = check.cases("Glider", runs_path, check.record("Glider", runs_path).get("runs"), "case", GLIDER_CASES)
    poses = check.record("Glider", poses_path)
    models = mapping(poses.get("models"))
    check.keys("Glider", poses_path, models, GLIDER_CASES)
    check.sha("Glider pose evidence", f"{GLIDER}/reference.png", poses.get("reference_sha256"))

    for trial, revision, directory in (
        ("Glider first drafts and handoffs", FIRST_REVISION, GLIDER),
        ("Glider fixed comparisons", FIXED_REVISION, f"{GLIDER}/fixed-comparisons"),
    ):
        snapshot = f"{directory}/snapshot.json"
        check.skill(trial, revision, check.record(trial, snapshot))

    for case, run in runs.items():
        trial = f"Glider {case}"
        fixed = case.startswith("fixed-comparisons/")
        directory = f"{GLIDER}/fixed-comparisons" if fixed else GLIDER
        revision = FIXED_REVISION if fixed else FIRST_REVISION
        verify_revision(check, trial, runs_path, revision, run.get("skill_revision"))
        source = HANDOFF_SOURCE.get(case)
        request = "handoff-request.txt" if source else "request.txt"
        for field, path in (
            ("request_sha256", f"{GLIDER}/{request}"),
            ("harness_sha256", f"{directory}/harness.txt"),
            ("skill_manifest_sha256", f"{directory}/snapshot.json"),
        ):
            check.sha(trial, path, run.get(field))
        evidence = mapping(models.get(case))
        if source:
            if evidence.get("base") != source:
                check.fail(trial, poses_path, f"handoff source {source}", "missing or unexpected source")
            received = mapping(run.get("received_files"))
            source_outputs = glider_filenames(source)
            check.keys(trial, f"{runs_path}/received_files", received, source_outputs)
            for name in source_outputs:
                check.sha(f"{trial} received", f"{GLIDER}/{source}/{name}", received.get(name))
        else:
            check.sha(trial, f"{GLIDER}/reference.png", run.get("reference_sha256"))

        outputs = glider_filenames(case)
        model, texture, _ = outputs
        checksums = mapping(run.get("files"))
        check.keys(trial, runs_path, checksums, outputs)
        for name in outputs:
            check.sha(trial, f"{GLIDER}/{case}/{name}", checksums.get(name))
        check.sha(f"{trial} pose evidence", f"{GLIDER}/{case}/{model}", evidence.get("saved_model_sha256"))
        check.sha(f"{trial} pose evidence", f"{GLIDER}/{case}/{texture}", evidence.get("external_png_sha256"))

    check_glider_readbacks(check)


def check_rifle(check):
    trial = "Rifle first drafts"
    record_path = f"{RIFLE}/run-record.json"
    record = check.record(trial, record_path)
    verify_revision(check, trial, record_path, RIFLE_REVISION, record.get("skill_revision"))
    inputs = mapping(record.get("input_files"))
    skill = {path[len(SKILL_PREFIX):]: digest for path, digest in inputs.items() if path.startswith(SKILL_PREFIX)}
    other_inputs = {path: digest for path, digest in inputs.items() if not path.startswith(SKILL_PREFIX)}
    check.skill(trial, RIFLE_REVISION, skill)
    public_inputs = ("request.txt", "harness.txt")
    check.keys(trial, f"{record_path}/input_files", other_inputs, (*public_inputs, *RIFLE_INPUTS_WITHOUT_PUBLIC_BYTES))
    for path in public_inputs:
        check.sha(trial, f"{RIFLE}/{path}", other_inputs.get(path))
    for path, original in RIFLE_INPUTS_WITHOUT_PUBLIC_BYTES.items():
        expected = other_inputs.get(path)
        if expected != original:
            check.fail(trial, f"{RIFLE}/{path}", original, expected if is_sha256(expected) else "missing or invalid digest")
        else:
            check.sha(trial, f"{RIFLE}/{path}", expected, unpublished=True)
    cli = record.get("cli_sha256")
    if cli == RIFLE_CLI_SHA256:
        check.outside_checkout(trial, "Codex CLI executable", cli)
    else:
        check.fail(trial, f"{record_path}/cli_sha256", RIFLE_CLI_SHA256,
                   cli if is_sha256(cli) else "missing or invalid digest")

    for case, run in check.cases(trial, record_path, record.get("results"), "model", RIFLE_OUTPUTS).items():
        submitted = mapping(run.get("submitted_files"))
        archived = mapping(run.get("archived_files"))
        paths = RIFLE_OUTPUTS[case]
        check.keys(case, f"{record_path}/submitted_files", submitted, paths)
        check.keys(case, f"{record_path}/archived_files", archived, paths)
        folder = case.rsplit("-", 1)[-1]
        for path in sorted(paths):
            check.sha(f"Rifle {case} submitted", f"{RIFLE}/{folder}/{path}", submitted.get(path))
            check.sha(f"Rifle {case} archived", f"{RIFLE}/{folder}/{path}", archived.get(path))

    trial = "Rifle finished model"
    verification = f"{RIFLE}/verification.json"
    verified = check.record(trial, verification)
    finished = mapping(verified.get("finished_files"))
    paths = RIFLE_OUTPUTS["gpt-6.2-astra"]
    check.keys(trial, f"{verification}/finished_files", finished, paths)
    for path in sorted(paths):
        row = mapping(finished.get(path))
        size = row.get("bytes")
        public_path = f"{RIFLE}/finished/{path}"
        if type(size) is not int or size < 0:
            check.fail(trial, public_path, "recorded byte count", "missing or invalid size")
        else:
            check.sha(trial, public_path, row.get("sha256"), size=size)

    readback = mapping(verified.get("readback"))
    check.keys("Rifle Blockbench readback", f"{verification}/readback", readback, RIFLE_READBACK_MODELS)
    for case, path in RIFLE_READBACK_MODELS.items():
        model = mapping(readback.get(case))
        check.sha(f"Rifle {case} Blockbench readback", f"{RIFLE}/{path}", model.get("model_sha256"))


def main():
    files = GitFiles(Path(__file__).resolve().parents[1])
    try:
        if files.git("rev-parse", "--is-shallow-repository").strip() == b"true":
            raise GitError("Git history unavailable in a shallow checkout. Fetch the full history.")
        head = files.git("rev-parse", "--verify", "HEAD^{commit}").strip().decode("ascii")
        check = Check(files, head)
        check_glider(check)
        check_rifle(check)
    except (GitError, OSError) as error:
        print(f"Trial record check could not complete: {error}", file=sys.stderr)
        return 2

    print(f"Trial records: {check.matched} matching checks including {check.excerpts} README excerpts, "
          f"{check.unpublished} unpublished inputs, {check.errors} errors.")
    return 1 if check.errors else 0


if __name__ == "__main__":
    sys.exit(main())
