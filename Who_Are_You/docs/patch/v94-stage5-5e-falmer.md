# v0.30.0 – Stage 5 build 5e: the Falmer lose track of you

- Conquered: The Falmer is now whole. For 5 seconds after you hit a Falmer, Falmer can't detect you at any
  distance while you sneak (each hit restarts it).
- A new global, WAY_FalmerHiddenGlobal, held up by WAY_ChainAuras' timer; the Falmer perk's sneak entry adds
  1000 while it is up (the same entry point as the 1.5 m part).
