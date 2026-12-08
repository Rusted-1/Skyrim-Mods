# v0.24.0 – Stage 4 step 5a: the first research parts, and a log-only research switch

Step 5 starts with a research report (Docs/Stage4_Step5_Research.md): how each research part can be built,
Rusted-1's answers (item weights only in your pack, running and fast travel while over-encumbered, Illusion's
bigger area; the vampires' line later), and the build order 5a to 5e.

Built in 5a:
- The ingredient hunter A: each brew makes three potions; A Mastery (new): five. Vanilla's "number of potions
  created" perk entry, the one Ordinator, Apothecary and Artificer use; it adds, so their extra potions still
  come on top.
- The useful lockpick B (new): when a lockpick breaks, a 5% chance the lock opens anyway (WhoAreYou.dll).
- Bending the world A Mastery: enemies within 10 m of a Magelight that has landed deal you 5% less damage and
  take 5% more from you (WhoAreYou.dll finds your landed Magelights; a hidden 2 s mark every second).
- East Empire sailor: you hold your breath 5% longer underwater (WhoAreYou.dll). The moment is now fully active.
- The Shooting star B Mastery no longer says its dual-wielding aura is still to come (it was built in 0.14.0).
- Testing page: "Step 5 research log". While on, WhoAreYou.log gets "Research:" lines for what 5b to 5e need to
  know: crafting and improving, what leaves your pack while crafting or picking a lock, hits on things that
  aren't people, each potion, poison and spell effect as it lands, bow and crossbow shots, Magelights, the
  breath timer. At start-up the log also gets the first bytes of two game functions (read only). Nothing in
  play changes.
