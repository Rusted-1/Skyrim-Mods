# Stage 7: the family tree's unique modifiers

**Built in 0.34.0** with Rusted-1's answers (below) and **PASSED**; 0.35.0 adds a notification for each family
bonus you get. Testing: `notes/stage7-testing.md`.

The family tree (Stage 2) gives each race in it a bonus: the race's **2%** once, plus the generation bonus of
every pick of that race (ancestors **+1**, great-grandparents **+2**, grandparents **+3**, parents **+4**). An
all-Nord tree gives 2 + 2 × (1 + 2 + 3 + 4) = **22%** frost resistance.

The six unique modifiers were put on hold in Stage 1. They reward a family *shape* and add on top of those
totals. This spec says how each could work; the questions at the end need Rusted-1's answers before building.
*Picked* marks things I chose.

Rusted-1's boxes, as in the diagram:
- **Genetic Soup:** "You have 1 of every race in the game selected on your family tree. You gain +1 to all
  connected modifiers"
- **Pure blood:** "You have no deviations in your family line, they are all the same race. +8 to that modifier"
- **50-50:** "Half your family line is one race, and the other is another one, gain +3 to the bonuses"
- **Favored:** "one side of your family is one entire race, gain +6 to that bonus"
- **Outlier:** "One of your parents is a different race than the entire family line, who must be the same race,
  gain +1 to that races ability"
- **How?:** "You were born a completely different race than your parents, yet you share both their genetics.
  +1 to both of your parents races"

Spelling for the player text: "Pure blood" becomes "Pure Blood" (like the others' capitals), "that races
ability" becomes "that race's ability", and "your parents races" becomes "your parents' races".

## How the tree is laid out
8 picks: a **male line** and a **female line** for each of 4 generations (ancestors, great-grandparents,
grandparents, parents). The two parent picks are your father and your mother. Your own race is the one you
chose in the game's character creation, not a pick.

## The six, and how each would work
Each modifier adds its number to a race's family-tree total, in that race's own unit (Nord: % frost
resistance; Altmer: Magicka; Imperial: % more gold; and so on). The creator works it out when you finish, so
nothing new runs while you play.

| Modifier | When you get it | What it adds |
|---|---|---|
| **Pure Blood** | All 8 picks are one race | +8 to that race (all-Nord: 22% → **30%**) |
| **Favored** | All 4 picks of the male line, or of the female line, are one race | +6 to that race (each side can count) |
| **50-50** | 4 picks are one race and the other 4 are another race | +3 to both races |
| **Outlier** | 7 picks are one race and the 8th, a parent, is another | +1 (see question 4 for which race) |
| **How?** | Your own race is neither parent's race | +1 to each parent's race |
| **Genetic Soup** | Every race in your tree (see question 1: 8 picks can't hold 10 races) | +1 to every race in your tree |

**Shown to the player** (*picked*): the family-tree steps' text lists the six, so players can aim for one.
The summary at the end of the creator and the MCM's list say which you got, e.g. "Heritage: Nord +30%
(Pure Blood +8)".

**How? and your own race** (*picked*): a vampire counts as the race underneath (a Nord vampire is a Nord). A
race from another mod that isn't one of the 10 counts as different from both parents, so it gets How? as long
as the parents are vanilla races. If you change race later (for example with the console), it isn't worked out
again.

## Questions for Rusted-1
1. **Genetic Soup** wants "1 of every race", but the tree has 8 picks and there are 10 races, so it can never
   happen as written. Which should it be?
   - (a) **All 8 picks are different races** (my suggestion).
   - (b) 8 different races in the picks, and your own race is a 9th one.
   - (c) Leave Genetic Soup out.
2. **Pure Blood and Favored:** an all-one-race tree is also Favored on both sides. Should it get only Pure
   Blood (+8), or Pure Blood and Favored twice (+8 +6 +6 = +20, so all-Nord would be 42%)? I suggest **only
   Pure Blood**.
3. **50-50:** any 4 picks of one race and 4 of another (my suggestion), or only when one whole side is one race
   and the other whole side is the other? (The second is always Favored twice as well: +3 +6 = +9 to each.)
4. **Outlier:** which race gets the +1: the odd parent's race (my suggestion, since that parent is the
   outlier), or the race of the rest of the family?
5. **How?:** if both parents are the same race (and you're another), is it +1 to that race once, or +2 (one from
   each parent)? I suggest **+2**, one from each parent.
6. **Stacking:** apart from question 2, should the rest add up when a family fits more than one? (Example: a
   male line all Nord and a female line all Breton is Favored twice and 50-50.) I suggest **yes, they add up**.

## Build order (after the answers)
One build: the creator works out the modifiers when you finish, adds them to the race totals, and lists them.
The Testing page gets rows to fill the tree with a shape (all one race, 4 and 4, one odd parent, all
different) and re-apply, so each modifier can be tested without going through the creator again.

## Decisions (Rusted-1, 2026-12-09)
1. Genetic Soup: **(a)**, all 8 picks different races, +1 to each.
2. An all-one-race tree gets **only Pure Blood** (+8).
3. and 6. A new modifier, **Intertwined** (Rusted-1's box, spelling fixed): "One side of your family has always
   married a single race, and so has the other: +2 to both your mother's and your father's races." A family whose
   male line is all one race and female line all another gets **Intertwined only** (+2 to both; not Favored or
   50-50). **50-50** is then any other 4-and-4 split of two races (mixed between the lines), +3 to both.
4. Outlier: the **odd parent's race** gets the +1.
5. How?: only when you're neither parent's race; **+1 from each parent** (+2 if both parents are one race).
6. Other modifiers add up when a family fits more than one (*picked*, from the suggestion; for example Outlier
   also has a whole line, so it gets Favored too; How? adds to any of them).

Spelling for Intertwined's text: "the tother" becomes "the other", and "the mothers and fathers perks" becomes
"your mother's and your father's races" (it adds to their race bonuses).
