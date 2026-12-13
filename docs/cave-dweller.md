# Cave Dweller in the Backrooms

Mod: `cave_dweller-1.6.4-forge-1.20.1.jar` (CurseForge project 1524879). Config:
`config/cave_dweller-server.json`, read at startup only. This version has **no commands**
(no `/cave_dweller ...`). Checked by disassembling the jar, 2026-12-07.

## The Backrooms is the overworld

Liminal's `kubejs/data/minecraft/dimension/overworld.json` makes the overworld a flat
`backrooms:the_backrooms` world, Y 0–64, `has_skylight: false`. So `dimension_whitelist:
["minecraft:overworld"]` covers it, sky light is always 0, and the "surface" checks never
apply (surface biome settings don't matter here).

## When it spawns

A player counts only if: survival or adventure, alive, at or below `spawn_height` (320, so any height),
sky light ≤ `sky_light_level`, block light ≤ `block_light_level`.

1. While at least one player counts, the spawn timer ticks. Target is a random
   `can_spawn_min`..`can_spawn_max` seconds. On each reset there is a
   `can_spawn_cooldown_chance` chance of an extra `can_spawn_cooldown` seconds first.
   The timer lives in memory: a server or world restart resets it.
2. Once reached, each tick has a `spawn_chance_per_tick` chance to try.
3. A try picks up to 40 random spots within 35 blocks (±6 vertically) of the victim. A spot
   must be outside `spawn_distance` (16) from any player, have room for a 0.5 × 2.7 hitbox,
   pass vanilla monster spawn rules (**light at the spot ≤ 12**, confirmed in vanilla
   1.20.1 `PathfinderMob`/`Monster`), and, with `check_path_to_spawn`, have a path to the
   victim.

The light ≤ 12 rule is the likely reason it rarely appears: the Backrooms is lit by
fluorescent lights. It shows up where lights are broken or out.

## Rare-encounter settings (applied)

```json
"can_spawn_min": 1800,
"can_spawn_max": 3600,
"can_spawn_cooldown": 1800,
"can_spawn_cooldown_chance": 0.5,
"maximum_amount": 1,
```

## Other spawning notes

- `backrooms:the_backrooms` has an empty `spawners` list and is in no biome tag, so mob mods
  that add spawns to normal overworld biomes never spawn there. A mob needs a Forge biome
  modifier (`forge:add_spawns` on `backrooms:the_backrooms`) or In Control (installed).
- The overworld dimension type has `monster_spawn_light_level: 0`: naturally spawning
  monsters need total darkness.
- The evil mobs, Cave Dweller included, are placed by
  `kubejs/server_scripts/horror_spawns.js`: rarely, in the dark, on real floors, out of sight.
  Its settings are at the top of the file. In Control denies their natural spawns.
- The pack spawns its own mobs through `kubejs/data/backrooms/functions/spawner_*`.
