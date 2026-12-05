# Static build comparison

Both executables were statically inspected and unpacked. The inventories and unpacking tool are tracked here at the repository root; the raw payloads are local-only. The Python code blobs are compiled data, not recovered `.py` source. Neither executable nor any bundled code was run.

| Property | Stable (`Hitomi latest`) | Test (`hitomi_downloader_GUI`) |
| --- | --- | --- |
| Windows target | x86-64 | x86-64 |
| File size | 129,776,817 bytes | 179,870,789 bytes |
| PE timestamp (UTC) | 2024-10-27 08:24:05 | 2026-11-15 04:31:33 |
| PE file version | `4.2.0.0` | `4.2.0.0` |
| Bundled Python | 3.8 (`python38.dll`) | 3.12 (`python312.dll`) |
| Qt binding | PyQt6 | PySide6 |
| PyInstaller application entry | `hitomi_downloader_GUI` | `hitomi_downloader_GUI` |
| Outer package entries (excludes runtime options) | 863 | 1,206 |
| Embedded Python archive entries | 1,459 | 1,347 |
| PE certificate table | Not present | Not present |

All 14 volumes for these two builds matched Drive's recorded MD5 hashes, and both split archives passed their CRC checks. The [SHA256SUMS](SHA256SUMS) file records the extracted executable hashes. These checks establish transfer integrity, not publisher authenticity or malware safety.

## Verify and unpack after merging or cloning

Restore the `.exe` files under `builds/stable/` and `builds/test/` using the [Drive extraction instructions](../builds/README.md). From the repository root with Python 3.11 or later:

```sh
python exe-reference/unpack.py --verify-only
```

That command needs no third-party packages. To unpack the verified files without running them:

```sh
python -m pip install "PyInstaller==6.22.3"
python exe-reference/unpack.py
```

The output goes under `exe-reference/payload/stable/` and `exe-reference/payload/test/`. Each has `pkg/` for the outer archive files and `pyz/` for the embedded Python blobs. Allow about 1 GB of free space for unpacking. The tool will not overwrite an existing output folder. The `payload/` output is ignored by Git and must be regenerated in a fresh clone; the inventories, unpacker, and checksum file remain available in Git. No GitHub Release or public binary download was created.

## Readable bytecode

See the [first-pass notes](READABLE.md) for symbol maps and disassembly of the GUI, UI, and search modules from both builds, plus the newer CLI and a small stable-build decompilation sample.

## Where to look for another project

Start with the [URL-to-download walkthrough](DOWNLOAD-FLOW.md) and [source-to-package map](source-map.tsv) to distinguish checked-in adapters from package-only application code.

- **Site adapters:** [`src/extractor/`](../src/extractor/) is the most useful source-level starting point. It shows how per-site adapters fit into a shared downloader interface. For a small example, start with [`file_downloader.py`](../src/extractor/file_downloader.py). Some shared modules imported by these adapters, including `downloader`, `downloader_v3`, and `utils`, appear in both binaries but are not standalone source files in this checkout.
- **UI and localization:** [`translation/`](../translation/) holds help, changelogs, Qt strings, and app message catalogs. The binaries list `hitomi_downloader_ui` and `hitomi_downloader_log_ui`; the inventory shows what was bundled, not how the interfaces behave.
- **Build differences:** The newer package lists `hitomi_cli`, `hitomi_popular`, and server submodules (`hitomi_server.api`, `hitomi_server.events`, and `hitomi_server.webkeys`) that are absent from the stable package's Python inventory. Both list `hitomi_server` itself. Module presence does not establish that a feature was enabled or exposed.

## Inventories

- [Stable payload (TSV)](stable-payload.tsv)
- [Test payload (TSV)](test-payload.tsv)

`PKG` rows list outer PyInstaller package entries; their kinds are the raw table codes (`s` script, `m` module, `b` binary, `x` data, `z` embedded Python archive). `PYZ` rows list entries in the embedded Python archive (`0` module, `1` package, `3` namespace package). `stored_bytes` is the size in the corresponding archive. `uncompressed_bytes` is left blank for `PYZ` rows because the inner table does not store that value. The `PYZ` itself also appears as a `PKG` row, so summing both sets double-counts the nested archive.

No executable, extracted bytecode, or decompiled implementation is included in these inventories. Check the applicable license or get permission before reusing or redistributing upstream material.
