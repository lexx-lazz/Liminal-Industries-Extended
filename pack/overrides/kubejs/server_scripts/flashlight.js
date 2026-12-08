// Powered Flashlight: one full flashlight on a player's first join,
// and flashlight + found Battery recharges it to full (10000 FE).

PlayerEvents.loggedIn(event => {
  const player = event.player
  if (player.stages.has('got_flashlight')) return
  player.stages.add('got_flashlight')
  player.give(Item.of('powered_flashlight:flashlight', '{energy:10000}'))
})

ServerEvents.recipes(event => {
  event.shapeless(
    Item.of('powered_flashlight:flashlight', '{energy:10000}'),
    ['powered_flashlight:flashlight', 'kubejs:battery']
  ).id('kubejs:flashlight_battery_recharge')
})
