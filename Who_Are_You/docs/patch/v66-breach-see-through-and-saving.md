# v0.23.2 – Breach of Oblivion: see-through gate, installer choice, saving guard (Stage 4 step 4, build 4f)

## See Through Portals and Oblivion Gates
- New gate look **The Cause, see-through**: See Through Portals and Oblivion Gates' version of The Cause's
  gate, with a portal you can see the Deadlands through. It's the same model as The Cause's (same size, same
  opening and closing), so it needs both The Cause and See Through Portals. Nothing of either is shipped.
- With both installed, Automatic uses it first.

## Pick the gate in the installer
- The installer has a new **Breach of Oblivion** page: Automatic, The Cause (see-through), The Cause, s6o6t
  Lore, Gates Remade or the conjuration ball. A gate can only be picked when its mods are active.
- The pick installs one small file in `SKSE\Plugins\WhoAreYou`. The MCM's "Breach of Oblivion: gate look"
  shows it, and changing it there replaces the installer's pick from then on.
- If a save already has a look picked in the MCM from 0.23.1, check it once: the see-through look now comes
  first in the list.

## Saving with the gate open
- Rusted-1's test: the game froze while saving with the gate open. The save just before, with the gate open
  and 13 daedra out, worked. The one that froze came right after the beam first burned an enemy.
- The beam is a concentration fire spell kept going from an object. It now stops as soon as the pause
  menu or the sleep/wait menu opens (where the game saves), and starts again a second after it closes.
- **Testing page:** "Breach of Oblivion: the beam" and "the fire ring" can each be switched off, to find
  the cause for sure if saving still freezes.
- Not covered yet: quick saves (F5), which skip the menu.

## The Dremora's voices
- Not changed in this build. Our Dremora copies have vanilla's Dremora voice, and vanilla's Dremora lines
  only need that voice. No mod in the load order changes their voice, race or dialogue quest. The testing
  list asks a few questions in game to find where they go quiet.
