# v0.32.0 – Stage 6 builds 6b and 6c: Vaermina's and Sheogorath's pacts

- Vaermina: killing a sleeping enemy (hostile before the fight) raises a Nightmare Ghost that fights for you;
  at most 5, each fades after 30 s without a fight. WAY_WatchEffect tracks sleep (on approach, OnSit/OnGetUp,
  and the sleep state at death) and whether they fought.
- Sheogorath: about every 1 to 3 days, when it's safe, a 5-second trip into one of 88 town houses (new
  Tools/sheogorath_houses.py writes SKSE/Plugins/WhoAreYou/sheogorath_houses.json from Skyrim.esm's house load
  doors); about once a day a burst of flames or frost on you (5 a second for 20 s, can kill).
- Both are passives ("vaermina", "sheogorath"), so the creator, Reset and the Testing page switch them alike.
- Testing page rows: both pacts on/off, "any hostile kill counts", raise a ghost now, a trip now, a burst now.
