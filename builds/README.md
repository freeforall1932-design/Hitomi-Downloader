# Windows builds

The extracted Windows packages are separate from the source tree. Both executables report file version `4.2.0.0`; the channel names below are a working classification based on the package names, contents, and executable timestamps, not signed release metadata.

| Folder | Google Drive archive | Parts | Executable timestamp (UTC) |
| --- | --- | --- | --- |
| `stable/` | `Hitomi latest.7z` | `.001`–`.006` | 2024-10-27 |
| `test/` | `hitomi_downloader_GUI.7z` | `.001`–`.008` | 2026-11-15 |

Each folder contains its own `hitomi_downloader_GUI.exe`. The stable package also includes `Readme.txt`. These files are local only: the executables exceed GitHub's 100 MiB per-file limit and are not tracked in Git. GitHub Releases can host files of this size, but no binaries have been published; redistribution permission has not been verified. No executable was run during extraction or inspection.

See the [static comparison and payload inventories](../exe-reference/README.md) for what each executable bundles.

## Restore the builds after a fresh clone

Download all parts of each set from Google Drive. Keep the original filenames and put all parts together under `downloads/`. From the repository root, run these commands with 7-Zip installed. Start with `.001`; 7-Zip reads the remaining parts automatically.

```sh
7z x "downloads/Hitomi latest.7z.001" -obuilds/stable
7z x "downloads/hitomi_downloader_GUI.7z.001" -obuilds/test
```

Verify the extracted files with `python exe-reference/unpack.py --verify-only` (Python 3.11+) or compare their hashes against [`exe-reference/SHA256SUMS`](../exe-reference/SHA256SUMS).

`source.7z.001`–`.011` was a TradingView package, not Hitomi source. It was extracted separately under the ignored `downloads/unrelated/TradingView-source/` directory and is not part of the Git tree.
