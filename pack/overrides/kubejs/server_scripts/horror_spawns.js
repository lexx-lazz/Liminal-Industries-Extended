// Evil mobs: rare, only in the dark, on a real floor, out of sight of the player.
// Natural spawning can't do this here (the overworld is mostly void), so In Control
// blocks it for these mobs and this script places them instead.
// Edit HORROR, then run /kubejs reload server_scripts (or restart).
const HORROR = {
  checkSeconds: 30,    // how often each player gets a roll (multiple of 10)
  chance: 0.12,        // chance per roll: 0.12 every 30 s = about one mob per 4 minutes
  maxNearPlayer: 2,    // no new mob while this many evil mobs are within `nearRadius`
  nearRadius: 64,
  minDistance: 20,
  maxDistance: 44,
  maxLight: 5,         // 0 = pitch black, 15 = full light
  despawnDistance: 72, // further than this from every player = removed
  mobs: {              // weight: higher = more common
    'backroomslife:agressiv_still_life_steve': 3,
    'backroomslife:agressive_still_life_alex': 3,
    'monsters_from_the_backrooms:hounds_monster': 3,
    'monsters_from_the_backrooms:facelings_monster': 3,
    'monsters_from_the_backrooms:bacteria_monster': 2,
    'monsters_from_the_backrooms:clumps_monster': 2,
    'monsters_from_the_backrooms:partygoer_monster': 2,
    'weeping_angels:weeping_angel': 2,
    'monsters_from_the_backrooms:skin_stealer_monster': 1,
    'monsters_from_the_backrooms:smiler_monster': 1,
    'cave_dweller:cave_dweller': 1
  },
  onePerWorld: [       // the one-hit killers and the stalker
    'monsters_from_the_backrooms:skin_stealer_monster',
    'monsters_from_the_backrooms:smiler_monster',
    'cave_dweller:cave_dweller'
  ]
}

const $HorrorBlockPos = Java.loadClass('net.minecraft.core.BlockPos')
const $HorrorRegistries = Java.loadClass('net.minecraft.core.registries.BuiltInRegistries')
const $HorrorResource = Java.loadClass('net.minecraft.resources.ResourceLocation')
const $HorrorSpawnType = Java.loadClass('net.minecraft.world.entity.MobSpawnType')

function horrorPick(blocked) {
  let ids = Object.keys(HORROR.mobs).filter(id => blocked.indexOf(id) < 0)
  let total = 0
  ids.forEach(id => { total += HORROR.mobs[id] })
  let roll = Math.random() * total
  for (let i = 0; i < ids.length; i++) {
    roll -= HORROR.mobs[ids[i]]
    if (roll < 0) return ids[i]
  }
  return ids[ids.length - 1]
}

// Is this block position dark, on a real floor, with room for the mob?
function horrorSpotOk(level, type, x, y, z) {
  let pos = new $HorrorBlockPos(x, y, z)
  let below = level.getBlockState(pos.below())
  if (below.isAir() || String(below.block.id) == 'minecraft:barrier') return false
  if (!below.isCollisionShapeFullBlock(level, pos.below())) return false
  if (!level.getBlockState(pos).isAir()) return false
  if (level.getMaxLocalRawBrightness(pos) > HORROR.maxLight) return false
  return level.noCollision(type.getAABB(x + 0.5, y, z + 0.5))
}

// One random column around the player, searched near the player's own height.
// Offsets are whole blocks: KubeJS's Math.PI is not usable in this engine.
function horrorTryColumn(level, player, type) {
  let max = HORROR.maxDistance
  let dx = Math.floor(Math.random() * (2 * max + 1)) - max
  let dz = Math.floor(Math.random() * (2 * max + 1)) - max
  let dist = Math.sqrt(dx * dx + dz * dz)
  if (dist < HORROR.minDistance || dist > max) return null
  let x = Math.floor(player.getX()) + dx
  let z = Math.floor(player.getZ()) + dz
  let top = Math.floor(player.getY()) + 4
  if (!level.hasChunkAt(new $HorrorBlockPos(x, top, z))) return null
  for (let y = top; y >= top - 10; y--) {
    if (horrorSpotOk(level, type, x, y, z)) return new $HorrorBlockPos(x, y, z)
  }
  return null
}

function horrorFindSpot(level, player, type) {
  for (let i = 0; i < 150; i++) {
    let spot = horrorTryColumn(level, player, type)
    if (spot != null) return spot
  }
  return null
}

let horrorTicks = 0
ServerEvents.tick(event => {
  horrorTicks++
  if (horrorTicks % 200 != 0) return
  let level = event.server.getLevel('minecraft:overworld')
  if (String(level.difficulty).toLowerCase() == 'peaceful') return
  let players = []
  level.players.forEach(p => { if (p.isAlive() && !p.isSpectator()) players.push(p) })
  if (players.length == 0) return

  // Several of these mobs are coded never to despawn; left alone they pile up out of reach.
  let evil = []
  level.getEntities().forEach(e => { if (HORROR.mobs[String(e.type)]) evil.push(e) })
  evil = evil.filter(e => {
    if (e.hasCustomName()) return true
    let nearest = 1e9
    players.forEach(p => { nearest = Math.min(nearest, Math.sqrt(e.distanceToSqr(p))) })
    let idle = e.getTarget() == null
    if (nearest > HORROR.despawnDistance || (idle && nearest > 32 && Math.random() < 0.05)) {
      e.discard()
      return false
    }
    return true
  })

  if (horrorTicks % (HORROR.checkSeconds * 20) != 0) return
  players.forEach(player => {
    if (player.isCreative() || Math.random() >= HORROR.chance) return
    let near = evil.filter(e => e.isAlive() && Math.sqrt(e.distanceToSqr(player)) < HORROR.nearRadius).length
    if (near >= HORROR.maxNearPlayer) return
    let blocked = HORROR.onePerWorld.filter(id => evil.some(e => String(e.type) == id))
    let id = horrorPick(blocked)
    let type = $HorrorRegistries.ENTITY_TYPE.get(new $HorrorResource(id))
    let pos = horrorFindSpot(level, player, type)
    if (pos == null) return
    let mob = type.spawn(level, pos, $HorrorSpawnType.EVENT)
    if (mob == null) return
    if (player.hasLineOfSight(mob)) { mob.discard(); return } // never pop in while watched
    evil.push(mob)
  })
})
