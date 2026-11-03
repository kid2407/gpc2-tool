# DQIX EU GPC2 CLI

Python 3.10+, standard library only. The command-line interface is built into `gpc2.py`.

## Commands

```bash
python gpc2.py --help
python gpc2.py list original.gp2
python gpc2.py list original.gp2 --json
python gpc2.py verify original.gp2
python gpc2.py extract original.gp2 extracted/
python gpc2.py extract original.gp2 extracted/ --force
python gpc2.py rebuild original.gp2 rebuilt.gp2
python gpc2.py replace original.gp2 itemdt_en.nat edited.nat modified.gp2
python gpc2.py add original.gp2 custom.bin custom.bin expanded.gp2 --codec lz77
python gpc2.py remove original.gp2 reduced.gp2 unwanted.bin
python gpc2.py pack original.gp2 extracted/ repacked.gp2
```

### Bulk editing

To replace multiple files, put edited files under a directory with the same member paths as the archive:

```bash
python gpc2.py rebuild original.gp2 modified.gp2 --replacements edited/
```

By default, unknown names in `edited/` are rejected. To add them:

```bash
python gpc2.py rebuild original.gp2 modified.gp2 --replacements edited/ --add-new --codec lz77
```

To add/remove files while packing a whole directory:

```bash
python gpc2.py pack original.gp2 extracted/ modified.gp2 --sync --codec lz77
```

Without `--sync`, `pack` requires an exact filename match with the template. `rebuild --replacements` changes only supplied members, retaining all other members.

### Options

- `--codec stored|lz77|huff4|huff8|rle`: compression for **new** members; omitted uses the archive's default.
- `--no-codec-fallback`: disallow fallback from Huffman to LZ77 when encoding a modified member fails.
- `--no-verify`: disable default post-build reopen and content comparison (not recommended).
- `--remove MEMBER`: repeatable with `rebuild`.
- `--force`: allow `extract` to overwrite existing files.
- `--json`: structured output for `list`.

### Important behavior and limits

- The output archive path must differ from the input path.
- `extract` refuses to overwrite existing member files unless `--force` is specified.
- `pack` **requires an existing GPC2 template**; it does not create archives from scratch.
- Member names are case-sensitive and use forward slashes for subdirectories.
- `verify` confirms the archive can be parsed and all members decompressed by this Python implementation; it is not an independent ArchiveTool or in-game check.
- Member changes may affect game behavior independently of archive validity.
- Some archive index codecs and uncommon GPC2 layouts may be unsupported.
- Command failures exit with code 1 and a concise error; `--help` exits with code 0.

### Tests

```bash
python -m unittest test_gpc2_cli -v
python -m unittest discover -p 'test_gpc2*.py' -q
```

The complete regression suite requires the test fixtures distributed alongside the project.
