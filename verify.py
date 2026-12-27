"""Verify local release files without network or file changes."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def check(value, condition):
    if not value:
        raise SystemExit(f"Check failed: {condition}")


def verify_release():
    found = 0
    for entry in (ROOT / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        expected, relative = entry.split("  ", 1)
        file = (ROOT / relative).resolve(strict=True)
        check(file.is_relative_to(ROOT) and file.is_file(), relative)
        check(hashlib.sha256(file.read_bytes()).hexdigest() == expected, relative)
        found += 1
    check(found >= 5, "release manifest")
    print(json.dumps({"verified_files": found}))



if __name__ == "__main__":
    verify_release()
