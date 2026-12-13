# Liminal Industries Extended

Liminal Industries is a strong Backrooms modpack, but after a few sessions the Backrooms stops
feeling dangerous. This is a custom edition of
[Liminal Industries](https://www.curseforge.com/minecraft/modpacks/liminal-industries) 1.19.3
(by Appocryptha) for a small private server. It adds tension without turning the pack into a
jumpscare fest.

Minecraft 1.20.1, Forge 47.4.13.

## What it adds

- **Flashlight.** Every player gets a fully charged Powered Flashlight on their first join.
  Crafting a flashlight with a found Battery recharges it to full.
- **Things in the dark.** Cave Dweller, Backrooms: Lifeform, Weeping Angels and Monsters from
  the Backrooms. They appear rarely, one at a time, in dark places out of your sight.
- **Atmosphere.** Found VHS Tapes shaders (Oculus), Sound Physics Remastered, Camcorder HUD,
  Fresh Moves animations.

The full list with CurseForge ids is in [`pack/modlist.txt`](pack/modlist.txt).

## Installing

> **Use the zip under Releases, not Code → Download ZIP.** The green Code button downloads the
> source files inside an extra folder, which CurseForge can't import ("missing manifest.json").

1. Download `Liminal-Industries-Extended-<version>.zip` from the latest release.
2. In CurseForge, open **Minecraft → Create Custom Profile → Import** and pick the zip.
   CurseForge downloads every mod itself.
3. Press **Play**. The Camcorder HUD, the shaders and the resource packs are already switched on.
4. Optional: give the profile its picture. CurseForge can't take one from a pack, so
   `Liminal-Industries-Extended-icon.png` is in the profile folder to pick yourself.

The window title shows the version, for example "Liminal Industries Extended 1.0.0".

### Updating

CurseForge can't update an imported profile from a newer zip, so each release says which kind
of update it is:

- **Patch**: the mods are the same and only configs or scripts changed. Close Minecraft,
  download `Update-Liminal-Industries-Extended-<version>.bat` and double-click it. It finds
  the profile and updates it; keybinds, video settings and worlds stay. Windows may warn
  about an unknown publisher: choose **More info → Run anyway**.

  To do it by hand instead, download
  `Liminal-Industries-Extended-<version>-patch-extract-into-profile.zip`, right-click the
  profile in CurseForge, choose **Open Folder**, and extract it there, replacing files. The
  patch zip can't be imported.
- **Full import**: the mods changed, so import the new `Liminal-Industries-Extended-<version>.zip`
  as a new profile. To keep your settings, copy `options.txt` and `servers.dat` over from the
  old profile's folder, and `saves` for singleplayer worlds.

## Working on it

Changes are made and tested in a local CurseForge instance, then copied into this repo.

```
run.bat sync       copy the instance into pack/ (manifest, mod list, overrides)
run.bat build      build the release files in dist/
run.bat safety     check that no secrets are tracked
```

`run.bat sync` reads the instance folder from `INSTANCE_DIR` in `.env` (see `.env.example`).
It needs Python 3 and nothing else. `pack/overlay/` holds files that exist only in this repo,
such as the icons, and is added on top of `pack/overrides/`.

`run.bat build` always writes the import zip. When an earlier release in `dist/` has the same
mods, it also writes the patch zip and the one-click updater, covering every release back to
the last mod change. Keep released zips in `dist/`, because patches are worked out from them.
The version comes from `tools/constants.py`.

## Server

`server/` holds the Docker Compose file for the dedicated server (itzg/minecraft-server).
Server notes are in [`docs/`](docs/).

## Credits

Based on Liminal Industries by Appocryptha. All mods, resource packs and shaders belong to
their authors and are downloaded from CurseForge by the manifest.
