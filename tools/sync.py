"""Copy the CurseForge instance into pack/ as a CurseForge export.

    run.bat sync

Reads INSTANCE_DIR (from .env), then:
  - writes pack/manifest.json from the instance's minecraftinstance.json
    (every installed CurseForge mod, resource pack and shader pack, by project and file id)
  - mirrors the override folders into pack/overrides/, skipping files CurseForge
    downloads itself (anything in the manifest) and runtime junk.

pack/overrides/ is rebuilt from scratch each run, so a file deleted in the instance is
deleted here too. The instance is the source of truth: test there, then sync.
"""

from __future__ import annotations

import json
import os
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
import constants  # noqa: E402

PACK = ROOT / "pack"
OVERRIDES = PACK / "overrides"

# Folders the original Liminal Industries export shipped, plus defaultconfigs and
# shaderpacks (only non-CurseForge files from those two end up here).
OVERRIDE_DIRS = [
    "kubejs",
    "config",
    "defaultconfigs",
    "resourcepacks",
    "shaderpacks",
    "patchouli_books",
    "fancymenu_data",
]

# Runtime state that must not ship (relative to the instance, forward slashes).
SKIP = {
    "config/fancymenu/user_variables.db",
    "kubejs/data/.vscode",
    "fancymenu_data/fancymenu_temp",
    "fancymenu_data/cached_data",
    "fancymenu_data/last_world.fmdata",
}


def fail(msg: str) -> None:
    print(f"[ERROR] {msg}")
    sys.exit(1)


def main() -> None:
    inst = os.environ.get("INSTANCE_DIR", "").strip()
    if not inst:
        fail("INSTANCE_DIR is not set. Put it in .env (see .env.example).")
    inst_dir = Path(inst)
    meta_path = inst_dir / "minecraftinstance.json"
    if not meta_path.is_file():
        fail(f"No minecraftinstance.json in {inst_dir}")

    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    addons = meta.get("installedAddons") or []
    loader = (meta.get("baseModLoader") or {}).get("name")
    if not loader:
        fail("minecraftinstance.json has no baseModLoader")

    files = []
    managed_names = set()
    for a in addons:
        f = a.get("installedFile") or {}
        if not a.get("addonID") or not f.get("id"):
            fail(f"Addon without a CurseForge id: {f.get('fileName') or a}")
        files.append({"projectID": a["addonID"], "fileID": f["id"], "required": True})
        managed_names.add(f.get("fileName", ""))
    files.sort(key=lambda x: x["projectID"])

    manifest = {
        "minecraft": {
            "version": meta["gameVersion"],
            "modLoaders": [{"id": loader, "primary": True}],
        },
        "manifestType": "minecraftModpack",
        "manifestVersion": 1,
        "name": constants.PACK_NAME,
        "version": constants.APP_VERSION,
        "author": constants.PACK_AUTHOR,
        "files": files,
        "overrides": "overrides",
    }

    if OVERRIDES.exists():
        shutil.rmtree(OVERRIDES)
    OVERRIDES.mkdir(parents=True)

    copied = skipped = 0
    for top in OVERRIDE_DIRS:
        src_top = inst_dir / top
        if not src_top.is_dir():
            continue
        for src in sorted(src_top.rglob("*")):
            rel = src.relative_to(inst_dir).as_posix()
            if any(rel == s or rel.startswith(s + "/") for s in SKIP):
                skipped += 1
                continue
            if not src.is_file():
                continue
            # CurseForge downloads these itself (resource / shader packs in the manifest).
            if top in ("resourcepacks", "shaderpacks") and src.parent == src_top and src.name in managed_names:
                skipped += 1
                continue
            dst = OVERRIDES / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            copied += 1

    (PACK / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    mods = sorted(
        ((a.get("installedFile") or {}).get("fileName", ""), a["addonID"], a["installedFile"]["id"])
        for a in addons
    )
    lines = [f"{name}\tproject {pid}\tfile {fid}" for name, pid, fid in mods]
    (PACK / "modlist.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"[sync] {meta['gameVersion']} {loader}, {len(files)} CurseForge files")
    print(f"[sync] {copied} override files copied, {skipped} skipped")


if __name__ == "__main__":
    main()
