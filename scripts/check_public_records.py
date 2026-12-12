#!/usr/bin/env python3
"""Check Git snapshots and commit history for private chat references."""

import argparse
import hashlib
import os
import re
import subprocess
import sys
from collections import Counter
from contextlib import contextmanager


ZERO_OIDS = {"0" * 40, "0" * 64}
PROCESS_ENV_NAMES = (
    "PATH", "HOME", "XDG_CONFIG_HOME", "TMPDIR", "TMP", "TEMP",
    "LANG", "LANGUAGE", "LC_ALL", "LC_CTYPE", "LC_MESSAGES",
)
WINDOWS_ENV_NAMES = (
    "SYSTEMROOT", "WINDIR", "COMSPEC", "PATHEXT", "USERPROFILE", "HOMEDRIVE", "HOMEPATH",
)
GIT_ENV_NAMES = (
    # Keep Git's repository, worktree, index and object lookups aligned with the caller.
    "GIT_DIR", "GIT_COMMON_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE",
    "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_SHALLOW_FILE",
    "GIT_CEILING_DIRECTORIES", "GIT_DISCOVERY_ACROSS_FILESYSTEM",
    # Keep configuration file selection, including where safe.directory is configured.
    "GIT_CONFIG_SYSTEM", "GIT_CONFIG_GLOBAL", "GIT_CONFIG_NOSYSTEM",
)
UUID = r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}"
UUID_CANDIDATE = re.compile(rf"(?i){UUID}")
# Fingerprints of identifiers removed from the historical prototype runs.
KNOWN_PRIVATE_IDS = {
    "12c541c516aa1c6be3c754dab6194adc98d1645352cf30009cb6098113620271",
    "2582dd66659185d6aa6df1cbf98bef799b81014791a61f3666b99b1e12e9fb86",
    "30fbb71f23c1bcf27cc283d2903ae1b688ea03f372c2dd1e6029687b94841ee8",
    "52fa7e0943c2e902962b194514b0e21db5a514605ed7ccdb6a6373bbbd3af985",
    "995221880ed0fea4e8f1e5536d71a0a69c77c59196c4a03cf940b2bf25dd3e82",
    "a4d2cdd355abbef3cb1d279b3730cf126ef0b57c52fdd665e290d1fd0c6d0fff",
}
CHAT_URL = re.compile(
    r"""(?ix)
    (?<![\w./@-])(?:https?://)?
    (?:
        (?:www\.)?(?:chatgpt\.com|chat\.openai\.com)/
        (?:g/[^/\s]+/)?(?:c|chat|share|codex/tasks)/
      | (?:www\.)?github\.com/copilot/
        (?:c|chat|chats|share|conversations|sessions|agents/(?:tasks|sessions)|tasks)/
      | (?:www\.)?copilot\.microsoft\.com/(?:chats?|conversations|sessions|shares?)/
      | (?:www\.)?claude\.ai/(?:chat|share|code/session)/
      | gemini\.google\.com/(?:app|share)/
    )[\w-]{6,}
    |
    (?<![\w./@-])codex://(?:threads?|chats?)/[\w-]{6,}
    |
    (?<![\w./@-])(?:https?://)?(?:www\.)?
    (?:github\.com/copilot/?|copilot\.microsoft\.com/?)
    \?(?:[^\s<>#"']*?&)?(?:conversation|session|thread|chat)[_-]?id=
    [\w-]{6,}
    """
)
CHAT_KIND = r"(?:session|thread|conversation|chat|セッション|スレッド|会話|チャット)"
VENDOR = r"(?:codex|(?:github[ ._-]*)?copilot|chatgpt|claude|cursor|gemini)"
LABEL_START = rf"(?<![^\W_])(?:{VENDOR}[ ._-]*)?{CHAT_KIND}"
MARKUP = r"""[\s`"'*]*"""
ID_FIELD = re.compile(
    rf"""(?ix)
    {LABEL_START}[ ._-]*(?P<field>id|uuid|url|uri|link)(?![\w-])
    {MARKUP}[:=：|]{MARKUP}
    (?P<value>[a-z][a-z0-9+.-]*://[^\s`"'<>]+|[a-z0-9_][a-z0-9_.-]{{5,}})
    (?![\w.(-])
    """
)
CONTEXT_UUID = re.compile(
    rf"""(?ix)
    {LABEL_START}(?:[ ._-]*(?:id|uuid))?(?![\w-])
    [\s`"'*:=：|()\[\]{{}}]{{0,32}}
    {UUID}(?![\w-])
    """
)
PREFIXED_ID = re.compile(
    r"(?i)(?<![\w-])(?:sess(?:ion)?|ses|thread|conv(?:ersation)?|chat|rollout)[_-]"
    r"(?=[\w-]{0,64}[0-9])[a-z0-9][a-z0-9_-]{11,}(?![\w-])"
)
REDACTIONS = {"redacted", "removed", "omitted", "unknown", "private", "anonymous"}


MAX_TEXT_BYTES = 8 * 1024 * 1024
SAMPLE_BYTES = 8192
CHUNK_BYTES = 65536


class CheckError(Exception):
    """The scan could not read a complete Git snapshot."""


def path_for_scan(path):
    # A host may start partway through a directory, tag or archive path.
    path = path.replace("\\", "/")
    return re.sub(r"(?<=/)(?=(?:[a-z0-9-]+(?:\.[a-z0-9-]+)+[/?]|codex:))", " ", path, flags=re.I)


def private_reference(text):
    text = text.replace(r"\/", "/")
    for description, pattern in (
        ("direct chat URL", CHAT_URL),
        ("chat identifier", CONTEXT_UUID),
        ("chat identifier", PREFIXED_ID),
    ):
        if match := pattern.search(text):
            return description, text.count("\n", 0, match.start()) + 1
    for match in ID_FIELD.finditer(text):
        value = match["value"]
        is_id_field = match["field"].lower() in {"id", "uuid"}
        if (is_id_field or "://" in value) and value.lower().rstrip(".") not in REDACTIONS:
            return "chat identifier field", text.count("\n", 0, match.start()) + 1
    for match in UUID_CANDIDATE.finditer(text):
        digest = hashlib.sha256(match[0].lower().encode("ascii")).hexdigest()
        if digest in KNOWN_PRIVATE_IDS:
            return "previously disclosed chat identifier", text.count("\n", 0, match.start()) + 1
    return None


def process_environment():
    names = PROCESS_ENV_NAMES + WINDOWS_ENV_NAMES if os.name == "nt" else PROCESS_ENV_NAMES
    return {name: os.environ[name] for name in names if name in os.environ}


def git_environment():
    return {
        **process_environment(),
        **{name: os.environ[name] for name in GIT_ENV_NAMES if name in os.environ},
        "GIT_NO_LAZY_FETCH": "1",
        "GIT_NO_REPLACE_OBJECTS": "1",
        "GIT_OPTIONAL_LOCKS": "0",
    }


GIT_ENV = git_environment()


def git_output(*args):
    result = subprocess.run(
        ["git", *args], env=GIT_ENV, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL
    )
    if result.returncode:
        raise CheckError(f"Git {args[0]} failed. Check the repository and requested revisions.")
    return result.stdout


def resolve_commit(revision):
    return git_output("rev-parse", "--verify", "--end-of-options", revision + "^{commit}").strip()


def snapshots(head, base):
    head = resolve_commit(head)
    if base is None:
        return [head]
    if git_output("rev-parse", "--is-shallow-repository").strip() == b"true":
        raise CheckError("History scans require a complete Git clone.")
    exclusion = [] if base in ZERO_OIDS else [b"^" + resolve_commit(base)]
    history = git_output("rev-list", head, *exclusion, "--").splitlines()
    # A ref moved back to an ancestor has an empty range. Its tree still needs checking.
    return history or [head]


def entries(commit):
    if commit is None:
        listing = git_output("ls-files", "--stage", "--full-name", "-z", "--", ":/")
    else:
        listing = git_output("ls-tree", "-r", "--full-tree", "-z", commit)
    for record in listing.split(b"\0"):
        if not record:
            continue
        metadata, path = record.split(b"\t", 1)
        mode, second, third = metadata.split()
        if commit is None and third != b"0":
            raise CheckError("Resolve the unmerged Git index entries before scanning.")
        if mode != b"160000":
            yield (second if commit is None else third), path


@contextmanager
def git_objects():
    with subprocess.Popen(
        ["git", "cat-file", "--batch"], env=GIT_ENV,
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
    ) as process:
        try:
            yield process.stdin, process.stdout
        finally:
            process.stdin.close()
    if process.returncode:
        raise CheckError("Git object reader failed.")


def text_encoding(sample):
    if sample.startswith((b"\xff\xfe", b"\xfe\xff")):
        return "utf-16"
    return None if b"\0" in sample else "utf-8"


def decode_text(data):
    """Use the same binary probe in Git snapshots and unpacked releases."""
    encoding = text_encoding(data[:SAMPLE_BYTES])
    if encoding is None:
        return None
    if len(data) > MAX_TEXT_BYTES:
        raise CheckError(f"Text exceeds the {MAX_TEXT_BYTES}-byte limit.")
    return data.decode(encoding, "replace")


def binary_kind(sample):
    # Never include an untrusted filename or extension in the summary.
    if sample.startswith(b"\x89PNG\r\n\x1a\n"):
        return "PNG"
    if sample.startswith((b"GIF87a", b"GIF89a")):
        return "GIF"
    if sample.startswith((b"PK\x03\x04", b"PK\x05\x06")):
        return "ZIP"
    if sample[4:8] == b"ftyp":
        return "ISO media"
    return "other"


def read_text(objects, oid, *, skipped=None):
    request, response = objects
    request.write(oid + b"\n")
    request.flush()
    line = response.readline(256)
    header = line.split()
    if (not line.endswith(b"\n") or len(header) != 3 or header[0] != oid
            or not header[2].isdigit()):
        raise CheckError("A required Git object was unavailable.")

    size = int(header[2])
    sample = response.read(min(SAMPLE_BYTES, size))
    if len(sample) != min(SAMPLE_BYTES, size):
        raise CheckError("Git returned incomplete object data.")
    binary = text_encoding(sample) is None
    if not binary and size > MAX_TEXT_BYTES:
        raise CheckError(f"Git text object {oid.decode('ascii')} exceeds the {MAX_TEXT_BYTES}-byte limit.")
    data = bytearray(sample)
    remaining = size - len(sample)
    while remaining:
        chunk = response.read(min(remaining, CHUNK_BYTES))
        if not chunk:
            raise CheckError("Git returned incomplete object data.")
        remaining -= len(chunk)
        if not binary:
            data.extend(chunk)
    if response.read(1) != b"\n":
        raise CheckError("Git returned incomplete object data.")
    if binary and skipped is not None:
        skipped[binary_kind(sample)] += 1
    return decode_text(data)


def scan(commits, include_messages):
    seen_blobs = set()
    seen_paths = set()
    skipped = Counter()
    failures = 0

    def report(finding, location):
        nonlocal failures
        if finding:
            category, line = finding
            print(f"{location}, line {line}: {category} (value withheld)", file=sys.stderr)
            failures += 1

    with git_objects() as objects:
        for commit in commits:
            snapshot = "staged index" if commit is None else f"commit {commit.decode('ascii')}"
            if include_messages:
                content = read_text(objects, commit)
                if content is None:
                    raise CheckError("Git commit message is binary.")
                message = content.partition("\n\n")[2]
                report(private_reference(message), f"{snapshot} message")
                del content, message
            for oid, path in entries(commit):
                location = f"{snapshot}, blob {oid.decode('ascii')}"
                if path not in seen_paths:
                    seen_paths.add(path)
                    report(private_reference(path_for_scan(os.fsdecode(path))), f"{location} path")
                if oid not in seen_blobs:
                    seen_blobs.add(oid)
                    text = read_text(objects, oid, skipped=skipped)
                    if text is not None:
                        report(private_reference(text), location)
                    del text
    if skipped:
        counts = ", ".join(f"{kind}={count}" for kind, count in sorted(skipped.items()))
        print(f"Skipped binary content in {sum(skipped.values())} unique blobs ({counts}).")
    return failures


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--staged", action="store_true", help="scan the Git index snapshot")
    parser.add_argument("--head", help="commit snapshot to scan (default: HEAD)")
    parser.add_argument(
        "--base",
        help="also scan commits reachable from head but not base; use a zero Git OID for all ancestors",
    )
    args = parser.parse_args()
    if args.staged and (args.head is not None or args.base is not None):
        parser.error("--staged cannot be combined with --head or --base")
    try:
        commits = [None] if args.staged else snapshots(args.head or "HEAD", args.base)
        failures = scan(commits, include_messages=args.base is not None)
    except CheckError as error:
        print(f"Public record check could not complete: {error}", file=sys.stderr)
        return 2
    except OSError:
        print("Public record check could not access Git.", file=sys.stderr)
        return 2
    if failures:
        print(f"Public record check failed with {failures} finding(s).", file=sys.stderr)
        return 1
    print("Public record check passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
