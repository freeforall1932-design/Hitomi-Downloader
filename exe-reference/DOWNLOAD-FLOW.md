# From a URL to a download

The main path in both Windows builds is **submit → normalize → enqueue → start a task → resolve the files → transfer → report progress**. The GUI adds a queue item before a worker starts the transfer. The newer CLI reaches the same download engine without going through the GUI's button handler.

This is a static reading of the two verified packages, not a runtime trace. The line numbers below come from the bundled Python code objects; they are search anchors in the disassembly, not line numbers in this checkout. Some inputs, such as local paths and torrents, take other branches. No downloader code was run and no URLs were fetched for this analysis.

## GUI path in both builds

| Step | What the bytecode shows | Stable / test anchors |
| --- | --- | --- |
| **1. Accept and normalize** | The clipboard monitor calls `downButton`. The URL handler checks and classifies input, calls `utils.fix_url` with the input and selected type, and checks task identity and duplicates before adding a new item. The test build puts most of this logic in `_downButton` behind a wrapper. | `hitomi_downloader_GUI`: `clip_timer_event` 6373 / 8656; handler 2314 / 3094; `fix_url` call 2482 / 3275 |
| **2. Enqueue** | The handler builds a `customWidget_new.Item`, inserts it in the list, and calls `utils.enqueue(cw)`. `enqueue` hands the item to the queue; it does not carry out the download. | `hitomi_downloader_GUI`: enqueue call 2548 / 3356; `utils.enqueue` 770 / 877 |
| **3. Start a worker** | `ThreadSelector.run` gets an item from the queue and calls `start(event)`. `Item._start` starts the task thread for eligible items. In the GUI entry module, `Thread` is assigned to `utils.TaskThread`; its `_run` calls `hitomi_downloader.download_hitomi`. `Queue.get` handles admission checks including active-task limits. | GUI `ThreadSelector.run` 2098 / 2819 and `Thread._run` 2170 / 2924; `customWidget_new.Item._start` 773 / 1005; `utils.Queue.get` 712 / 810 |
| **4. Resolve and transfer** | `hitomi_downloader.download_hitomi` uses `Downloader.get` and starts the selected downloader. `utils.Downloader.start_` calls the adapter's `read`, uses its resolved `urls`, and prepares the work queue. Transfer-worker code references both `downloader` and `downloader_v3`; these are not the site adapters themselves. | `hitomi_downloader.download_hitomi` 563 / 894; `utils.Downloader.start_` 1470 / 1732; transfer worker `hitomi_downloader.Thread.run` 195 / `Thread._run` 363 |
| **5. Report progress and finish** | `update_pbar` reads task counters and updates progress widgets. `afterDownload` checks whether work is still active before handling configured completion actions; it is not the file-transfer routine. | `hitomi_downloader_GUI`: `update_pbar` 6109 / 8278 and `afterDownload` 5076 / 6487 |

Two similarly named functions are easy to confuse with this path: GUI `createTask` opens a file picker and can create entries for existing files; `dataDownload` calls the search module's data download routine. Neither is the normal URL-to-transfer entry point.

## Test-build CLI

`hitomi_cli.main` calls `parse_args` and `read_urls`, then hands the collected inputs to `cli_session.run`. `cli_session.Session.run_task` resolves the downloader type and calls `hitomi_downloader.download_hitomi`; this is the same engine entry point the GUI task thread calls. See `hitomi_cli` lines **241**, **270**, and **502** and `cli_session` lines **1033**, **1373**, and **1547**. Neither CLI module is listed in the stable inventory.

## Source map: what can be read directly

The [source map (TSV)](source-map.tsv) joins the files in `src/` to the two package inventories by Python module name. It covers the union of the checked-in Python files, packaged `extractor.*` entries, and selected app modules used by this flow. `PKG` is an outer executable script, `PYZ` is an embedded Python module or package, and `-` means no corresponding entry was found. A matching name is not proof that the source and bytecode are the same revision.

- **Adapters:** All **72** source modules have a name match in the stable build; **65** also match the test build. The inventories list **85** stable and **89** test `extractor.*` entries in total. The source tree therefore covers much of the adapter layer, not the complete application.
- **Start here:** [`file_downloader.py`](../src/extractor/file_downloader.py) shows `fix_url`, an adapter's `read`, and the creation of `File` entries in `self.urls`. [`flickr_downloader.py`](../src/extractor/flickr_downloader.py) shows enumeration separated from lazy resolution in a `File` subclass. Both names appear in both builds.
- **Use the bytecode reports for the rest:** the GUI entry, `utils`, `customWidget_new`, `hitomi_downloader`, `downloader`, and `downloader_v3` are present in both packages but have no equivalent `.py` files under the main `src/` tree. `hitomi_cli` and `cli_session` are likewise package-only in the test build. The older source snapshot is intentionally excluded from the join.

For a separate project, the useful design distinction is to keep URL intake, adapter resolution, queue scheduling, transfer I/O, and progress reporting independently testable. A small fake adapter returning a single `File` record is enough to test that handoff without talking to a real site.

## Reproduce the evidence

The source-map check does not need the Windows packages or any Python dependencies:

```sh
python exe-reference/source_map.py --check
```

To rebuild the map after changing the source tree or inventories, run `python exe-reference/source_map.py > exe-reference/source-map.tsv` from the repo root. To inspect the bytecode behind the flow, restore the executables and install the tools in [the readable-bytecode guide](READABLE.md), then run:

```sh
python exe-reference/read_bytecode.py --flow
```

The report generator verifies both executable hashes before reading them. The command writes local `.symbols.txt` and `.dis.txt` reports under `exe-reference/readable-flow/{stable,test}/`; these generated listings are not part of Git. Start with the symbol maps, then search for the function and line anchor in the corresponding disassembly.
