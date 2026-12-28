# v1.2.1: a stricter child check in the OStim patch

No amounts change. The Glad You're Here patch and both plugins are identical to 1.2.0.

## The gap
The OStim patch gives nothing when a child is in the scene, but it only asked `Actor.IsChild()`. That reads a flag on the
race. Some mods leave the flag off, or put children on adult races. The conception bonus had no child check at all.

## The fix
`IsUnderage()` runs on everyone in the scene, and on both parents of a conception. Any one of these counts as a child:

| Check | Example it catches |
|---|---|
| `IsChild()`, `Race.IsChildRace()` | normal children |
| A child word in the race's name or EditorID | VVE, Glenmoril, Wild Child |
| Voice type FemaleChild or MaleChild | Khajiit Caravan Kittens, Vigilant |
| A child word in the character's name | |
| Fertility Mode's grown children of the player ("... daughter", "... son") | |
| Two King of the Murkmire villagers' children, by FormID | Tzul-Kai, Tatsjo |
| Own height under 0.88 | anyone child-sized |

Only the height rule is lifted, by name, for short adults: Cute Rieklings, J'zargo and Ma'randru-jo. Your own character
is checked by flag and race only, not by name or height.

A wrong guess only means that one stress reduction is skipped. Known cases: a few adult traders with "Chick" in their name
(Glenmoril), Sarina Wildwind (Dawnguard Sentries, height 0.85) and some summoned churls.

## Checked
* `simulate.py`: 127/127. New checks cover each rule in a scene and for either parent, and adults who must still count.
* The compiled check was run on the 21,781 people in my load order: all 276 with the child flag are caught, and so are all
  36 without it that have a child's voice.
* `verify-gyh` 18/18, `verify-ostim` 36/36.

## In-game test (pending)
Use the list in `v4-conception-40-and-fixes.md` with this version's zip. An ordinary scene with an adult must still lower
stress. That shows the new check doesn't block too much.
