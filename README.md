# GPC2-Tool

This a small-ish python libary to work with the custom GPC2 archives that Dragon Quest IX: Sentinels of the Starry Skies uses.

This tool has been written with the help of AI, based off the existing [ArchiveTool](https://github.com/DQIX/ArchiveTool)

You can either use it in your code, or as a standalone script to pass parameters to.

## Command Line Options

```
Dragon Quest IX European GPC2 archive tool

positional arguments:
  {list,extract,verify,rebuild,replace,add,remove,pack}
    list                List members and archive properties
    extract             Extract members to a directory
    verify              Parse and decompress every member
    rebuild             Rebuild with optional replacements, additions and
                        removals
    replace             Replace one existing member
    add                 Add one new member
    remove              Remove one or more members
    pack                Pack a directory using an existing archive as a format
                        template

options:
  -h, --help            show this help message and exit
```

## Usage examples

### Replace the contents of a file within an archive

Command Line:
```bash
gpc2.py replace archive.gp2 "sklname_en.bin" "sklname_en_modified.bin" target_archive.gp2
```
Code:
```py
from gpc2 import GPC2

archive = GPC2(original_archive_bytes)

archive.replace("sklname_en.bin", modified_english_bytes)

modded_gp2_bytes = archive.to_bytes(verify=True)
```

### Extract the files inside an archive to a directory

Command Line:
```bash
gpc2.py extract archive.gp2 unpacked_archive_folder
```
Code:
```py
from gpc2 import GPC2

archive = GPC2(original_archive_bytes)

archive.extract_all("unpacked_archive_folder")
```
