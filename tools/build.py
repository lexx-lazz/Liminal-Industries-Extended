"""Zip pack/ into a CurseForge import zip.

    run.bat build

Writes dist/Liminal-Industries-Extended-<version>.zip with the version from constants.py
stamped into manifest.json. Fixed timestamps and sorted entries, so the same files always
give the same bytes. Import it in the CurseForge app: Create Custom Profile -> Import.
"""

from __future__ import annotations

import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
import constants  # noqa: E402

PACK = ROOT / "pack"
DIST = ROOT / "dist"
STAMP = (2020, 1, 1, 0, 0, 0)


def add(zf: zipfile.ZipFile, name: str, data: bytes) -> None:
    info = zipfile.ZipInfo(name, date_time=STAMP)
    info.compress_type = zipfile.ZIP_DEFLATED
    info.external_attr = 0o644 << 16
    zf.writestr(info, data)


def main() -> None:
    manifest_path = PACK / "manifest.json"
    if not manifest_path.is_file():
        print("[ERROR] pack/manifest.json missing. Run: run.bat sync")
        sys.exit(1)
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["name"] = constants.PACK_NAME
    manifest["version"] = constants.APP_VERSION
    manifest["author"] = constants.PACK_AUTHOR

    DIST.mkdir(exist_ok=True)
    out = DIST / f"{constants.PACK_NAME.replace(' ', '-')}-{constants.APP_VERSION}.zip"
    count = 0
    with zipfile.ZipFile(out, "w") as zf:
        add(zf, "manifest.json", (json.dumps(manifest, indent=2) + "\n").encode("utf-8"))
        modlist = PACK / "modlist.txt"
        if modlist.is_file():
            add(zf, "modlist.txt", modlist.read_bytes())
        for f in sorted((PACK / "overrides").rglob("*")):
            if f.is_file():
                add(zf, f.relative_to(PACK).as_posix(), f.read_bytes())
                count += 1
    size = out.stat().st_size / (1024 * 1024)
    print(f"[build] {out.relative_to(ROOT)}  ({len(manifest['files'])} mods, {count} override files, {size:.1f} MB)")


if __name__ == "__main__":
    main()
