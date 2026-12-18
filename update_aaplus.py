#!/usr/bin/env python3
"""Preview or apply an AA+ update from PJ Naughter's official release ZIP."""

import argparse
import filecmp
import re
import shutil
import stat
import subprocess
import sys
import tempfile
from pathlib import Path
from zipfile import BadZipFile, ZipFile


RELEASE = "www.naughter.com/download/aaplus.zip"  # Linked from /aa.html.
REQUIRED = {"AA+.h", "AA+.htm", "AATest.cpp", "CMakeLists.txt"}


def version(vendor):
    match = re.search(rb"<title>\s*AA\+\s+v([\d.]+)\s*</title>",
                      (vendor / "AA+.htm").read_bytes(), re.IGNORECASE)
    if not match:
        raise ValueError(f"Could not identify the AA+ version in {vendor / 'AA+.htm'}.")
    return match[1].decode("ascii")


def update(root, archive, allow_http, apply):
    vendor = root / "aaplus"
    if not vendor.is_dir() or vendor.is_symlink():
        raise ValueError("Run the updater from the root of the AA checkout.")

    with tempfile.TemporaryDirectory(prefix=".aaplus-update-", dir=root) as work:
        work = Path(work)
        if archive is None:
            archive = work / "aaplus.zip"
            scheme = "http" if allow_http else "https"
            protocols = "=http,https" if allow_http else "=https"
            if allow_http:
                print("Warning: downloading over unauthenticated HTTP.", file=sys.stderr)
            result = subprocess.run(
                ["curl", "--disable", "-fsSL", "--proto", protocols,
                 "--proto-redir", protocols, "--max-time", "120",
                 "--max-filesize", str(128 * 1024**2), "-o", str(archive),
                 f"{scheme}://{RELEASE}"]
            )
            if result.returncode:
                raise ValueError("Download failed. Use --archive for a trusted local ZIP "
                                 "or --allow-http to explicitly permit an HTTP download.")

        staged = work / "incoming"
        staged.mkdir()
        with ZipFile(archive) as release:
            entries = release.infolist()
            names = {entry.filename for entry in entries}
            if not REQUIRED <= names or sum(e.file_size for e in entries) > 256 * 1024**2:
                raise ValueError("Expected a complete AA+ release ZIP under 256 MiB unpacked.")
            if len({name.lower() for name in names}) != len(entries):
                raise ValueError("Duplicate ZIP entries.")
            for entry in entries:
                name = entry.orig_filename
                kind = stat.S_IFMT(entry.external_attr >> 16)
                if (not re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_.+-]*", name)
                        or name.endswith(".") or kind not in (0, stat.S_IFREG)):
                    raise ValueError(f"Unexpected ZIP entry: {name!r}")
                with release.open(entry) as source, (staged / name).open("xb") as target:
                    shutil.copyfileobj(source, target)

        old = {file.name for file in vendor.iterdir()}
        new = {file.name for file in staged.iterdir()}
        changed = sum(
            not (vendor / name).is_file()
            or not filecmp.cmp(vendor / name, staged / name, shallow=False)
            for name in old & new
        )
        print(f"AA+ {version(vendor)} -> {version(staged)}: "
              f"{len(new - old)} added, {changed} changed, {len(old - new)} removed.")
        if old == new and not changed:
            return
        if not apply:
            print("Preview only. Pass --apply to replace aaplus/.")
            return

        if subprocess.check_output(
            ["git", "status", "--porcelain", "--untracked-files=all", "--ignored", "--", "aaplus/"],
            cwd=root,
        ):
            raise ValueError("aaplus/ has local changes or extra files; move or save them first.")
        backup = work / "previous"
        vendor.rename(backup)
        try:
            staged.rename(vendor)
        except BaseException:
            backup.rename(vendor)
            raise
        print("Updated aaplus/. No changes were staged or committed.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--archive", type=Path, help="use a trusted local ZIP")
    source.add_argument("--allow-http", action="store_true", help="allow unauthenticated HTTP")
    parser.add_argument("--apply", action="store_true", help="replace aaplus/ rather than preview")
    args = parser.parse_args()
    try:
        update(Path.cwd(), args.archive, args.allow_http, args.apply)
    except (OSError, ValueError, BadZipFile, RuntimeError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"Update failed: {error}\n")


if __name__ == "__main__":
    main()
