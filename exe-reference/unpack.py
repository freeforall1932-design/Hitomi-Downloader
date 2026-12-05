"""Verify and unpack the two reference executables without running bundled code."""

import argparse
import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory

REFERENCE = Path(__file__).resolve().parent
ROOT = REFERENCE.parent
PAYLOAD = REFERENCE / "payload"
CHANNELS = ("stable", "test")


def verify():
    expected = {}
    for line in (REFERENCE / "SHA256SUMS").read_text(encoding="ascii").splitlines():
        digest, relative = line.split("  ", 1)
        expected[relative] = digest
    paths = {}
    for channel in CHANNELS:
        relative = f"builds/{channel}/hitomi_downloader_GUI.exe"
        path = ROOT / relative
        with path.open("rb") as source:
            actual = hashlib.file_digest(source, "sha256").hexdigest()
        if actual != expected[relative]:
            raise ValueError(f"SHA-256 mismatch: {relative}")
        print(f"SHA-256 OK: {relative}")
        paths[channel] = path
    return paths


def write_entry(directory, name, data):
    parts = name.replace("\\", "/").split("/")
    if any(part in ("", ".", "..") or ":" in part for part in parts):
        raise ValueError(f"Unsafe archive entry: {name!r}")
    path = directory.joinpath(*parts)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as target:
        target.write(data)


def unpack(paths):
    from PyInstaller.archive.readers import CArchiveReader

    if PAYLOAD.is_symlink():
        raise ValueError(f"Refusing symlink output directory: {PAYLOAD}")
    PAYLOAD.mkdir(exist_ok=True)
    for channel in paths:
        destination = PAYLOAD / channel
        if destination.exists() or destination.is_symlink():
            raise FileExistsError(f"Move existing output before unpacking: {destination}")

    with TemporaryDirectory(prefix=".unpack-", dir=PAYLOAD) as tmp:
        staging = Path(tmp)
        for channel, path in paths.items():
            output = staging / channel
            archive = CArchiveReader(str(path))
            module_count = 0
            for name, (_, _, size, _, kind) in archive.toc.items():
                data = archive.extract(name)
                if len(data) != size:
                    raise ValueError(f"Unexpected size for {channel}: {name}")
                write_entry(output / "pkg", name, data)
                if kind == "z":
                    embedded = archive.open_embedded_archive(name)
                    for module in embedded.toc:
                        raw = embedded.extract(module, raw=True)
                        if raw is None:  # Namespace package, no code blob.
                            continue
                        write_entry(output / "pyz" / name, f"{module}.marshal", raw)
                        module_count += 1
            print(f"Unpacked {channel}: {len(archive.toc)} package files, {module_count} Python blobs")
        for channel in paths:
            (staging / channel).rename(PAYLOAD / channel)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify-only", action="store_true", help="Check executable SHA-256 without unpacking")
    args = parser.parse_args()
    try:
        paths = verify()
        if not args.verify_only:
            unpack(paths)
    except (OSError, ValueError, ImportError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
