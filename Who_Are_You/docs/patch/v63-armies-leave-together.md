# v0.22.2 – The armies leave together (Stage 4 step 4, build 4e-2)

Rusted-1 tested 0.22.1: "Both work and look good now." The human skin is gone and both armies fight
properly. One thing left: "when they are sent away or when there time is up they go away super slow and
one at a time."

## Leaving together
- Sending an army back (using the power again, its time running out, Kinship Mastery going, or the other
  army being called from the Testing page) called each soldier's Banish in turn. Banish places the
  summoning flash, waits a moment, then fades the soldier out, and the script waited for all of that
  before starting on the next soldier. With 31 soldiers that took half a minute or more.
- Now each soldier is told to leave on its own timer (`WAY_SummonedActor.BanishSoon`, a tenth of a second),
  so they all flash and fade out together. A soldier in another cell, with nothing to see, goes at once.
- Sending the army back also reads everyone's status in one DLL call instead of asking each soldier.
- Both armies, the Legion and the Swarm.

## Unchanged
- Everything else is as in 0.22.1. No new DLL code; the DLL is rebuilt only for its version number.
