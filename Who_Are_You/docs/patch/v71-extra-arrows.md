# v0.24.2 – Stage 4 step 5: extra arrows

Moved ahead of Born to smith at Rusted-1's request.

- Arrow through the window A (**Arrow: Quick Draw**): each shot from a bow or crossbow fires a second arrow
  beside the first. Its A Mastery (**Arrow Mastery: Rapid Fire**): five arrows in all, fanned out.
- The extra arrows cost no ammo, carry no poison (a poison stays on your real arrow), and vanish where they
  hit, so they can't be picked up. They use your bow, your arrow type, your draw strength and the bow's
  enchantment, so damage and perks work as normal.
- How: WhoAreYou.dll hooks the game's per-frame arrow update through its vtable (nothing in the game's code is
  overwritten; other mods' hooks keep working). On a player arrow's first update it launches the extras one
  frame later with the game's own launch function.
- Crossbows count, per decision 3 ("bows include crossbows"). Picked: 3 degrees between arrows.
- The arrow count comes from the abilities the player has, looked up by their permanent IDs, so a save made
  before 0.24.2 gets the arrows too.
- Testing page: "Extra arrows per bow shot" shows the count (select it to send it again). With the research
  log on, every shot logs its extras.
- Research report: the second research log (locked chests, poisons, breath) and the 5e hook note.
