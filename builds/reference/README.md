# Static build comparison

This is a reference inventory, not recovered source code or a development plan. Both executables were inspected as files: their Windows PE headers and PyInstaller package tables were read, including the embedded Python module inventory. Neither executable nor any bundled code was run.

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

All 14 volumes for these two builds matched Drive's recorded MD5 hashes, and both split archives passed their CRC checks. See the [build notes](../README.md) for executable SHA-256 checksums. These checks establish transfer integrity, not publisher authenticity or malware safety.

## Where to look for another project

- **Site adapters:** [`src/extractor/`](../../src/extractor/) is the most useful source-level starting point. It shows how per-site adapters fit into a shared downloader interface. For a small example, start with [`file_downloader.py`](../../src/extractor/file_downloader.py). Some shared modules imported by these adapters, including `downloader`, `downloader_v3`, and `utils`, appear in both binaries but are not standalone source files in this checkout.
- **UI and localization:** [`translation/`](../../translation/) holds help, changelogs, Qt strings, and app message catalogs. The binaries list `hitomi_downloader_ui` and `hitomi_downloader_log_ui`; the inventory shows what was bundled, not how the interfaces behave.
- **Build differences:** The newer package lists `hitomi_cli`, `hitomi_popular`, and server submodules (`hitomi_server.api`, `hitomi_server.events`, and `hitomi_server.webkeys`) that are absent from the stable package's Python inventory. Both list `hitomi_server` itself. Module presence does not establish that a feature was enabled or exposed.

## Inventories

- [Stable payload (TSV)](stable-payload.tsv)
- [Test payload (TSV)](test-payload.tsv)

`PKG` rows list outer PyInstaller package entries; their kinds are the raw table codes (`s` script, `m` module, `b` binary, `x` data, `z` embedded Python archive). `PYZ` rows list entries in the embedded Python archive (`0` module, `1` package, `3` namespace package). `stored_bytes` is the size in the corresponding archive. `uncompressed_bytes` is left blank for `PYZ` rows because the inner table does not store that value. The `PYZ` itself also appears as a `PKG` row, so summing both sets double-counts the nested archive.

No executable, extracted bytecode, or decompiled implementation is included in these inventories. Check the applicable license or get permission before reusing or redistributing upstream material.
