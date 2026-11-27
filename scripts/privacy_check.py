"""Supplemental staged-content and Git identity privacy gate."""
import re
import subprocess
import sys
from pathlib import Path

PATTERNS = {
    "personal email": re.compile(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}"),
    "machine path": re.compile(r"(?:/Users/|/home/)[A-Za-z0-9_.-]+|[A-Za-z]:\\Users\\[A-Za-z0-9_.-]+"),
    "private key": re.compile(r"-----BEGIN (?:[A-Z]+ )*PRIVATE KEY-----"),
    "credential pattern": re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|sk-[A-Za-z0-9_-]{20,}|\b\d{6,12}:[A-Za-z0-9_-]{30,}"),
}
NOREPLY = re.compile(r"(?:noreply@github\.com|[\w.+-]+@users\.noreply\.github\.com)", re.I)


def git(*args):
    return subprocess.check_output(["git", *args])


def findings(value):
    for label, pattern in PATTERNS.items():
        for match in pattern.finditer(value):
            if label == "personal email" and NOREPLY.fullmatch(match.group()):
                continue
            yield label


def main():
    failed = False
    mode = sys.argv[1] if len(sys.argv) == 2 else "--staged"
    if mode == "--staged":
        paths = git("diff", "--cached", "--name-only", "--diff-filter=ACMR", "-z").split(b"\0")
        read = lambda p: git("show", ":" + p)
    elif mode == "--tracked":
        paths = git("ls-files", "-z").split(b"\0")
        read = lambda p: Path(p).read_bytes()
    else:
        raise SystemExit("Use --staged or --tracked")
    for raw in filter(None, paths):
        try:
            path = raw.decode("utf-8")
            data = read(path).decode("utf-8")
            if "\0" in data:
                raise ValueError("binary file")
            for label in set(findings(path + "\n" + data)):
                print(f"FAIL: {label} in candidate file (value withheld)")
                failed = True
        except (UnicodeError, OSError, ValueError, subprocess.CalledProcessError):
            print("FAIL: unreadable or binary candidate (path withheld)")
            failed = True
    if mode == "--staged":
        for role in ("GIT_AUTHOR_IDENT", "GIT_COMMITTER_IDENT"):
            identity = git("var", role).decode().strip()
            match = re.search(r"<([^<>]+)>", identity)
            if not match or not NOREPLY.fullmatch(match.group(1)):
                print(f"FAIL: {role} email is not a recognized noreply address")
                failed = True
    if failed:
        raise SystemExit(1)
    print("Pattern checks passed; manual review still required.")


if __name__ == "__main__":
    main()
