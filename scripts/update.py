#!/usr/bin/env python3
"""Render a pinned Homebrew formula from an authenticated ehbom manifest."""

import argparse
import hashlib
import os
from pathlib import Path
import re
import tempfile

ROOT = Path(__file__).resolve().parent.parent
REQUIRED = ("darwin-arm64", "darwin-amd64", "linux-arm64", "linux-amd64")
WINDOWS = ("windows-arm64", "windows-amd64")


def parse(version, manifest):
    if not re.fullmatch(r"(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){2}", version):
        raise ValueError("expected a stable version such as 0.1.0")
    names = {f"ehbom-{version}-{target}.tar.gz": target for target in REQUIRED}
    names.update({f"ehbom-{version}-{target}.zip": target for target in WINDOWS})
    entries = {}
    for line in manifest.read_text(encoding="ascii").splitlines():
        row = re.fullmatch(r"([a-f0-9]{64})  ([a-zA-Z0-9.-]+)", line)
        if not row or row[2] not in names:
            raise ValueError("malformed line, wrong version or unexpected asset")
        if row[2] in entries or row[1] in entries.values():
            raise ValueError("duplicate asset or digest")
        entries[row[2]] = row[1]
    missing = set(REQUIRED + WINDOWS) - {names[name] for name in entries}
    if missing:
        raise ValueError("missing platforms " + ", ".join(sorted(missing)))
    return entries


def verify_archives(directory, entries):
    for name, pinned in entries.items():
        archive = directory / name
        if not name.endswith(".tar.gz"):
            continue
        if archive.is_symlink() or not archive.is_file():
            raise ValueError(f"expected regular file {name}")
        checksum = hashlib.sha256(archive.read_bytes()).hexdigest()
        if checksum != pinned:
            raise ValueError(f"checksum mismatch for {name}")


def formula(version, entries):
    base = f"https://github.com/EmbedHarbor/ehbom/releases/download/v{version}"
    lines = [
        "class Ehbom < Formula",
        '  desc "Validate, repair and recheck software bills of materials offline"',
        '  homepage "https://github.com/EmbedHarbor/ehbom"',
        f'  version "{version}"',
        '  license "Apache-2.0"',
    ]
    for system, platform in (("macos", "darwin"), ("linux", "linux")):
        lines += ["", f"  on_{system} do"]
        for cpu, arch in (("arm", "arm64"), ("intel", "amd64")):
            filename = f"ehbom-{version}-{platform}-{arch}.tar.gz"
            lines += [
                f"    on_{cpu} do",
                f'      url "{base}/{filename}"',
                f'      sha256 "{entries[filename]}"',
                "    end",
            ]
        lines.append("  end")
    return "\n".join(lines) + """

  def install
    bin.install "ehbom"
    pkgshare.install "conformance", "testdata", "licenses", "internal"
    doc.install "NOTICE", "LICENSE", "README.md", "README.zh-CN.md", "docs"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/ehbom version")
    cp_r pkgshare/"testdata", testpath
    system "sh", pkgshare/"conformance/allow.sh", bin/"ehbom"
  end
end
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("version")
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--verify-archives", action="store_true",
                        help="verify all four tarballs beside SHA256SUMS")
    parser.add_argument("--check", action="store_true",
                        help="check the existing formula without writing files")
    args = parser.parse_args()
    path = ROOT / "Formula" / "ehbom.rb"
    try:
        entries = parse(args.version, args.manifest)
        if args.verify_archives:
            verify_archives(args.manifest.parent, entries)
        data = formula(args.version, entries).encode("ascii")
        if path.parent.is_symlink() or path.is_symlink():
            raise ValueError("refusing to follow formula symlinks")
        if args.check:
            if path.read_bytes() != data:
                raise ValueError("formula differs from release manifest")
            print("Formula matches all four release checksums")
            return
        path.parent.mkdir(exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as handle:
            tmp = Path(handle.name)
            handle.write(data)
        try:
            tmp.chmod(0o644)
            os.replace(tmp, path)
        finally:
            tmp.unlink(missing_ok=True)
    except (ValueError, OSError) as err:
        parser.error(str(err))


if __name__ == "__main__":
    main()
