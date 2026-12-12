#!/usr/bin/env python3
"""Regenerate the bird mech trial assets in a temporary directory and check them."""

import argparse
import hashlib
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "assets" / "examples"
ORIGINALS = EXAMPLES / "wing-mech"
TRIAL = EXAMPLES / "java-1.21.1" / "wing-mech-fabric"
JAVA = Path("src/trial/birdmech/BirdMechMesh.java")
PNG = Path("resources/assets/birdmechtrial/textures/entity/bird_mech.png")
OUTPUTS = (JAVA, PNG)
REGENERATE = (
    f"python -X utf8 {(TRIAL / 'generate.py').relative_to(ROOT).as_posix()} "
    f"{ORIGINALS.relative_to(ROOT).as_posix()}"
)


class VerificationError(Exception):
    """The generated artifacts are stale or could not be verified."""


def regenerate(originals, directory):
    # The existing generator writes next to its own script.
    shutil.copyfile(TRIAL / "generate.py", directory / "generate.py")
    for output in OUTPUTS:
        (directory / output).parent.mkdir(parents=True, exist_ok=True)
    return subprocess.run(
        [sys.executable, "-B", "-X", "utf8", "generate.py", str(originals.resolve())],
        cwd=directory, capture_output=True, encoding="utf-8",
    )


def matches_checked_in(generated, checked_in):
    try:
        if generated.stat().st_size != checked_in.stat().st_size:
            return False
        with generated.open("rb") as new, checked_in.open("rb") as old:
            generated_digest = hashlib.file_digest(new, "sha256").digest()
            checked_in_digest = hashlib.file_digest(old, "sha256").digest()
        return generated_digest == checked_in_digest
    except FileNotFoundError:
        return False


def compile_java(directory):
    javac = shutil.which("javac")
    if javac is None:
        raise VerificationError("JDK 21 is required for --compile. Put its javac on PATH.")
    version = subprocess.run([javac, "-version"], capture_output=True, encoding="utf-8", errors="replace")
    reported_version = version.stdout.strip() or version.stderr.strip()
    if version.returncode or not re.fullmatch(r"javac 21(?:[.+-]\S+)?", reported_version):
        raise VerificationError(f"JDK 21 is required for --compile. Found {reported_version or javac}.")

    classes = directory / "classes"
    classes.mkdir()
    result = subprocess.run(
        [javac, "--release", "21", "-encoding", "UTF-8", "-proc:none",
         "-classpath", str(classes), "-d", str(classes), str(directory / JAVA)],
        capture_output=True, encoding="utf-8", errors="replace",
    )
    if result.returncode:
        details = result.stderr.rstrip() or result.stdout.rstrip()
        raise VerificationError(f"Could not compile {JAVA.name}:\n{details}")


def verify(originals, *, compile_mesh=False):
    with tempfile.TemporaryDirectory(prefix="bird-mech-") as temp:
        directory = Path(temp)
        result = regenerate(originals, directory)
        if result.returncode:
            details = result.stderr.rstrip() or result.stdout.rstrip()
            raise VerificationError(f"Bird mech generation failed:\n{details}")

        stale = [
            (TRIAL / output).relative_to(ROOT).as_posix()
            for output in OUTPUTS
            if not matches_checked_in(directory / output, TRIAL / output)
        ]
        if stale:
            messages = [f"Missing or stale generated artifact: {path}" for path in stale]
            messages.append(f"Regenerate from the repository root:\n  {REGENERATE}")
            raise VerificationError("\n".join(messages))
        if compile_mesh:
            compile_java(directory)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--compile", action="store_true", help="also compile the generated mesh with JDK 21")
    args = parser.parse_args()

    try:
        verify(ORIGINALS, compile_mesh=args.compile)
    except (OSError, VerificationError) as error:
        print(error, file=sys.stderr)
        return 1
    print(f"Regenerated {JAVA.name} and {PNG.name} match the checked-in files.")
    if args.compile:
        print(f"Generated {JAVA.name} compiled with JDK 21.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
