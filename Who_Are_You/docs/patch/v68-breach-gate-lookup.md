# v0.23.4 – Breach of Oblivion: every look opens its own gate

- Rusted-1's test of 0.23.3: the see-through gate still didn't show. The log said The Cause's plain gate had
  opened.
- The cause: a save keeps the values its scripts' properties had when it was made. The list of gates was
  saved by 0.23.1 (The Cause first). 0.23.2 put the see-through gate first, but saves kept the old list, so
  each look opened the gate one place before it.
- The fix: WAY_ChainAuras looks each gate up in WhoAreYou.esp by its permanent ID (BreachGate) instead of
  keeping a list in a property. Nothing in a save can go stale now, and the checker matches the IDs to the
  plugin.
- 0.23.3's fix (See Through Portals' "inside" gate, whose portal shows the Deadlands) is still in.
