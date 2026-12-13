"""Build everything a release needs into dist/.

    run.bat build

  Liminal-Industries-Extended-<v>.zip   the CurseForge import zip (new installs, mod changes)
  ...-<v>-patch-extract-into-profile.zip  only the files that changed, for an existing profile
  Update-Liminal-Industries-Extended-<v>.bat  the same patch as a double-click updater

The patch and updater are written only when an earlier release in dist/ has exactly the same
mods: CurseForge can't update an imported profile, and a patch can't add or remove mods.
Keep every released zip in dist/, because patches are worked out from them.

pack/overrides/ comes from the instance (run.bat sync) and pack/overlay/ holds files that
exist only in this repo; overlay wins. Fixed timestamps and sorted entries, so the same
files always give the same bytes.
"""

from __future__ import annotations

import io
import json
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
import constants  # noqa: E402
import updater  # noqa: E402

PACK = ROOT / "pack"
DIST = ROOT / "dist"
STAMP = (2020, 1, 1, 0, 0, 0)
SLUG = constants.PACK_NAME.replace(" ", "-")
VERSION = constants.APP_VERSION

# First version that carries VERSION_FILE, so the first one an updater can recognise.
FIRST_PATCHABLE = "1.0.0"
VERSION_FILE = "config/liminal-industries-extended.json"
TITLE_FILE = "config/fancymenu/options.txt"


def fail(msg: str) -> None:
    print(f"[ERROR] {msg}")
    sys.exit(1)


def vkey(v: str) -> tuple[int, ...]:
    return tuple(int(x) for x in v.split("."))


def add(zf: zipfile.ZipFile, name: str, data: bytes) -> None:
    info = zipfile.ZipInfo(name, date_time=STAMP)
    info.compress_type = zipfile.ZIP_DEFLATED
    info.external_attr = 0o644 << 16
    zf.writestr(info, data)


def pack_files() -> dict[str, bytes]:
    """Every override file by its path in the profile, with the version stamped in."""
    files: dict[str, bytes] = {}
    for top in (PACK / "overrides", PACK / "overlay"):
        for f in sorted(top.rglob("*")):
            if f.is_file():
                files[f.relative_to(top).as_posix()] = f.read_bytes()

    files[VERSION_FILE] = (
        json.dumps({"name": constants.PACK_NAME, "version": VERSION}, indent=2) + "\n"
    ).encode("utf-8")

    title = f"{constants.PACK_NAME} {VERSION}".encode("utf-8")
    stamped, n = re.subn(
        rb"(?m)^(S:custom_window_title = ')[^']*(';)",
        lambda m: m.group(1) + title + m.group(2),
        files.get(TITLE_FILE, b""),
    )
    if n != 1:
        fail(f"custom_window_title not found once in {TITLE_FILE}; the window can't show the version")
    files[TITLE_FILE] = stamped
    return files


def import_zip(files: dict[str, bytes]) -> Path:
    manifest = json.loads((PACK / "manifest.json").read_text(encoding="utf-8"))
    manifest["name"] = constants.PACK_NAME
    manifest["version"] = VERSION
    manifest["author"] = constants.PACK_AUTHOR
    out = DIST / f"{SLUG}-{VERSION}.zip"
    with zipfile.ZipFile(out, "w") as zf:
        add(zf, "manifest.json", (json.dumps(manifest, indent=2) + "\n").encode("utf-8"))
        add(zf, "modlist.txt", (PACK / "modlist.txt").read_bytes())
        for name in sorted(files):
            add(zf, "overrides/" + name, files[name])
    print(f"[build] {out.relative_to(ROOT)}  ({len(manifest['files'])} mods, {len(files)} files, "
          f"{out.stat().st_size / 2**20:.1f} MB)")
    return out


def read_release(path: Path) -> tuple[list, str, dict[str, bytes]]:
    """(mods, loader, override files) of a built import zip."""
    with zipfile.ZipFile(path) as zf:
        m = json.loads(zf.read("manifest.json"))
        mods = sorted((f["projectID"], f["fileID"]) for f in m["files"])
        loader = json.dumps(m["minecraft"], sort_keys=True)
        files = {n[len("overrides/"):]: zf.read(n) for n in zf.namelist()
                 if n.startswith("overrides/") and not n.endswith("/")}
    return mods, loader, files


def meaning(name: str, data: bytes) -> bytes:
    """File content with line endings and .properties comments ignored. The game rewrites a
    date comment in those on every start; shipping that would reset players' own settings."""
    if name.endswith(".properties"):
        return b"\n".join(x.strip() for x in data.splitlines() if not x.lstrip().startswith(b"#"))
    return data


def patch(current: Path) -> None:
    for old in (*DIST.glob(f"{SLUG}-{VERSION}-patch-*.zip"), DIST / f"Update-{SLUG}-{VERSION}.bat"):
        old.unlink(missing_ok=True)

    pat = re.compile(rf"^{re.escape(SLUG)}-(\d+\.\d+\.\d+)\.zip$")
    older = sorted(
        (m.group(1) for m in map(pat.match, (p.name for p in DIST.iterdir()))
         if m and vkey(FIRST_PATCHABLE) <= vkey(m.group(1)) < vkey(VERSION)),
        key=vkey, reverse=True)
    if not older:
        print("[build] no patch: no earlier release in dist/, so this one is a full import")
        return

    mods, loader, new = read_release(current)
    releases: dict[str, dict[str, bytes]] = {}
    for v in older:  # newest first, back to the last mod change
        o_mods, o_loader, o_files = read_release(DIST / f"{SLUG}-{v}.zip")
        if (o_mods, o_loader) != (mods, loader):
            break
        releases[v] = o_files
    if not releases:
        print(f"[build] no patch: the mods changed since {older[0]}, so everyone imports the full zip")
        return

    # Compare with every covered release, not just the oldest: a file changed in between and
    # changed back would otherwise be missed for players on the middle version.
    base = min(releases, key=vkey)
    changed = sorted(n for n in new if any(
        n not in o or meaning(n, o[n]) != meaning(n, new[n]) for o in releases.values()))
    gone = sorted({n for o in releases.values() for n in o} - set(new))

    note = [
        f"{constants.PACK_NAME} {VERSION} patch, for a profile on {base} or later.",
        "",
        "Do not import this zip in CurseForge: it only updates a profile you already have.",
        "",
        "1. Close Minecraft.",
        "2. In CurseForge, right-click the profile and choose Open Folder.",
        "3. Extract this zip into that folder. Replace the files when asked.",
        f"4. Start the game. The window title should say {VERSION}.",
        "",
        f"On a version older than {base}? Import {SLUG}-{VERSION}.zip as a new profile instead.",
    ]
    if gone:
        note += ["", "Also delete these files from the profile folder:"] + ["  " + g for g in gone]

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        for n in changed:
            add(zf, n, new[n])
        add(zf, f"{SLUG}-{VERSION}-patch.txt", ("\r\n".join(note) + "\r\n").encode("utf-8"))
    out = DIST / f"{SLUG}-{VERSION}-patch-extract-into-profile.zip"
    out.write_bytes(buf.getvalue())
    print(f"[build] {out.relative_to(ROOT)}  (from {base}: {len(changed)} changed, {len(gone)} to delete, "
          f"{len(buf.getvalue()) / 1024:.0f} KB)")

    bat = DIST / f"Update-{SLUG}-{VERSION}.bat"
    bat.write_bytes(updater.make(constants.PACK_NAME, SLUG, VERSION, base, VERSION_FILE, buf.getvalue(), gone))
    print(f"[build] {bat.relative_to(ROOT)}  ({bat.stat().st_size / 1024:.0f} KB)")


def main() -> None:
    for need in ("manifest.json", "modlist.txt"):
        if not (PACK / need).is_file():
            fail(f"pack/{need} missing. Run: run.bat sync")
    DIST.mkdir(exist_ok=True)
    patch(import_zip(pack_files()))


if __name__ == "__main__":
    main()
