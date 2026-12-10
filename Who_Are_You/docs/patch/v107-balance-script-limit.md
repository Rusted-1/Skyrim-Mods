# v0.38.5 – fix: 21 numbers were 0 in the game since 0.38.0

Rusted-1, testing 0.38.4: the family bonus notification "simply said +0, there is no bonus being applied".

**Cause.** Skyrim keeps a script's number of global functions in 9 bits (`ObjectTypeInfo::staticFunctionCount` in
CommonLibSSE), so one script can have at most 511. `WAY_Balance`, new in 0.38.0, had one function for every balance
number plus the arrays: 554. The count wrapped to 42, so the game saw only the first 42 functions (the arrays
`LoadBalance` uses, which is why the old-save goals worked) and every other call quietly returned 0. The offline
tests couldn't see it: the script compiles and reads right; only the game's loader drops the rest.

**Numbers that were 0 from 0.38.0 to 0.38.4:**
- The family tree's modifiers: Pure Blood, Intertwined, Favored, 50-50, Outlier, Genetic Soup, How?
- Conquered bandits' and Conquered Forsworn's fleeing chances, Conquered vampires' exploding chance
- Born to smith's refund chances (start and A), The ingredient hunter's keep chances (start and A Mastery)
- The Freezing Argonian's longer potions and poisons (start, A Mastery, B)
- The ice-cream prank's bigger Illusion areas (B, B Mastery), The useful lockpick's B Mastery open chance
- Bending the world's B Mastery magic back as Magicka

**Fix.** The build writes into `WAY_Balance` only the numbers a script calls (60 now) and stops if it would ever
pass 400. `simulate_creator.py` fails for any script with more than 400 global or other functions. The plugins and
`options.json` are byte-for-byte the same as 0.38.4.
