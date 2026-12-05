"""Join the checked-in source paths to the stable and test package inventories."""

import argparse
import csv
import io
from pathlib import Path
import sys

REFERENCE = Path(__file__).resolve().parent
ROOT = REFERENCE.parent
CORE = {
    "cli_session", "constants", "customWidget_new", "downloader", "downloader_v3",
    "extractor", "hitomi_cli", "hitomi_downloader", "hitomi_downloader_GUI",
    "hitomi_downloader_log_ui", "hitomi_downloader_ui", "hitomi_searcher", "utils",
}


def read_inventory(channel):
    modules = {}
    with (REFERENCE / f"{channel}-payload.tsv").open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source, delimiter="\t"):
            if row["archive"] == "PYZ" or (row["archive"] == "PKG" and row["kind"] == "s"):
                modules[row["name"]] = row["archive"]
    return modules


def render():
    source = {}
    for path in sorted((ROOT / "src").rglob("*.py")):
        parts = path.relative_to(ROOT / "src").with_suffix("").parts
        if parts[-1] == "__init__" and len(parts) > 1:
            parts = parts[:-1]
        source[".".join(parts)] = path.relative_to(ROOT).as_posix()

    stable = read_inventory("stable")
    test = read_inventory("test")
    adapters = {name for name in stable.keys() | test.keys() if name.startswith("extractor.")}
    output = io.StringIO()
    rows = csv.writer(output, delimiter="\t", lineterminator="\n")
    rows.writerow(("module", "source_path", "stable_archive", "test_archive"))
    for name in sorted(CORE | source.keys() | adapters):
        rows.writerow((name, source.get(name, "-"), stable.get(name, "-"), test.get(name, "-")))
    return output.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify the checked-in source-map.tsv")
    args = parser.parse_args()
    result = render()
    if args.check:
        if (REFERENCE / "source-map.tsv").read_text(encoding="utf-8") != result:
            parser.exit(1, "source-map.tsv is out of date\n")
        print("Source map matches the source tree and package inventories.")
    else:
        sys.stdout.write(result)


if __name__ == "__main__":
    main()
