"""Generate local disassembly and symbol maps for selected Hitomi modules."""

import argparse
import io
from pathlib import Path
from tempfile import TemporaryDirectory

from PyInstaller.archive.readers import CArchiveReader
from xdis import iscode
from xdis.disasm import disco
from xdis.magics import by_version, magic2int
from xdis.unmarshal import load_code

from unpack import REFERENCE, verify

ENTRY = "hitomi_downloader_GUI"
SHARED = ("hitomi_downloader_ui", "hitomi_downloader_log_ui", "hitomi_searcher")
BUILDS = {"stable": ((3, 8), "PYZ-00.pyz"), "test": ((3, 12), "PYZ.pyz")}
FLOW = ("utils", "customWidget_new", "hitomi_downloader", "downloader", "downloader_v3")


def write_symbols(code, output, depth=0):
    """List the nested code objects without assuming they are all functions."""
    output.write(f"{code.co_firstlineno:>6}  {'  ' * depth}{code.co_name!r}\n")
    for constant in code.co_consts:
        if iscode(constant):
            write_symbols(constant, output, depth + 1)


def analyze(path, channel, output, modules):
    version, embedded_name = BUILDS[channel]
    archive = CArchiveReader(str(path))
    magic = by_version[".".join(map(str, version))]
    if archive.extract(embedded_name)[:8] != b"PYZ\x00" + magic:
        raise ValueError(f"Unexpected PYZ bytecode version: {channel}")
    archive_modules = archive.open_embedded_archive(embedded_name)
    output.mkdir()
    for name in (ENTRY, *modules):
        blob = archive.extract(name) if name == ENTRY else archive_modules.extract(name, raw=True)
        if blob is None:
            raise ValueError(f"Missing code blob: {channel}/{name}")
        code = load_code(io.BytesIO(blob), magic2int(magic), code_objects={})
        with (output / f"{name}.dis.txt").open("w", encoding="utf-8", errors="backslashreplace") as report:
            disco(version, code, None, out=report, magic_int=magic2int(magic))
        with (output / f"{name}.symbols.txt").open("w", encoding="utf-8") as report:
            report.write(f"{name} — CPython {version[0]}.{version[1]}\n")
            report.write("Line    Nested code object name\n")
            write_symbols(code, report)
    print(f"Analyzed {channel}: {1 + len(modules)} modules")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--flow", action="store_true", help="Generate download-flow reports in readable-flow/")
    args = parser.parse_args()
    output = REFERENCE / ("readable-flow" if args.flow else "readable")
    if output.exists() or output.is_symlink():
        parser.exit(1, f"Move existing reports before regenerating: {output}\n")
    paths = verify()
    with TemporaryDirectory(prefix=".bytecode-", dir=REFERENCE) as temporary:
        staging = Path(temporary) / "readable"
        staging.mkdir()
        for channel, path in paths.items():
            modules = FLOW if args.flow else SHARED
            if channel == "test":
                modules = (*modules, "hitomi_cli")
                if args.flow:
                    modules = (*modules, "cli_session")
            analyze(path, channel, staging / channel, modules)
        staging.rename(output)


if __name__ == "__main__":
    main()
