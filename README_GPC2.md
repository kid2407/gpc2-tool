# Dragon Quest IX (European) GPC2 tool

A Python 3.10+ **standard-library-only** reader, extractor, editor, and repacker for GPC2 archives from the European Nintendo DS release of Dragon Quest IX. The library and CLI are both implemented in `gpc2.py`.

## Quick start

No installation is required. Place `gpc2.py` in a working directory and run:

```sh
python gpc2.py --help
python gpc2.py list itemdt.gp2
python gpc2.py verify itemdt.gp2
python gpc2.py extract itemdt.gp2 extracted/
```

On Windows, use `py -3 gpc2.py` if `python` is not available.

## Editing an existing member

```sh
python gpc2.py replace itemdt.gp2 itemdt_en.nat edited.nat itemdt_modified.gp2
```

The `itemdt_en.nat` argument is the **internal member name**. `edited.nat` is a local file containing its replacement **uncompressed** bytes. `itemdt_modified.gp2` is a new output archive. The tool does not modify the original archive.

## Directory-based workflow

```sh
python gpc2.py extract itemdt.gp2 extracted/
# Edit one or more files in extracted/
python gpc2.py pack itemdt.gp2 extracted/ itemdt_modified.gp2
```

By default, `pack` requires the same set of member names as the template archive. Use `--sync` to add and remove members to match the directory. Use `rebuild --replacements edited/` when you only want to supply the files that changed.

## Commands and flags

| Command | Purpose |
| --- | --- |
| `list ARCHIVE [--json]` | Show members, decompressed sizes, and index information |
| `verify ARCHIVE` | Parse and decode every member with this Python implementation |
| `extract ARCHIVE DIRECTORY [--force]` | Extract files, refusing to overwrite existing members by default |
| `rebuild ARCHIVE OUTPUT [--replacements DIR] [--add-new] [--remove NAME]` | Rebuild with optional bulk changes |
| `replace ARCHIVE MEMBER FILE OUTPUT` | Replace an existing member |
| `add ARCHIVE MEMBER FILE OUTPUT [--codec CODEC]` | Add a member |
| `remove ARCHIVE OUTPUT MEMBER [MEMBER ...]` | Remove one or more members |
| `pack ARCHIVE DIRECTORY OUTPUT [--sync]` | Rebuild using a directory and the original archive as template |

Writing commands also accept `--no-verify` and `--no-codec-fallback`. By default, the writer **reopens its output and compares all decoded members before writing**. Huffman compression may fall back to LZ77 if an edited member cannot be encoded with a suitable Huffman tree; use `--no-codec-fallback` to fail instead. The `--codec` option applies to **new** members and accepts `stored`, `lz77`, `huff4`, `huff8`, or `rle`.

## Python API

```python
from gpc2 import GPC2

archive = GPC2.open("itemdt.gp2")
print(archive.list())
original_bytes = archive.files["itemdt_en.nat"]

archive.replace("itemdt_en.nat", original_bytes.replace(b"old", b"new"))
archive.save("itemdt_modified.gp2")  # verify=True by default
```

- `GPC2(data)` parses raw archive bytes; `GPC2.open(path)` reads from disk.
- `archive.files` is a dictionary mapping member names to **decompressed** bytes.
- `archive.list()` returns member names in index order, not necessarily alphabetical order.
- `archive.replace(name, data)` updates an existing member; `archive.add(name, data, codec=None)` creates one; `archive.remove(name)` deletes one.
- `archive.extract_all(directory)` writes members to disk.
- `archive.save(path, *, allow_codec_fallback=True, verify=True)` rebuilds the archive. After saving, `archive.last_fallbacks` records any codec changes.
- **Do not mutate `archive.files` directly:** the writer tracks changes through `replace` and `add`, so direct mutation can reuse outdated compressed regions.

Member names must be ASCII, are case-sensitive, and may use `/` for subdirectories. Unsafe paths, duplicates, and filename CRC32 collisions are rejected. Saving an empty archive is not supported.

## Format and compatibility notes

The reader handles GPC2 headers, filename tables, CRC32-sorted indexes, member compression, and the stored-whole archive variant observed in supplied samples. Compression IDs: 0 stored, 1 LZ77, 2 Huffman-4, 3 Huffman-8, 4 RLE. The writer currently supports plain, Huffman-4, and Huffman-8 **index** encodings; some unusual index encodings may be readable but not writable. The tool uses an existing archive as its template and does **not** create a GPC2 from scratch.

Validated on 23 supplied archive samples (1,483 members total), plus independent extraction tests using the original Windows ArchiveTool for selected archives and modified members. A modified English `itemdt.gp2` was also observed to work in-game in melonDS. This is **not** a guarantee for every archive, modification, or ROM. In particular, adding members was confirmed in ArchiveTool on a small test archive, but not confirmed in-game.

`verify` is a **self-check**, not independent compatibility validation. It does not check that `.nat`, `.pac`, or other embedded game assets are semantically valid. The tool does not patch Nintendo DS ROMs.

## Errors and safety

- CLI errors print `gpc2: error: ...` to stderr and exit with status 1; successful commands exit 0.
- The CLI refuses to use the original archive as its output path.
- `extract` refuses to overwrite member files unless `--force` is provided.
- Output content verification occurs before the archive is written. **Atomic replacement of an existing output file is not yet implemented**; keep backups of important output files.
- No artificial decompression memory limit is imposed; use trusted archives.

## Tests

```sh
python -m unittest discover -p 'test_gpc2*.py' -q
```

The complete suite uses sample archive fixtures; some tests will not run if those fixtures are absent. For the CLI-only tests:

```sh
python -m unittest test_gpc2_cli -v
```

## License and distribution

No license has been assigned in this package. Decide on a license before public redistribution.
