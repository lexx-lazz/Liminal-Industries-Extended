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
  the Backrooms, with In Control for spawn tuning.
- **Atmosphere.** Found VHS Tapes shaders (Oculus), Sound Physics Remastered, Camcorder HUD,
  Fresh Moves animations.

The full list with CurseForge ids is in [`pack/modlist.txt`](pack/modlist.txt).

## Install

1. Download the zip from the latest release, or build it with `run.bat build`.
2. In the CurseForge app, choose **Create Custom Profile → Import** and pick the zip.

## Working on it

Changes are made and tested in a local CurseForge instance, then copied into this repo.

```
run.bat sync       copy the instance into pack/ (manifest, mod list, overrides)
run.bat build      build dist/Liminal-Industries-Extended-<version>.zip
run.bat safety     check that no secrets are tracked
```

`run.bat sync` reads the instance folder from `INSTANCE_DIR` in `.env` (see `.env.example`).
It needs Python 3 and nothing else.

## Server

`server/` holds the Docker Compose file for the dedicated server (itzg/minecraft-server).
Server notes are in [`docs/`](docs/).

## Credits

Based on Liminal Industries by Appocryptha. All mods, resource packs and shaders belong to
their authors and are downloaded from CurseForge by the manifest.
