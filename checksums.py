"""Generate or verify SHA256SUMS from the Git index, including staged releases."""
import argparse
import hashlib
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="regenerate the local manifest")
    args = parser.parse_args()
    files = git("ls-files", "-z", "--", "*.hex").decode().split("\0")[:-1]
    readme = git("show", ":README.md").decode()
    missing = set(re.findall(r"[\w-]+_ATtiny\d+_v[\d.]+\.hex", readme)) - set(files)
    if missing:
        parser.error("README references missing firmware: " + ", ".join(sorted(missing)))

    lines = []
    for name in files:
        digest = hashlib.sha256(git("show", ":" + name)).hexdigest()
        lines.append(f"{digest}  {name}\n")
    manifest = ROOT / "SHA256SUMS"
    expected = "".join(lines).encode()
    if args.write:
        manifest.write_bytes(expected)
    elif not manifest.exists() or manifest.read_bytes() != expected:
        parser.error("Run python3 checksums.py --write after staging firmware changes")
    print(f"{len(files)} indexed firmware images, all README firmware references present")


if __name__ == "__main__":
    main()
