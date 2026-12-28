# v1.2.0: conception bonus 40, and bug fixes

## Changed number
A Fertility Mode Reloaded conception involving your character now lowers stress by **40** (was 10). All other
amounts are the same.

## Bugs fixed
| Bug | Cause | Fix |
|---|---|---|
| Stress dropped for hugs that didn't happen | Glad You're Here sends `GYH_OnHugActor` even when the actor is busy in a scene ("cannot animate Actor while in a Scene") or turns you down | The script waits 0.1 s and reads the hug script's `RetPerformedAnimation`. -2 means there was no hug. -1 (hug animations turned off in its menu) still counts |
| Part of a reduction could be wasted after a long fight | Stress and Fear's hit handler adds stress with no upper limit. Only its potions and its menu page bring the value back to 100. From 150, a reduction of 40 left 110, which is still the maximum | Both scripts bring stress down to 100 first, like its potions do |
| A climax and a conception at the same moment could count as one | FMR can roll the conception right at the climax. Both rewards read the value and then wrote it back, so one could overwrite the other | The reduction uses `GlobalVariable.Mod()`, the game's thread-safe way to change a global |
| The spouse/friend bonus could be lost if the scene ended right at the climax | OStim no longer returns the partner once the scene is gone | The script falls back to the list of actors it fetched at the start |
| Messages appeared even with stress switched off | The scripts ignored `Stress_Enabled` | No message when it's off |

The first bug came from Glad You're Here's own source (`WW42HugFollowerScript.HugActor`), the second from
`StressAndPhobiasScript.OnHitEx`. The others came from reading and simulating our own scripts.

## Checked, no bug
* **One pregnancy pays once.** FMR has several ways to start a pregnancy. Each one marks the mother as pregnant and
  sends `FMR_Conception` once.
* The quest records' script data has the layout the game expects. The plugins are byte-identical to 1.1.1.
* The installed Stress and Fear, Glad You're Here, OStim and FMR files are still the ones the patches were checked against.

## Built with the real compiler
The scripts are now compiled with the Creation Kit's Papyrus compiler, against Glad You're Here's and OStim's own
sources. Up to 1.1.1 the `.pex` files were assembled by hand. That code is gone from MsgTool.

`tools/simulate.py` is new. It executes the compiled instructions with stand-ins for the game and the other mods. The
1.1.1 scripts fail 12 of its 89 checks (6 because of the new 40, and the rest are the bugs above). 1.2.0 passes all of them.
It can't prove how the game itself schedules scripts, so the in-game test still matters.

## In-game test (pending)
Install `More Stress Gone 1.2.0.zip` over the old version. An existing save is fine. Set stress in the console with
`set Stress_Total to 80` and read it with `GetGlobalValue Stress_Total`.

- [ ] Hug a follower: 80 → 75. Hug your spouse: 80 → 62.
- [ ] Hug someone who is busy in a scene ("GYH: cannot animate Actor while in a Scene"): stays 80, no message.
- [ ] `set Stress_Total to 150`, hug a follower: 95.
- [ ] Vaginal scene with your spouse, your climax: 80 → 50.
- [ ] A conception involving you (FMR's menu can force one): 80 → 40, "You feel a deep sense of contentment."
- [ ] Save, reload, and hug again: still works.
