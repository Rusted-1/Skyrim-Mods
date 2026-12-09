# Stage 7 testing: the family tree's unique modifiers (build 0.34.0)

The tree's shape now adds to the race bonuses (spec: `docs/design/stage7-family-modifiers-spec.md`):

| Modifier | When | Adds |
|---|---|---|
| Pure Blood | All 8 picks one race | +8 to it (nothing else) |
| Intertwined | The male line all one race, the female line all another | +2 to both |
| Favored | One line all one race | +6 to it |
| 50-50 | 4 picks of one race and 4 of another, mixed between the lines | +3 to both |
| Outlier | All one race except one parent | +1 to that parent's race |
| Genetic Soup | All 8 different races | +1 to each |
| How? | You're neither parent's race | +1 to each parent's race (+2 if both are one race) |

Testing rows: **Your Story** page, under Testing: **"Family test: shape"** (select to pick one of the seven) and
**"Family test: rewrite my tree"**. When the menu closes, the 8 tree picks become that shape, built around your
own race, and your story is applied again with your other choices kept. A notification names the modifiers.

The expected numbers below are for a **Nord** character (other races: the same, with your race in Nord's place).
The other races come in the list's order: Imperial, Breton, Redguard, Orsimer, Dunmer, Bosmer, Altmer.

## A. Setup
- [ ] Install `Outputs\Who Are You 0.34.0.zip`. Turn on the research log.
- [ ] The creator: select a family-tree step's title entry: its text now lists the seven family shapes.

## B. Each shape (Testing rows; check the Your Story page's bonus list each time)
- [ ] Pure Blood: "Family test: Pure Blood"; **Heritage: Nord +30% (Pure Blood +8)**.
- [ ] Intertwined: Heritage: Nord +14% (Intertwined +2) and Heritage: Imperial +14% (Intertwined +2).
- [ ] Favored: Heritage: Nord +22% (Favored +6); Imperial +6%, Breton +4% with no brackets.
- [ ] 50-50: Heritage: Nord +15% (50-50 +3) and Heritage: Imperial +15% (50-50 +3).
- [ ] Outlier (your mother is Imperial): Heritage: Nord +24% (Favored +6) and Heritage: Imperial +7% (Outlier +1).
- [ ] Genetic Soup: eight Heritage lines, each with (Genetic Soup +1): Imperial 4, Breton 5, Redguard 6, Nord 7,
      Orsimer 4, Dunmer 5, Bosmer 6, Altmer 7 (Magicka).
- [ ] How? (both parents Imperial): Heritage: Imperial +12% (How? +2); Nord, Breton and Redguard with no brackets.
- [ ] Each time, the gold, frost resistance and so on really changed (Active Effects shows the new numbers).

## C. In the creator
- [ ] Reset my story, then make a tree by hand (for example all Nord): the summary has a **"Family: Pure Blood"**
      line; selecting it shows "Nord +8 (Pure Blood +8)".
- [ ] A tree with no shape: no Family line.
- [ ] Confirm: the bonus list matches the summary.

Picked: which shapes the Testing rows make (above); Outlier also gets Favored when the other line is whole (it
always is); a race from another mod counts as different from both parents (How?).
