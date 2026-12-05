# Readable bytecode: first pass

The GUI entry point, main-window UI, log-window UI, and search module were disassembled for both builds. The newer build's CLI was also disassembled. Neither executable nor any recovered code was run.

| Topic | Module | What to look for in the symbol maps |
| --- | --- | --- |
| GUI entry and task wiring | `hitomi_downloader_GUI` | `read_config`, `createTask`, and `afterDownload` appear in both builds. The GUI listings are large; start with the symbol maps. |
| Widget setup and translation | `hitomi_downloader_ui` | Both contain `Ui_MainWindow` with `setupUi` and `retranslateUi`. |
| Small side-by-side example | `hitomi_downloader_log_ui` | The same three symbols appear in both builds. The stable build also has a source-like decompilation sample. |
| Search structure | `hitomi_searcher` | Both contain `search`, `load_json`, and `get_info`. The test build also contains `StatsModel` and MessagePack-related helpers. |
| Test-only CLI | `hitomi_cli` | `parse_args`, `read_urls`, `main`, and `run` are visible in the test build's map. |

These are observations from code-object names and bytecode, not proof of runtime behavior. A symbol map lists stored source line numbers and nested code objects; a disassembly lists VM instructions. Neither is original source.

## Open the local reports

- `readable/stable/` and `readable/test/`: `*.symbols.txt` are short navigation maps; `*.dis.txt` show the instructions.
- `readable/stable/hitomi_downloader_log_ui.decompiled.py`: one Python 3.8 module reconstructed with `decompyle3`. The output passed a Python syntax check but was not tested for runtime equivalence. The larger stable UI decompilation did not finish in the allotted time. The Python 3.12 test build has disassembly, not reconstructed source, in this pass.

The generated listings and source sample are local-only. This pass focuses on the Python layer and does not decompile the native Windows launcher or DLLs.

For the queue, worker, and transfer modules, see the [download-flow guide](DOWNLOAD-FLOW.md) and its `--flow` report mode.

## Regenerate the maps and disassembly

With Python 3.11 or later, first restore both executables using the [build instructions](../builds/README.md). In a virtual environment, run the following from the repository root:

```sh
python -m pip install "PyInstaller==6.22.3" "xdis==6.3.1"
python exe-reference/read_bytecode.py
```

The script checks both executable hashes and reads the archived bytecode directly, so it does not need a pre-existing `payload/` directory. It will not overwrite `readable/`; move that directory before regenerating. This command regenerates the maps and disassembly, not the separate decompiler sample.
